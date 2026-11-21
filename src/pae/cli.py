"""CLI for generating section solids, mounting hardware and portable viewers."""
import argparse
from pathlib import Path
from .specs import PROFILE_PRESETS, ProfileSpec, profile_preset
from .mounts import MountSpec, mounting_assembly
from .export import export_parts


def main(argv=None):
    parser=argparse.ArgumentParser(prog='pae',description='Cdaprod parametric aluminum extrusion CAD library')
    commands=parser.add_subparsers(dest='command',required=True)
    commands.add_parser('presets',help='List built-in profiles')
    build=commands.add_parser('build',help='Build rail, mounting bracket, key, renders and exports')
    build.add_argument('--profile',default='2020-2O',choices=tuple(PROFILE_PRESETS))
    build.add_argument('--config',type=Path,help='Custom profile specification JSON; overrides --profile')
    build.add_argument('--length',type=float,default=120)
    build.add_argument('--face',choices=['+X','-X','+Y','-Y'],default='+Y')
    build.add_argument('--screws',type=int,default=2,help='Axial screws per selected slot')
    build.add_argument('--pitch',type=float,default=30)
    build.add_argument('--tongue',choices=['mouth','slide_in_t_head','none'],default='mouth')
    build.add_argument('--no-pivot',action='store_true',help='Generate flat plate without camera pivot')
    build.add_argument('--no-viewer',action='store_true',help='Skip offline interactive viewer')
    build.add_argument('--out',type=Path,default=Path('out'))
    args=parser.parse_args(argv)
    if args.command=='presets':
        for p in PROFILE_PRESETS.values():
            print(f'{p.profile_id:10} {p.width_mm:g}x{p.height_mm:g} | '+
                  ', '.join(f'{s.face}@{s.center_mm:g}' for s in p.slots))
        return 0
    profile=ProfileSpec.from_json(args.config) if args.config else profile_preset(args.profile)
    mount=MountSpec(face=args.face,screw_count_per_slot=args.screws,
                    screw_pitch_mm=args.pitch,tongue_mode=args.tongue,
                    add_camera_pivot=not args.no_pivot)
    assembly=mounting_assembly(profile,mount,args.length)
    manifest=export_parts(assembly,profile,mount,args.out,args.length,viewer=not args.no_viewer)
    print(f'Built {profile.profile_id}: {manifest["area_mm2"]:.2f} mm² modeled section, '+
          f'{manifest["mount"]["screw_count"]} nominal M5 screws')
    print(f'Artifacts: {args.out.resolve()}')
    print('Physical fit: UNVERIFIED; inspect docs/FIT_REGISTER.csv')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
