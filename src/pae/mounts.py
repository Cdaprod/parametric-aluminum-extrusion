"""Parametric M5 T-slot mounting adapters derived from Cdaprod's V010 candidate.

Coordinates: base/local bracket profile X across face; local Y positive enters
extrusion; Z along rail. Local face datum Y=0, bracket plate Y<=0.
An assembly rigidly transforms this system onto any selected slotted face.
"""
from dataclasses import dataclass, asdict
from math import sqrt
import cadquery as cq
from shapely.geometry import Polygon, box as polygon_box
from shapely.ops import unary_union
from .specs import ProfileSpec
from .profiles import extrusion

@dataclass(frozen=True)
class MountSpec:
    face: str = '+Y'
    screw_count_per_slot: int = 2
    screw_pitch_mm: float = 30.0
    end_margin_mm: float = 12.0
    edge_margin_mm: float = 9.0
    plate_thickness_mm: float = 6.0
    corner_radius_mm: float = 1.5
    screw_clearance_diameter_mm: float = 5.4
    counterbore_diameter_mm: float = 9.0
    counterbore_depth_mm: float = 3.0
    nut_length_mm: float = 9.0
    nut_to_tongue_clearance_mm: float = 2.0
    tongue_mode: str = 'mouth'  # mouth, slide_in_t_head, none
    tongue_projection_mm: float = 1.0
    xy_fit_clearance_mm: float = 0.18
    add_camera_pivot: bool = True
    bridge_reach_mm: float = 11.5
    bridge_width_mm: float = 17.0
    bridge_height_mm: float = 12.0
    pivot_y_mm: float = -17.0
    pivot_outer_radius_mm: float = 9.0
    pivot_hole_diameter_mm: float = 4.3
    nut_af_mm: float = 7.2
    nut_pocket_depth_mm: float = 3.2
    gusset_width_mm: float = 2.4

    def stations(self) -> tuple[float,...]:
        n=self.screw_count_per_slot
        return tuple((i-(n-1)/2)*self.screw_pitch_mm for i in range(n))

    def channels(self, profile: ProfileSpec) -> tuple[float,...]:
        coords=profile.slots_on(self.face)
        if not coords: raise ValueError(f"Profile {profile.profile_id} has no slot on {self.face}")
        return coords

    def hole_centers(self, profile: ProfileSpec) -> tuple[tuple[float,float],...]:
        return tuple((x,z) for x in self.channels(profile) for z in self.stations())

    def plate_size(self, profile: ProfileSpec) -> tuple[float,float]:
        channels=self.channels(profile)
        return (max(channels)-min(channels)+2*self.edge_margin_mm,
                (self.screw_count_per_slot-1)*self.screw_pitch_mm+2*self.end_margin_mm)

    def tongue_intervals(self) -> tuple[tuple[float,float],...]:
        guard=self.nut_length_mm/2+self.nut_to_tongue_clearance_mm
        return tuple((a+guard,b-guard) for a,b in zip(self.stations(),self.stations()[1:]))

    def validate(self, profile: ProfileSpec):
        profile.validate()
        self.channels(profile)
        if not 2 <= self.screw_count_per_slot <= 8:
            raise ValueError('screws/channel must be 2..8')
        if not self.screw_pitch_mm > self.nut_length_mm+2*self.nut_to_tongue_clearance_mm+4:
            raise ValueError('screw pitch leaves insufficient tongue material')
        if self.tongue_mode not in ('mouth','slide_in_t_head','none'):
            raise ValueError('unsupported tongue mode')
        if not 0 < self.xy_fit_clearance_mm < .8:
            raise ValueError('bad fit clearance')
        if self.tongue_mode!='none' and not 0 < self.tongue_projection_mm < profile.slot.lip_depth_mm:
            raise ValueError('tongue bottoms on lip')
        if self.plate_thickness_mm<4 or self.counterbore_depth_mm>=self.plate_thickness_mm:
            raise ValueError('counterbore leaves insufficient floor')
        if self.counterbore_diameter_mm >= 2*self.edge_margin_mm:
            raise ValueError('counterbore too close to plate edge')
        if self.add_camera_pivot and self.bridge_width_mm>=self.plate_size(profile)[0]:
            raise ValueError('bridge too wide for mounting face')
        if self.corner_radius_mm>=self.edge_margin_mm:
            raise ValueError('plate corner radius too large')
        return self


def _block(x,y,z,dx,dy,dz):
    return cq.Solid.makeBox(dx,dy,dz,cq.Vector(x,y,z))


def _slot_outline_local(profile):
    """(depth, transverse), same recovered historical V5 reference."""
    s=profile.slot
    return [(0,-s.mouth_width_mm/2),(s.lip_depth_mm,-s.mouth_width_mm/2),
      (s.lip_depth_mm,-s.head_width_mm/2),(s.head_flat_end_mm,-s.head_width_mm/2),
      (s.depth_mm,-s.inner_flat_width_mm/2),(s.depth_mm,s.inner_flat_width_mm/2),
      (s.head_flat_end_mm,s.head_width_mm/2),(s.lip_depth_mm,s.head_width_mm/2),
      (s.lip_depth_mm,s.mouth_width_mm/2),(0,s.mouth_width_mm/2)]


def _undercut_section(profile, mount, center, *, stem=False):
    poly=Polygon(_slot_outline_local(profile)).buffer(-mount.xy_fit_clearance_mm,join_style=2)
    if stem:
        half=profile.slot.mouth_width_mm/2-mount.xy_fit_clearance_mm
        poly=unary_union((poly,polygon_box(-.15,-half,profile.slot.lip_depth_mm+.35,half)))
    if poly.geom_type!='Polygon' or not poly.is_valid:
        raise ValueError('invalid offset T-head section')
    return [(center+t,d) for d,t in list(poly.exterior.coords)[:-1]]


def _tongue(profile, mount, x,z0,z1):
    if z1-z0<3:
        raise ValueError('less than 3mm tongue length')
    if mount.tongue_mode=='mouth':
        width=profile.slot.mouth_width_mm-2*mount.xy_fit_clearance_mm
        return _block(x-width/2,-.15,z0,width,mount.tongue_projection_mm+.15,z1-z0)
    if mount.tongue_mode=='slide_in_t_head':
        return (cq.Workplane('XY').polyline(_undercut_section(profile,mount,x,stem=True))
                .close().extrude(z1-z0).val().translate((0,0,z0)))
    raise ValueError('tongue disabled')


def mounting_bracket(profile:ProfileSpec, mount:MountSpec=MountSpec()) -> cq.Shape:
    """One connected printed solid including integral indexing tongues."""
    mount.validate(profile)
    width,length=mount.plate_size(profile)
    thick=mount.plate_thickness_mm
    part=_block(-width/2,-thick,-length/2,width,thick,length)
    if mount.corner_radius_mm:
        part=cq.Workplane(obj=part).edges('|Y').fillet(mount.corner_radius_mm).val()
    if mount.add_camera_pivot:
        bridge=_block(-mount.bridge_width_mm/2,-thick-mount.bridge_reach_mm,
              -mount.bridge_height_mm/2,mount.bridge_width_mm,mount.bridge_reach_mm+1,mount.bridge_height_mm)
        pivot=cq.Solid.makeCylinder(mount.pivot_outer_radius_mm,mount.bridge_height_mm,
              cq.Vector(0,mount.pivot_y_mm,-mount.bridge_height_mm/2))
        part=part.fuse(bridge,pivot).clean()
        for sign in (-1,1):
            x0=sign*(mount.bridge_width_mm-mount.gusset_width_mm)/2
            outline=[(-thick+.4,-mount.bridge_height_mm/2-5),
                (-mount.bridge_reach_mm-thick+2,-mount.bridge_height_mm/2),
                (-mount.bridge_reach_mm-thick+2,mount.bridge_height_mm/2),
                (-thick+.4,mount.bridge_height_mm/2+5)]
            gus=(cq.Workplane('YZ').polyline(outline).close().extrude(mount.gusset_width_mm)
                 .val().translate((x0-mount.gusset_width_mm/2,0,0)))
            part=part.fuse(gus).clean()
    if mount.tongue_mode!='none':
        for x in mount.channels(profile):
            for z0,z1 in mount.tongue_intervals():
                part=part.fuse(_tongue(profile,mount,x,z0,z1))
        part=part.clean()
    for x,z in mount.hole_centers(profile):
        bore=cq.Solid.makeCylinder(mount.screw_clearance_diameter_mm/2,thick+2,
                cq.Vector(x,-thick-1,z),cq.Vector(0,1,0))
        counterbore=cq.Solid.makeCylinder(mount.counterbore_diameter_mm/2,
                mount.counterbore_depth_mm+.01,cq.Vector(x,-thick-.005,z),cq.Vector(0,1,0))
        part=part.cut(bore).cut(counterbore)
    if mount.add_camera_pivot:
        hole=cq.Solid.makeCylinder(mount.pivot_hole_diameter_mm/2,mount.bridge_height_mm+2,
                cq.Vector(0,mount.pivot_y_mm,-mount.bridge_height_mm/2-1))
        nut=(cq.Workplane('XY').polygon(6,2*mount.nut_af_mm/sqrt(3))
              .extrude(mount.nut_pocket_depth_mm).val()
              .translate((0,mount.pivot_y_mm,-mount.bridge_height_mm/2-.01)))
        part=part.cut(hole).cut(nut)
    part=part.clean()
    if not part.isValid() or len(part.Solids())!=1:
        raise ValueError('invalid or disconnected bracket BREP')
    return part


def locating_key(profile: ProfileSpec, mount:MountSpec=MountSpec(), length_mm:float=20) -> cq.Shape:
    """Standalone end-sliding T-head indexing key; mutually exclusive with bracket tongues."""
    mount.validate(profile)
    if length_mm<3: raise ValueError('key length too small')
    x=mount.channels(profile)[0]
    # This part is intentionally separate and should NOT be stacked with an integrated-key bracket.
    part=(cq.Workplane('XY').polyline(_undercut_section(profile,mount,x,stem=True))
          .close().extrude(length_mm).val().translate((0,0,-length_mm/2))).clean()
    if not part.isValid() or len(part.Solids())!=1: raise ValueError('invalid loose key')
    return part


def tnut_envelopes(profile: ProfileSpec, mount:MountSpec=MountSpec()):
    """Unverified fit-envelope, NOT a verified commercial threaded fastener."""
    mount.validate(profile)
    nuts=[]
    for x,z in mount.hole_centers(profile):
        nut=(cq.Workplane('XY').polyline(_undercut_section(profile,mount,x)).close()
          .extrude(mount.nut_length_mm).val()
          .translate((0,0,z-mount.nut_length_mm/2)))
        hole=cq.Solid.makeCylinder(2.5,profile.slot.depth_mm+2,cq.Vector(x,-1,z),cq.Vector(0,1,0))
        nuts.append(nut.cut(hole).clean())
    return nuts


def screw_envelopes(profile:ProfileSpec,mount:MountSpec=MountSpec()):
    """Visualization of nominal M5 shaft/head envelopes, no threads or torque proof."""
    mount.validate(profile)
    result=[]
    for x,z in mount.hole_centers(profile):
        sh=cq.Solid.makeCylinder(2.5,mount.plate_thickness_mm+3.5,
             cq.Vector(x,-mount.plate_thickness_mm+.5,z),cq.Vector(0,1,0))
        head=cq.Solid.makeCylinder(mount.counterbore_diameter_mm/2-.25,2.8,
             cq.Vector(x,-mount.plate_thickness_mm,z),cq.Vector(0,1,0))
        result.append(sh.fuse(head).clean())
    return result


def into_world(shape:cq.Shape,profile:ProfileSpec,face:str):
    """Transform mount local right-handed coordinate system to rail world axes."""
    # local Y positive is INTO rail; local Y negative is OUTSIDE rail
    rotation={'-Y':0,'+Y':180,'+X':90,'-X':-90}[face]
    shift={'-Y':(0,-profile.height_mm/2,0),'+Y':(0,profile.height_mm/2,0),
           '+X':(profile.width_mm/2,0,0),'-X':(-profile.width_mm/2,0,0)}[face]
    return shape.rotate((0,0,0),(0,0,1),rotation).translate(shift)


def mounting_assembly(profile:ProfileSpec,mount:MountSpec=MountSpec(),length_mm=120):
    """Return named separate rail/part/fastener solids in common world coordinates."""
    mount.validate(profile)
    solids={'rail':extrusion(profile,length_mm),
            'bracket':into_world(mounting_bracket(profile,mount),profile,mount.face)}
    for i,shape in enumerate(tnut_envelopes(profile,mount),1):
        solids[f'tnut_envelope_{i}']=into_world(shape,profile,mount.face)
    for i,shape in enumerate(screw_envelopes(profile,mount),1):
        solids[f'screw_envelope_{i}']=into_world(shape,profile,mount.face)
    return solids


def mount_manifest(profile:ProfileSpec,mount:MountSpec):
    mount.validate(profile)
    return {'profile':profile.profile_id,'mount':asdict(mount),
            'face':mount.face,'slot_centers_mm':mount.channels(profile),
            'screw_stations_mm':mount.stations(),
            'hole_centers_local_xz_mm':mount.hole_centers(profile),
            'plate_width_length_mm':mount.plate_size(profile),
            'screw_count':len(mount.hole_centers(profile)),
            'assembly_rule':'Integral tongues and a separate historical V5 key must never be installed together',
            'tnut_rule':'Metal T-nuts provide preload; printed indexing tongues do not',
            'physical_fit':'UNVERIFIED'}
