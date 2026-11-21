"""Cdaprod parametric aluminum extrusion CAD library (dimensions in mm)."""
from .specs import FaceSlot, ProfileSpec, TSlotSpec, profile_preset, PROFILE_PRESETS
from .profiles import extrusion, cross_section_area_mm2
from .mounts import MountSpec, mounting_bracket, mounting_assembly, locating_key

__version__ = "0.1.0"
__all__ = ["FaceSlot", "ProfileSpec", "TSlotSpec", "profile_preset", "PROFILE_PRESETS",
           "extrusion", "cross_section_area_mm2", "MountSpec", "mounting_bracket",
           "mounting_assembly", "locating_key"]
