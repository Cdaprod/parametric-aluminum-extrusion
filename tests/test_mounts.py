import pytest
from dataclasses import replace
from pae import PROFILE_PRESETS,MountSpec,mounting_bracket,mounting_assembly,locating_key
from pae.mounts import tnut_envelopes,mount_manifest

@pytest.mark.parametrize('profile_id,face',[
    ('2020-2O','+Y'),('2020-2O','-Y'),('2020-2A','+X'),
    ('2020-4','-X'),('2040-6','+X'),('4040-2F','+Y'),('4040-8','-Y')])
def test_interface_mates_without_rail_overlap(profile_id,face):
    p=PROFILE_PRESETS[profile_id]
    m=MountSpec(face=face)
    parts=mounting_assembly(p,m,100)
    assert parts['bracket'].isValid()
    assert len(parts['bracket'].Solids())==1
    assert parts['rail'].intersect(parts['bracket']).Volume()<1e-5
    for name,shape in parts.items():
        if name.startswith('tnut'):
            assert parts['rail'].intersect(shape).Volume()<1e-5


def test_2020_4040_screw_station_layout():
    small=PROFILE_PRESETS['2020-2O']
    large=PROFILE_PRESETS['4040-2F']
    m=MountSpec()
    assert m.hole_centers(small)==((0,-15),(0,15))
    assert m.hole_centers(large)==((-10,-15),(-10,15),(10,-15),(10,15))
    assert m.plate_size(small)==(18,54)
    assert m.plate_size(large)==(38,54)
    assert m.tongue_intervals()==((-8.5,8.5),)


def test_extended_bracket_four_screws_per_slot():
    p=PROFILE_PRESETS['4040-2F']
    m=MountSpec(screw_count_per_slot=4)
    part=mounting_bracket(p,m)
    assert part.Volume()>0 and part.isValid()
    assert m.plate_size(p)==(38,114)
    assert len(m.hole_centers(p))==8


def test_slide_in_key_and_tongue_mutually_exclusive():
    p=PROFILE_PRESETS['2020-2O']
    m=MountSpec()
    key=locating_key(p,m)
    assert key.isValid()
    assert len(key.Solids())==1
    assert 'never' in mount_manifest(p,m)['assembly_rule'].lower()


def test_plate_without_camera_pivot():
    p=PROFILE_PRESETS['2020-2O']
    m=MountSpec(add_camera_pivot=False)
    part=mounting_bracket(p,m)
    assert part.isValid()
    assert part.Volume()<mounting_bracket(p,MountSpec()).Volume()


def test_invalid_face_or_pitch_rejected():
    p=PROFILE_PRESETS['2020-2O']
    with pytest.raises(ValueError): mounting_bracket(p,MountSpec(face='+X'))
    with pytest.raises(ValueError): mounting_bracket(p,MountSpec(screw_pitch_mm=10))
    with pytest.raises(ValueError): mounting_bracket(p,MountSpec(tongue_projection_mm=2))
    with pytest.raises(ValueError): mounting_bracket(p,MountSpec(tongue_mode='bad'))
