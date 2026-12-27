"""go_to_check -- each way of going to a thing by its name, once, and how far from it the hull stopped.

    0.8 m down -> ahead until the gate is seen, and 2 m towards it -> straight -> sideways -> closer on a curve -> too little time -> a thing
    nobody saw -> surface -> disarm

What it is for: `arati.go_to` has seven options (stop, speed, seconds, tries, search, metres, way), and each is used here on one gate, so one
dive says which of them does what it says. Every line of the log ends with what it answered and what is left by its own count: a tape from
the gate to the hull at each stop is the measure. Two of the six must answer no: that is their right answer.

To change it, copy it to the deck: ros2 run arati_planner mission --new my_go_to --from go_to_check

BUILT, NEVER FLOWN in water. Needs firmware 27 and a gate ahead; the bottom camera keeps the place while the gate is out of the picture.
"""

# Edit these. Metres and seconds; depth is negative down.
TETHER_S     = 15
MAX_DEPTH_M  = 1.6
DEPTH_M      = -0.8
DIVE_TIMEOUT = 30.0
HOLD_S       = 3.0
MODEL        = 'gate_flare_drum_ball_v8s_dec26'
THING        = 'gate'
UNSEEN       = 'ball'

# What is asked, and the reason its answer should give: a no for another reason is not the right no.
ASKED = [
    ('searched for ahead, and 2 m towards it', THING, dict(search='forward', stop=1.5, metres=2.0, seconds=90), 'as far as it was told'),
    ('straight, as it comes',          THING, dict(stop=4.0), 'm from it'),
    ('sideways, slowly',               THING, dict(stop=3.3, speed=0.3, way='sideways'), 'm from it'),
    ('on a curve, twice if need be',   THING, dict(stop=2.6, way='curve', tries=2), 'm from it'),      # nearer, a gate no longer fits the picture
    ('in too little time',             THING, dict(stop=1.0, speed=0.1, seconds=3), 'up'),
    ('never seen, not told to search', UNSEEN, dict(seconds=10), 'never seen'),
]


def run(arati, log=None):
    log = log or print
    arati.mission_reset()
    right = 0
    try:
        arati.countdown(TETHER_S)
        arati.arm()
        arati.set_depth(DEPTH_M, timeout=DIVE_TIMEOUT)
        arati.set_mode('POS_HOLD')
        arati.set_model(MODEL)
        arati.pause(HOLD_S)
        for number, (words, thing, how, wanted) in enumerate(ASKED, 1):
            went = arati.go_to(thing, **how)
            arati.pause(HOLD_S)
            right += (wanted in went.why)
            log(f"[GO TO] {number} of {len(ASKED)}, {words}: {went!r}; {'as it should' if (wanted in went.why) else 'NOT AS IT SHOULD'}")
        log(f'[GO TO] {right} of {len(ASKED)} answered as they should')
    finally:
        try:
            arati.surface()
        finally:
            arati.disarm()
