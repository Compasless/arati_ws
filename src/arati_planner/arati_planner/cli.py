#!/usr/bin/env python3
"""arati CLI -- argparse wrapper auto-built from `COMMANDS`.

Every subcommand and its flags come straight from the COMMANDS
registry: adding a row in `arati_control/commands.py` makes a new
CLI verb appear the next time `colcon build`s.

Usage:
    ros2 run arati_planner arati <cmd> [--field value ...]

Examples:
    ros2 run arati_planner arati arm
    ros2 run arati_planner arati set_mode --target_name DEPTH_HOLD
    ros2 run arati_planner arati set_depth --target -1.5
    ros2 run arati_planner arati move_forward --duration 5 --gain 60
    ros2 run arati_planner arati yaw_left --target 90
    ros2 run arati_planner arati turn --target 90
    ros2 run arati_planner arati vision_align --target_class gate --camera forward
    ros2 run arati_planner arati pause --duration 3
    ros2 run arati_planner arati stop
    ros2 run arati_planner arati disarm
"""

import argparse
import sys
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions

from arati_control import COMMANDS
from arati_control.commands import BOOL_FIELDS, STRING_FIELDS

from .client import AratiClient


def _bool_arg(value):
    """Loose bool parser so `--visual_pid true` / `1` / `yes` all work."""
    if isinstance(value, bool):
        return value
    truthy = {'1', 'true',  't', 'yes', 'y', 'on'}
    falsy  = {'0', 'false', 'f', 'no',  'n', 'off'}
    lower  = str(value).strip().lower()
    if lower in truthy:
        return True
    if lower in falsy:
        return False
    raise argparse.ArgumentTypeError(
        f'expected bool-ish value, got {value!r}')


_HEAD_SENTINEL = 'head'

def _float_or_head(value):
    """Accept a float OR the keyword 'head'.

    'head' is resolved at send time to the live heading reading from
    the active yaw source -- use it anywhere a float target is accepted:

        arati turn --target head
    """
    if str(value).strip().lower() == _HEAD_SENTINEL:
        return _HEAD_SENTINEL
    return float(value)


# Vision verbs let the manager fill defaults from `vision.*` ROS params
# at dispatch time, so the CLI must NOT pre-fill spec defaults for these
# commands; sending the rosidl zero is what triggers the live-param
# substitution inside `commands.fields_for`.
_LIVE_TUNED_COMMANDS = {
    'vision_align', 'vision_move',
}


# The four ways to move, and the leg the board flies for each when it is told how far instead of how long.
WAYS = {'move_forward': (1, 'surge'), 'move_back': (-1, 'surge'), 'move_right': (1, 'sway'), 'move_left': (-1, 'sway')}


def by_distance(parser, cmd, args):
    """(command, fields) of `arati move_left --cm 15`: the board's measured leg; None for a move by seconds."""
    if cmd not in WAYS:
        return None
    given = [name for name in ('duration', 'metres', 'cm') if getattr(args, name) is not None]
    if len(given) != 1:
        parser.error(f'{cmd} takes one of --seconds, --metres and --cm')
    if given == ['duration']:
        return None
    far, (way, axis) = args.metres if args.metres is not None else args.cm / 100.0, WAYS[cmd]
    if not far > 0:
        parser.error(f'{cmd}: --{given[0]} must be more than nothing; the other way has its own command')
    return 'move_distance', {'target': way * far, 'target_name': axis, 'speed_mps': 0.2 if far < 0.5 else 0.4, 'timeout': 15.0 + 5.0 * far}


def _build_parser():
    parser = argparse.ArgumentParser(prog='arati')
    sub    = parser.add_subparsers(dest='cmd', required=True)
    for name, spec in COMMANDS.items():
        cmd_parser = sub.add_parser(name, help=spec['help'], aliases=['wait'] if name == 'pause' else [])
        live_tuned = name in _LIVE_TUNED_COMMANDS
        for field in spec['fields']:
            has_default = field in spec['defaults']
            must = field in spec['required'] if 'required' in spec else not has_default      # a row that says what it needs is believed
            if field in BOOL_FIELDS:
                arg_type = _bool_arg
            elif field in STRING_FIELDS:
                arg_type = str
            else:
                arg_type = _float_or_head
            # For live-tuned commands, leave optional fields at None so
            # the rosidl zero reaches the manager and `vision.*` ROS
            # params apply. For everything else, prefill the spec default.
            cli_default = None if live_tuned else spec['defaults'].get(field)
            help_default = (
                '(default: the vision.* manager parameter; set it under nodes: in bringup.yaml)'
                if live_tuned and has_default
                else (f'(default: {spec["defaults"][field]})'
                      if has_default else '(required)' if must else '(may be left out)'))
            time = 'duration' if 'duration' in spec['fields'] else 'timeout'          # `--seconds` is the one word for it, as in a mission
            cmd_parser.add_argument(
                f'--{field}', *(['--seconds'] if field == time else []),
                dest=field,
                type=arg_type,
                required=must and name not in WAYS,
                default=cli_default,
                help=help_default,
            )
        if name in WAYS:
            cmd_parser.add_argument('--metres', type=float, help='to a place so far away, by the bottom camera, in place of --seconds')
            cmd_parser.add_argument('--cm', type=float, help='the same in centimetres')
    return parser


def _fields_from_args(cmd, args):
    """Pick only the fields that belong to `cmd` out of the parsed args.

    Drops kwargs the user didn't supply for live-tuned commands so the
    rosidl zero reaches the manager (= live ROS-param defaults apply).
    """
    fields = {}
    for field in COMMANDS[cmd]['fields']:
        value = getattr(args, field)
        if value is None:
            continue
        fields[field] = value
    return fields


SEES = ('vision_align', 'vision_move', 'go_to_seen')
AWAKE_S = 2.0           # the first pictures through a detector that was asleep, and the board told of what is in them


def wake_detector(node, camera: str) -> str:
    """The launch leaves the detectors paused and a mission wakes the one it uses. So does a command that steers by sight:
    asleep, it found nothing for 20 s with the gate straight ahead, and said to check the model. '' or what there is to say."""
    from rcl_interfaces.msg import Parameter, ParameterType, ParameterValue
    from rcl_interfaces.srv import GetParameters, SetParameters
    name = f'/arati_detector_{camera or "forward"}'

    def ask(kind, service, request):
        cli = node.create_client(kind, f'{name}/{service}')
        if not cli.wait_for_service(timeout_sec=3.0):
            return None
        done = cli.call_async(request)
        rclpy.spin_until_future_complete(node, done, timeout_sec=5.0)
        return done.result()
    got = ask(GetParameters, 'get_parameters', GetParameters.Request(names=['paused']))
    if got is None:
        return f'{name} does not answer: is the vision stack up (vision:=true)?'
    if not (got.values and got.values[0].bool_value):
        return ''
    off = ParameterValue(type=ParameterType.PARAMETER_BOOL, bool_value=False)
    said = ask(SetParameters, 'set_parameters', SetParameters.Request(parameters=[Parameter(name='paused', value=off)]))
    if said is None or not said.results[0].successful:
        return f'{name} is paused and would not wake'
    time.sleep(AWAKE_S)
    return f'{name} was paused, as the launch leaves it: awake now'


def main():
    parser = _build_parser()
    args = parser.parse_args()
    if args.cmd == 'wait':
        args.cmd = 'pause'
    measured = by_distance(parser, args.cmd, args)

    # NO rclpy SIGINT handler. rclpy's default one SHUTS THE CONTEXT DOWN on
    # Ctrl-C, so the abort path below cannot publish a cancel, stop or
    # disarm -- measured: `publisher's context is invalid`. Python's own
    # handler still raises KeyboardInterrupt; the context stays usable.
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node   = Node('arati_cli')
    arati = AratiClient(node)

    exit_code = 0
    try:
        arati.wait_for_connection()
        cmd, fields = measured or (args.cmd, _fields_from_args(args.cmd, args))
        if any(v == _HEAD_SENTINEL for v in fields.values()):
            live = arati.send('head').final_value
            fields = {k: (live if v == _HEAD_SENTINEL else v)
                      for k, v in fields.items()}
        if args.cmd in SEES:
            words = wake_detector(node, fields.get('camera', ''))
            if words:
                node.get_logger().warning(words)
        result = arati.send(cmd, **fields)
        node.get_logger().info(
            f'{args.cmd} -> OK  '
            f'final={result.final_value:.3f}  err={result.error_value:.3f}  '
            f'msg="{result.message}"')
    except Exception as exc:
        node.get_logger().error(f'{args.cmd} -> FAIL: {exc}')
        exit_code = 1
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

    sys.exit(exit_code)


if __name__ == '__main__':
    main()
