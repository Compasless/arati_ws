"""The camera's verdict on a flare pass: 'hit' only when the bottom-edge bound puts the flare inside the hull."""
import math

from arati_planner.flare_verdict import FX_W, W_HULL, Sighting, r_clip, verdict


def near(**k):
    base = dict(age_s=0.5, box_h_px=900.0, bearing_tan=0.0, clipped_bottom=True, clipped_side=False, camera_height_m=0.67)
    base.update(k)
    return Sighting(**base)


def test_no_sighting_is_not_sure():
    assert verdict(None)[0] == 'not sure'


def test_old_sighting_is_not_sure():
    assert verdict(near(age_s=3.5))[0] == 'not sure'


def test_bottom_edge_on_the_centreline_is_a_hit():
    v, why = verdict(near(bearing_tan=0.0))
    assert v == 'hit' and 'inside the hull' in why


def test_bottom_edge_far_off_the_centreline_is_not_a_hit():
    v, why = verdict(near(bearing_tan=0.3))
    assert v == 'not sure' and 'may have missed' in why


def test_hit_boundary_is_the_hull_half_width_at_the_clip_range():
    rc = r_clip(0.67)
    inside = W_HULL / rc * 0.999
    outside = W_HULL / rc * 1.001
    assert verdict(near(bearing_tan=inside))[0] == 'hit'
    assert verdict(near(bearing_tan=outside))[0] == 'not sure'


def test_bearing_sign_does_not_matter():
    assert verdict(near(bearing_tan=-0.05))[0] == verdict(near(bearing_tan=0.05))[0] == 'hit'


def test_side_clipped_is_not_sure_even_on_the_centreline():
    assert verdict(near(clipped_side=True, bearing_tan=0.0))[0] == 'not sure'


def test_whole_box_far_away_is_not_sure_and_never_a_hit():
    # The range from the box is not trusted this close (a box that is whole must be farther than the clip range).
    v, _ = verdict(Sighting(age_s=0.5, box_h_px=40.0, bearing_tan=0.0, clipped_bottom=False, clipped_side=False, camera_height_m=0.67))
    assert v == 'not sure'


def test_clip_range_grows_with_height_above_the_floor():
    assert r_clip(0.5) < r_clip(0.7) < r_clip(1.0)
    assert math.isclose(r_clip(0.67) * math.tan(0.0), 0.0)


def test_focal_length_in_water_is_narrower_field():
    # Snell through the flat port: the water field is narrower than the air field of the same camera (73.9 deg in air).
    assert FX_W > 851.2
