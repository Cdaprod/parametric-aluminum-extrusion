import pytest
from dataclasses import replace
from pae import PROFILE_PRESETS,ProfileSpec,FaceSlot,TSlotSpec,extrusion,cross_section_area_mm2

@pytest.mark.parametrize('profile_id',PROFILE_PRESETS.keys())
def test_all_presets_generate_connected_valid_brep(profile_id):
    p=PROFILE_PRESETS[profile_id]
    solid=extrusion(p,80)
    assert solid.isValid()
    assert len(solid.Solids())==1
    assert 0 < solid.Volume() < p.width_mm*p.height_mm*80
    assert abs(solid.Volume()/80-cross_section_area_mm2(p))<1e-6


def test_two_opposed_slots_only():
    p=PROFILE_PRESETS['2020-2O']
    assert set(s.face for s in p.slots)=={'+Y','-Y'}
    assert p.slots_on('+X')==()
    assert p.slots_on('-X')==()
    assert p.slots_on('+Y')==(0,)
    assert p.slots_on('-Y')==(0,)


def test_dual_parallel_4040_mouth_centers():
    p=PROFILE_PRESETS['4040-2F']
    assert p.slots_on('+Y')==(-10,10)
    assert p.slots_on('-Y')==()


def test_invalid_profile_rejected():
    base=PROFILE_PRESETS['2020-2O']
    with pytest.raises(ValueError):
        extrusion(replace(base,slots=(FaceSlot('+Y',8),)),80)
    with pytest.raises(ValueError):
        extrusion(replace(base,slot=TSlotSpec(mouth_width_mm=12,head_width_mm=10.5)),80)
    with pytest.raises(ValueError):
        extrusion(base,0)


def test_json_round_trip(tmp_path):
    import json
    source=PROFILE_PRESETS['2020-2O']
    path=tmp_path/'custom.json'
    path.write_text(json.dumps(source.to_dict()))
    loaded=ProfileSpec.from_json(path)
    assert loaded==source
    assert abs(extrusion(loaded,40).Volume()-extrusion(source,40).Volume())<1e-7


def test_custom_slot_profile_changes_brep_volume():
    p=PROFILE_PRESETS['2020-2O']
    wider=replace(p,slot=replace(p.slot,mouth_width_mm=6.6,head_width_mm=11))
    assert extrusion(wider,50).Volume()<extrusion(p,50).Volume()
