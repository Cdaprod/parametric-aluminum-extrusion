# Source, authorship and measurement provenance

Maintainer/author: David Cannan (`Cdaprod`). This is a reusable refactoring of
his public [ESP32-CAM-MB-Parametric-Frame-Monitor](https://github.com/Cdaprod/ESP32-CAM-MB-Parametric-Frame-Monitor)
work, particularly its parametric mounting interface:

- [`src/frame_monitor/mount_interface.py`](https://github.com/Cdaprod/ESP32-CAM-MB-Parametric-Frame-Monitor/blob/main/src/frame_monitor/mount_interface.py)
- [`docs/MOUNTING_INTERFACE.md`](https://github.com/Cdaprod/ESP32-CAM-MB-Parametric-Frame-Monitor/blob/main/docs/MOUNTING_INTERFACE.md)
- [`docs/MOUNTING_FIT_REGISTER.csv`](https://github.com/Cdaprod/ESP32-CAM-MB-Parametric-Frame-Monitor/blob/main/docs/MOUNTING_FIT_REGISTER.csv)

The inherited 4040 reference was photo-derived and unverified; the prior
2020 bracket assumed that same V5 slot cavity. The new two-opposed-slot
2020 *topology* reflects the requested rail form but its cavity measurements
have not been supplied or checked. Geometry must be measured before
claims of metal hardware compatibility or machine-safe installation.

This library keeps the source project's parametric hole pitch, tongue isolation
between screw stations, M5 T-nut interface, and optional M4 camera hub. The
original ESP32-CAM-MB V010 assembly is not modified by creating this repo.

Do not use CAD-only collision checks as substitutes for physical fit, torque,
fatigue, or on-printer clearance qualification.
