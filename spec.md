# Protovision Lab: Raspberry Pi 5 Enclosure Specification

Revision A · 2026-12-30 · All dimensions in millimetres

This file is the source of truth for the design. `scripts/build_enclosure.py`
reads the parameter table in section 4, loads it into the `Params` spreadsheet of
the FreeCAD model, and drives the geometry from it. To change the design, edit
section 4 and rebuild (section 10).

## 1. Product summary

A two-part enclosure for a Raspberry Pi 5 used as an edge device. It is made of a
low **base tray** and a deep **lid**, clamped together through the board by four
screws hidden on the underside. The lid carries the engraved name **Protovision Lab**.

| Item | Value |
|---|---|
| Overall size, without feet | 91.6 × 61.8 × 29.3 |
| Parts to make | 2 (base, lid) |
| Primary process | FDM 3D printing, 0.4 nozzle, no supports |
| Material | PETG or ASA; PLA only for cool, light-duty use |
| Cooling | Passive vents; internal room for the official Active Cooler |
| Mounting | Desktop on 4 rubber feet, or wall on 2 keyholes |

### Features

1. Every external port is reachable: USB-C power, 2 × micro-HDMI, 4 × USB-A, Ethernet.
2. Recesses around USB-C and micro-HDMI so that cable overmolds can seat fully.
3. microSD card can be changed without opening the case.
4. Integrated flexible power button, with an engraved power symbol.
5. Status LED window.
6. Vents in the roof, back, left side and floor for bottom-to-top airflow.
7. Overlapping (shiplap) joint with a deliberate 0.2 shadow line, plus keys that
   locate the lid and close the gap under each port.
8. Steel M2.5 threads (captive nuts), so the case can be reopened many times.
9. Recesses for feet, blind wall-mount keyholes and engraved port labels.

### Not included in revision A

- No opening for a GPIO ribbon, camera/display ribbon or PoE/M.2 HAT. HATs do not
  fit under the lid.
- No ingress (IP) rating. The case is ventilated and for indoor use.

## 2. Reference data: Raspberry Pi 5

**Coordinate system.** Origin at the board corner nearest the USB-C port, on the
board's *underside*. X runs along the 85 side towards USB/Ethernet, Y runs towards
the GPIO header, Z is up.

Sources: [D] official mechanical drawing, [S] measured from the official STEP model.
Raspberry Pi marks both as approximate and for reference only.

| Feature | X | Y | Z | Source |
|---|---|---|---|---|
| Board outline, corner radius 3 | 0 to 85 | 0 to 56 | 0 to 1.34 | D, S |
| Mounting holes, 4 × Ø2.7 | 3.5 / 61.5 | 3.5 / 52.5 | through | D |
| Cooler holes, 2 × Ø3 | 3.5 / 61.5 | 9.5 / 46.5 | through | D |
| USB-C power, centre X 11.2 | 6.73 to 15.67 | from −1.20 | 0.34 to 4.60 | D, S |
| micro-HDMI 0, centre X 25.8 | 22.20 to 29.40 | from −1.63 | 0.24 to 4.68 | D, S |
| micro-HDMI 1, centre X 39.2 | 35.60 to 42.80 | from −1.63 | 0.24 to 4.68 | D, S |
| Ethernet | to 88.05 | 2.28 to 18.21 | to 14.64 | S |
| USB-A stack 1 | to 88.00 | 21.75 to 36.25 | to 17.53 | S |
| USB-A stack 2 | to 87.78 | 39.75 to 54.25 | to 17.36 | S |
| Power button actuator, centre Y 18.4 | from −0.45 | 17.32 to 19.48 | 1.95 to 4.12 | D, S |
| Status LED, centre Y 13.3 | from 0.16 | 11.70 to 14.90 | 1.34 to 2.34 | D, S |
| microSD card, inserted | from about −1.8 | about 22.6 to 33.6 | −1.42 to 0 | D (scaled) |
| GPIO header | 7.10 to 57.90 | 49.96 to 55.04 | to 9.88 | S |
| Lowest underside component | | | −1.45 | S |

**Active Cooler** (official drawing): 63.5 × 42.5 footprint, 13.7 overall height
including its push pins. Taking 13.7 above the board top as the worst case, its
highest point is Z 15.04.

## 3. Design decisions

| Decision | Reason |
|---|---|
| Split line just below the board; ports are open-bottomed notches in the lid | The board drops straight in, ports end up almost flush, and the lid prints roof-down without supports |
| Screws pass base → board → lid post → nut | One set of four screws holds everything; no visible fasteners from above |
| Lid posts Ø5.2 below Z 13, Ø8.5 above | The cooler's pins are only 6 from the mounting holes, so the posts must stay slim until they are above the pins |
| Captive nuts instead of heat-set inserts | An insert needs a wider post end than the cooler allows |
| The posts clamp the board; the outer joint keeps a 0.2 gap | The board is held firmly whatever the print tolerance, and the gap reads as a design line |
| Slots 2.2 wide | Good airflow while keeping fingers and larger objects out |
| Keyholes are closed on the inside | The wall screw's head cannot touch the underside of the board |

## 4. Design parameters

Values starting with `=` are derived from the others. Names are used directly as
aliases in the FreeCAD spreadsheet.

<!-- PARAMS:BEGIN -->
| Parameter | Value | Description |
|---|---|---|
| pcb_l | 85 | Board length |
| pcb_w | 56 | Board width |
| pcb_t | 1.34 | Board thickness |
| hole_x1 | 3.5 | Mounting hole X, left |
| hole_x2 | 61.5 | Mounting hole X, right |
| hole_y1 | 3.5 | Mounting hole Y, front |
| hole_y2 | 52.5 | Mounting hole Y, back |
| wall | 2.4 | Side wall thickness |
| roof | 2.4 | Roof thickness |
| floor_t | 2.4 | Floor thickness |
| clr_left | 0.7 | Board edge to inner wall, left |
| clr_right | 1.1 | Board edge to inner wall, right |
| clr_side | 0.5 | Board edge to inner wall, front and back |
| r_outer | 6 | Outer vertical corner radius |
| standoff_h | 4 | Floor to board underside |
| ceiling_z | 20.5 | Inside face of the roof |
| cham_top | 1.6 | Chamfer around the roof |
| cham_bottom | 1 | Chamfer around the floor |
| out_x0 | =-clr_left - wall | Outer left face |
| out_x1 | =pcb_l + clr_right + wall | Outer right face |
| out_y0 | =-clr_side - wall | Outer front face |
| out_y1 | =pcb_w + clr_side + wall | Outer back face |
| out_l | =out_x1 - out_x0 | Overall length |
| out_w | =out_y1 - out_y0 | Overall width |
| z_floor | =-standoff_h | Top of the floor |
| z_bottom | =z_floor - floor_t | Underside of the case |
| z_top | =ceiling_z + roof | Top of the case |
| rim_z | -2.4 | Base outer rim |
| rim_gap | 0.2 | Shadow line between base and lid |
| lip_t | 1.1 | Base lip thickness |
| lip_top | -0.4 | Top of the base lip and port keys |
| lip_clr | 0.2 | Side clearance, lip to lid |
| rabbet_top | 0.1 | Top of the lid recess that receives the lip |
| key_clr | 0.2 | Side clearance of the port keys, each side |
| port_clr | 0.4 | Clearance around connectors |
| usbc_x0 | 6.73 | USB-C left side |
| usbc_x1 | 15.67 | USB-C right side |
| usbc_top | 4.6 | USB-C top |
| hdmi0_x0 | 22.2 | HDMI 0 left side |
| hdmi0_x1 | 29.4 | HDMI 0 right side |
| hdmi1_x0 | 35.6 | HDMI 1 left side |
| hdmi1_x1 | 42.8 | HDMI 1 right side |
| hdmi_top | 4.68 | HDMI top |
| relief_z | 3 | Centre height of the overmold recesses |
| relief_h | 8 | Overmold recess height |
| relief_d | 1 | Overmold recess depth |
| relief_usbc_w | 13.4 | USB-C recess width |
| relief_hdmi_w | 12 | HDMI recess width |
| relief_r | 2 | Overmold recess corner radius |
| eth_y0 | 2.28 | Ethernet front side |
| eth_y1 | 18.21 | Ethernet back side |
| eth_top | 14.64 | Ethernet top |
| usba1_y0 | 21.75 | USB-A stack 1 front side |
| usba1_y1 | 36.25 | USB-A stack 1 back side |
| usba2_y0 | 39.75 | USB-A stack 2 front side |
| usba2_y1 | 54.25 | USB-A stack 2 back side |
| usba_top | 17.53 | USB-A top |
| sd_y0 | 21.6 | microSD opening front side |
| sd_y1 | 34.6 | microSD opening back side |
| sd_top | 2.5 | microSD opening top |
| sd_reach | 2 | How far the opening extends under the board |
| btn_y | 18.35 | Power button centre |
| btn_w | 5.5 | Power button width |
| btn_gap | 0.5 | Gap around the button |
| btn_z0 | 0.7 | Button lower edge |
| btn_pad_z | 6.5 | Top of the thick button pad |
| btn_root_z | 17 | Where the flexible arm joins the wall |
| btn_arm_t | 1.2 | Flexible arm thickness |
| btn_proud | 0.4 | Button height above the wall |
| led_y | 13.3 | LED window centre Y |
| led_z | 1.85 | LED window centre Z |
| led_d | 2.4 | LED window diameter |
| screw_d | 2.9 | M2.5 clearance hole |
| head_d | 5.2 | Screw head counterbore diameter |
| head_h | 2.7 | Screw head counterbore depth |
| standoff_d | 6.4 | Base standoff diameter |
| post_d | 5.2 | Lid post diameter, lower part |
| post_step_z | 13 | Where the lid post widens |
| post_d2 | 8.5 | Lid post diameter, upper part |
| nut_af | 5.2 | Nut slot width (M2.5 nut is 5.0) |
| nut_h | 2.3 | Nut slot height (M2.5 nut is 2.0) |
| nut_z | 13.6 | Bottom of the nut slot |
| screw_top_z | 17.3 | End of the screw hole |
| vent_w | 2.2 | Vent slot width |
| roof_vent_n | 13 | Roof slots, count |
| roof_vent_pitch | 4.6 | Roof slots, pitch |
| roof_vent_y0 | 19 | Roof slots, front end |
| roof_vent_l | 29 | Roof slots, length |
| back_vent_n | 9 | Back slots, count |
| back_vent_pitch | 5 | Back slots, pitch |
| back_vent_x0 | 12.5 | First back slot centre |
| left_vent_n | 4 | Left slots, count |
| left_vent_pitch | 5 | Left slots, pitch |
| left_vent_y0 | 29 | First left slot centre |
| side_vent_z0 | 7.5 | Side slots, lower end |
| side_vent_h | 9.5 | Side slots, height |
| floor_vent_n | 10 | Floor slots per row, count |
| floor_vent_pitch | 5 | Floor slots, pitch |
| floor_vent_l | 8 | Floor slots, length |
| floor_vent_y1 | 10 | Floor slots, front row start |
| floor_vent_y2 | 37.5 | Floor slots, back row start |
| foot_d | 8.4 | Foot recess diameter, for Ø8 feet |
| foot_h | 0.8 | Foot recess depth |
| foot_x1 | 14 | Feet X, left |
| foot_x2 | 79 | Feet X, right |
| foot_y1 | 5 | Feet Y, front |
| foot_y2 | 51 | Feet Y, back |
| key_x1 | 22 | Wall keyhole X, left |
| key_x2 | 62 | Wall keyhole X, right (40 spacing) |
| key_y | 24 | Keyhole entry centre |
| key_travel | 7 | Keyhole slide distance |
| key_head_d | 7 | Entry hole, for M3 pan head or 3 mm wood screw |
| key_slot_w | 3.6 | Keyhole neck width |
| key_lip | 1.5 | Material the screw head hooks behind |
| key_pocket | 2.5 | Room for the screw head |
| key_cap | 0.8 | Cover between screw head and board |
| logo_size | 7.2 | "Protovision Lab" capital letter height (strokes about 1.6) |
| logo_y | 8 | "Protovision Lab" centre Y |
| logo_depth | 0.8 | Engraving depth |
| label_size | 2.4 | Port label capital height (strokes about 0.5) |
| label_z | 8.8 | Port label centre height |
| label_depth | 0.5 | Port label depth |
<!-- PARAMS:END -->

## 5. Engraving

| Text | Where | Style |
|---|---|---|
| **Protovision Lab** | Roof, centred in X, in front of the vents, readable from the front | Noto Sans Display Bold, 0.8 deep |
| PWR, HDMI0, HDMI1 | Front face, above each port | Noto Sans Display Bold, 0.5 deep |
| Power symbol | Power button | 0.4 deep |

## 6. Power button check

The button hangs on an arm 1.2 thick, 5.5 wide and 10.5 long. For the 0.45 travel
needed (0.25 gap plus about 0.2 switch travel), using E = 2000 MPa for PETG:

- Peak strain 1.5·t·δ/L² ≈ 0.73 %, below the roughly 2 % commonly allowed for
  repeated flexing of PETG.
- Force to bend the arm 3·E·I·δ/L³ ≈ 1.8 N, in addition to the switch's own force.

This is a hand calculation that has not been tested on a printed part.

## 7. Bill of materials

| Qty | Item |
|---|---|
| 1 | Base, printed |
| 1 | Lid, printed |
| 4 | M2.5 × 20 socket head cap screw (ISO 4762) |
| 4 | M2.5 hex nut (ISO 4032), 5.0 across flats, 2.0 thick |
| 4 | Self-adhesive rubber foot, Ø8 × 2 or thicker |
| 1 | Raspberry Pi 5; Active Cooler recommended |
| 2 | M3 pan head or 3 mm wood screw, for wall mounting only |

## 8. Manufacturing

| Setting | Value |
|---|---|
| Orientation | Base: floor down. Lid: roof down. The STL files are already oriented |
| Layer height | 0.2 |
| Walls | 4 perimeters |
| Infill | 25 % gyroid or more |
| Supports | None |
| First layer | Tune elephant-foot compensation; the engraved name is on the lid's first layers |

Print the lid first and test the fit of one screw, nut and the power button before
making a batch. If the lid is tight on the base, raise `lip_clr` and `key_clr` by 0.05.

### Assembly

1. Fit the Active Cooler to the board and plug in its fan cable. Remove the microSD card.
2. Slide the four nuts into the slots in the lid posts.
3. Place the board on the base standoffs.
4. Lower the lid straight down over the ports.
5. Turn the case over, fit the four screws and tighten gently (about 0.3 N·m).
6. Stick on the feet and insert the microSD card.

## 9. Acceptance criteria

`scripts/verify_enclosure.py` checks each of these against the finished model.

| # | Requirement |
|---|---|
| A1 | Base and lid are each one valid, closed solid |
| A2 | Overall size matches section 1 within 0.05 (button protrusion excluded) |
| A3 | No overlap between base and lid |
| A4 | No overlap between the case and any Pi 5 part that could reach it (official STEP model) |
| A5 | No overlap with the Active Cooler envelope |
| A6 | Straight-down assembly: raising the lid does not collide with the board or base |
| A7 | All port openings, the LED window, screw holes and vents are open all the way through |
| A8 | The engraved text is present and leaves at least 1.2 of roof |
| A9 | Exported STL files are watertight |

## 10. Files and rebuilding

| File | Purpose |
|---|---|
| `spec.md` | This specification |
| `.mcp.json` | Connects Claude Code to FreeCAD |
| `cad/ProtovisionLab_Pi5_Enclosure.FCStd` | Parametric FreeCAD model |
| `cad/fonts/NotoSansDisplay-Bold.ttf` | Font for the engraving |
| `cad/reference/pi5_reference.brep` | Reduced official Pi 5 model: large parts plus everything near the case |
| `export/*.stl`, `export/*.step` | Files for printing and for other CAD tools |
| `scripts/build_enclosure.py` | Rebuilds the model from section 4 |
| `scripts/verify.sh` | Runs the checks in section 9 (about 1 minute) and writes the export files |
| `scripts/verify_enclosure.py` | The checks themselves |
| `cad/ProtovisionLab_Pi5_Exploded.FCStd` | Exploded view, a copy that does not update by itself |
| `scripts/exploded_view.py`, `scripts/label_exploded_view.py` | Rebuild the exploded view and its labelled picture |
| `renders/*.png` | Pictures of the model |

With FreeCAD open, ask Claude Code to *"rebuild the enclosure from spec.md"*; it runs
the build script through the FreeCAD MCP server. Then run `scripts/verify.sh`. Small changes can also be made in
the `Params` spreadsheet inside FreeCAD, but copy them back here or the next rebuild
will overwrite them. Slot counts only change on a rebuild.

## 11. Sources

- [Raspberry Pi 5 mechanical drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf)
- [Raspberry Pi 5 STEP model](https://datasheets.raspberrypi.com/rpi5/RaspberryPi5-step.zip) (MIT licence)
- [Active Cooler mechanical drawing](https://datasheets.raspberrypi.com/cooling/raspberry-pi-active-cooler-mechanical-drawing.pdf)
- [FreeCAD MCP](https://github.com/neka-nat/freecad-mcp)

Overmold recess sizes are design estimates, since no official overmold drawing was
found. Check them against the cables you plan to use.
