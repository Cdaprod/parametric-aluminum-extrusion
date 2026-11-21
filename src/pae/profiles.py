"""Generate 3D aluminum extrusion BREP solids from explicit face topology."""
import cadquery as cq
from .specs import ProfileSpec, FaceSlot, TSlotSpec


def cavity_outline(slot: TSlotSpec) -> list[tuple[float,float]]:
    """2D female slot cavity: (transverse face coordinate, inward depth)."""
    s=slot.validate()
    m=s.mouth_width_mm/2
    h=s.head_width_mm/2
    i=s.inner_flat_width_mm/2
    return [(-m,-0.10),(-m,s.lip_depth_mm),(-h,s.lip_depth_mm),
            (-h,s.head_flat_end_mm),(-i,s.depth_mm),(i,s.depth_mm),
            (h,s.head_flat_end_mm),(h,s.lip_depth_mm),(m,s.lip_depth_mm),(m,-0.10)]


def cavity_xy(spec: ProfileSpec, location: FaceSlot) -> list[tuple[float,float]]:
    """Map one slot cavity into the global XY extrusion section plane."""
    w,h=spec.width_mm/2,spec.height_mm/2
    coords=[]
    for t,d in cavity_outline(spec.slot):
        t+=location.center_mm
        if location.face=='+Y': coords.append((t,h-d))
        elif location.face=='-Y': coords.append((t,-h+d))
        elif location.face=='+X': coords.append((w-d,t))
        else: coords.append((-w+d,t))
    return coords


def extrusion(spec: ProfileSpec, length_mm: float = 120) -> cq.Shape:
    """Create a single exact BREP solid. Z is the rail length axis."""
    spec.validate()
    if not 1.0 <= length_mm <= 10000:
        raise ValueError("Extrusion length must be in [1, 10000] mm")
    half=length_mm/2
    rail=cq.Solid.makeBox(spec.width_mm,spec.height_mm,length_mm,
                          cq.Vector(-spec.width_mm/2,-spec.height_mm/2,-half))
    for location in spec.slots:
        tool=(cq.Workplane('XY').polyline(cavity_xy(spec,location))
              .close().extrude(length_mm+2).val()
              .translate((0,0,-half-1)))
        rail=rail.cut(tool)
    if spec.core_bore_diameter_mm > 0:
        bore=cq.Solid.makeCylinder(spec.core_bore_diameter_mm/2,length_mm+2,
                                   cq.Vector(0,0,-half-1))
        rail=rail.cut(bore)
    rail=rail.clean()
    if not rail.isValid() or len(rail.Solids())!=1:
        raise ValueError(f"BREP generation failed: {spec.profile_id}")
    return rail


def cross_section_area_mm2(spec: ProfileSpec) -> float:
    """Actual modeled area rather than a manufacturer-certified mass estimate."""
    return extrusion(spec, 10).Volume()/10
