"""Mechanical datums and profile registry. All dimensional quantities are mm.

The defaults reproduce a PHOTO-DERIVED V5-style slot cavity from the source
ESP32-CAM-MB project. They are NOT manufacturer-certified or physically fitted.
All profiles have their extrusion axis on +Z and centerline at (0,0).
"""
from dataclasses import dataclass, asdict, replace
import json
from pathlib import Path

FACE_NAMES = ("+X", "-X", "+Y", "-Y")

@dataclass(frozen=True)
class TSlotSpec:
    mouth_width_mm: float = 6.20
    lip_depth_mm: float = 1.50
    head_width_mm: float = 10.50
    head_flat_end_mm: float = 3.50
    inner_flat_width_mm: float = 5.00
    depth_mm: float = 6.80
    provenance: str = "photo-derived V5 reference; unverified physical fit"

    def validate(self):
        if not (0 < self.mouth_width_mm < self.head_width_mm):
            raise ValueError("slot mouth must be positive and narrower than head")
        if not (0 < self.lip_depth_mm < self.head_flat_end_mm < self.depth_mm):
            raise ValueError("slot depths are not ordered")
        if not (0 < self.inner_flat_width_mm <= self.head_width_mm):
            raise ValueError("slot inner flat width is invalid")
        return self

@dataclass(frozen=True)
class FaceSlot:
    """The face carries a slot at the given transverse center coordinate.

    On +/-Y, center_mm is X. On +/-X, center_mm is Y.
    """
    face: str
    center_mm: float = 0.0

    def validate(self):
        if self.face not in FACE_NAMES:
            raise ValueError(f"Unknown face: {self.face}")
        return self

@dataclass(frozen=True)
class ProfileSpec:
    profile_id: str
    width_mm: float
    height_mm: float
    slots: tuple[FaceSlot, ...]
    slot: TSlotSpec = TSlotSpec()
    core_bore_diameter_mm: float = 0.0
    provenance: str = "schematic profile candidate; verify caliper measurements"

    def validate(self):
        self.slot.validate()
        if self.width_mm < 12 or self.height_mm < 12:
            raise ValueError("section dimensions too small")
        if not self.slots:
            raise ValueError("A profile must contain at least one slot")
        seen = set()
        for item in self.slots:
            item.validate()
            key = (item.face, item.center_mm)
            if key in seen:
                raise ValueError(f"duplicate slot {key}")
            seen.add(key)
            face_span = self.width_mm if item.face.endswith('Y') else self.height_mm
            if abs(item.center_mm) + self.slot.head_width_mm / 2 >= face_span / 2:
                raise ValueError(f"T-slot cavity exceeds {item.face} face span")
            span_into = self.height_mm if item.face.endswith('Y') else self.width_mm
            if self.slot.depth_mm >= span_into:
                raise ValueError("slot extends past opposite face")
        if self.core_bore_diameter_mm < 0:
            raise ValueError("negative bore diameter")
        return self

    def slots_on(self, face: str) -> tuple[float, ...]:
        if face not in FACE_NAMES:
            raise ValueError(face)
        return tuple(sorted(s.center_mm for s in self.slots if s.face == face))

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        kw = dict(data)
        kw['slots'] = tuple(FaceSlot(**s) if isinstance(s, dict) else s for s in data['slots'])
        kw['slot'] = TSlotSpec(**data['slot']) if isinstance(data.get('slot'), dict) else data.get('slot', TSlotSpec())
        return cls(**kw).validate()

    @classmethod
    def from_json(cls, path):
        return cls.from_dict(json.loads(Path(path).read_text(encoding='utf-8')))


def _slots(*items):
    return tuple(FaceSlot(f, c) for f, c in items)

PROFILE_PRESETS = {
    "2020-2O": ProfileSpec("2020-2O", 20, 20, _slots(("+Y", 0), ("-Y", 0)), core_bore_diameter_mm=4),
    "2020-2A": ProfileSpec("2020-2A", 20, 20, _slots(("+Y", 0), ("+X", 0)), core_bore_diameter_mm=4),
    "2020-4": ProfileSpec("2020-4", 20, 20, _slots(("+Y", 0), ("-Y", 0), ("+X", 0), ("-X", 0)), core_bore_diameter_mm=4),
    "2040-6": ProfileSpec("2040-6", 20, 40, _slots(("+Y", 0), ("-Y", 0), ("+X", -10), ("+X", 10), ("-X", -10), ("-X", 10))),
    "4040-2F": ProfileSpec("4040-2F", 40, 40, _slots(("+Y", -10), ("+Y", 10))),
    "4040-8": ProfileSpec("4040-8", 40, 40, _slots(("+Y", -10), ("+Y", 10), ("-Y", -10), ("-Y", 10), ("+X", -10), ("+X", 10), ("-X", -10), ("-X", 10))),
}

def profile_preset(profile_id: str) -> ProfileSpec:
    try:
        return PROFILE_PRESETS[profile_id].validate()
    except KeyError:
        raise ValueError(f"Unknown preset {profile_id!r}. Available: {', '.join(PROFILE_PRESETS)}") from None
