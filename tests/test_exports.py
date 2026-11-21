import json
from pae import profile_preset,MountSpec,mounting_assembly
from pae.export import export_parts


def test_cad_exports_images_and_embedded_viewer(tmp_path):
    p=profile_preset('2020-2O');m=MountSpec()
    solids=mounting_assembly(p,m,35)
    manifest=export_parts(solids,p,m,tmp_path,35,viewer=False)
    assert manifest['fit_status']=='UNVERIFIED'
    for item in manifest['exports'].values():
        assert (tmp_path/item['step']).stat().st_size>1000
        assert (tmp_path/item['stl']).stat().st_size>500
    assert (tmp_path/'previews/2020-2O_section.png').stat().st_size>1000
    assert (tmp_path/'previews/2020-2O_mount_assembly.png').stat().st_size>1000
    assert (tmp_path/'previews/2020-2O_standalone_key.png').stat().st_size>1000
    assert json.loads((tmp_path/'docs/2020-2O_manifest.json').read_text())['mount']['screw_count']==2
