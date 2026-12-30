<div align="center">

# Protovision Lab: Raspberry Pi 5 Enclosure

**A two-part, 3D-printable case for the Raspberry Pi 5, designed in FreeCAD with Claude Code.**

[![Raspberry Pi 5](https://img.shields.io/badge/Raspberry%20Pi-5-C51A4A?logo=raspberrypi&logoColor=white)](https://www.raspberrypi.com/products/raspberry-pi-5/)
[![FreeCAD 1.1](https://img.shields.io/badge/FreeCAD-1.1-418FDE?logo=freecad&logoColor=white)](https://www.freecad.org/)
[![Designed with Claude Code](https://img.shields.io/badge/Designed%20with-Claude%20Code-D97757?logo=claude&logoColor=white)](https://claude.com/claude-code)
[![FreeCAD MCP](https://img.shields.io/badge/MCP-freecad--mcp-5A45FF)](https://github.com/neka-nat/freecad-mcp)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue)](LICENSE)
![Supports: none](https://img.shields.io/badge/Print%20supports-none-2EA44F)
![Status: prototype](https://img.shields.io/badge/Status-prototype%2C%20not%20yet%20printed-F2A900)

<img src="renders/exploded_view_labelled.png" alt="Labelled exploded view: lid, nuts, Active Cooler, Raspberry Pi 5, microSD card, base, screws and feet" width="760">

[Features](#features) · [Gallery](#gallery) · [Print and assemble](#print-and-assemble) · [Customise](#customise) · [How it was made](#how-it-was-made) · [Full specification](spec.md)

</div>

> [!IMPORTANT]
> This is revision A. It passes every digital check, but **no physical prototype has been
> printed yet**. Print one and test the fit before making more.

## Features

| | |
|---|---|
| **Ports** | USB-C power, 2 × micro-HDMI, 4 × USB-A and Ethernet, with recesses for USB-C and HDMI plugs |
| **microSD** | Swap the card without opening the case |
| **Power button and LED** | Built-in flexible button and a status LED window |
| **Cooling** | Vents in the roof, back, left side and floor; room for the official Active Cooler |
| **Assembly** | 4 hidden screws into steel nuts, so it can be reopened many times |
| **Mounting** | Rubber feet, or two wall-mount keyholes 40 mm apart |
| **Size** | 91.6 × 61.8 × 29.3 mm, without feet |

**Not supported in this revision:** HATs, and openings for GPIO, camera or display ribbon cables.

## Gallery

| Assembled | Ports |
|:---:|:---:|
| <img src="renders/assembled.png" alt="Assembled case with the Protovision Lab engraving" width="400"> | <img src="renders/assembled_ports.png" alt="Case seen from the port corner" width="400"> |
| **Board in the base** | **Inside the lid** |
| <img src="renders/board_in_base.png" alt="Raspberry Pi 5 sitting in the base" width="400"> | <img src="renders/lid_inside.png" alt="Inside of the lid with screw posts" width="400"> |
| **Power button, LED and microSD** | **Underside** |
| <img src="renders/left_side.png" alt="Left side with power button, LED window and microSD opening" width="400"> | <img src="renders/underside.png" alt="Underside with screw holes, feet recesses and keyholes" width="400"> |

## Print and assemble

### Files

| File | Use |
|---|---|
| [Base STL](export/ProtovisionLab_Pi5_base.stl) and [lid STL](export/ProtovisionLab_Pi5_lid.stl) | 3D printing, already in print orientation |
| [STEP](export/ProtovisionLab_Pi5_Enclosure.step) | Other CAD tools |
| [FreeCAD model](cad/ProtovisionLab_Pi5_Enclosure.FCStd) | Editable, parametric source |
| [Exploded model](cad/ProtovisionLab_Pi5_Exploded.FCStd) | Exploded view in 3D |

### Print settings

PETG or ASA · 0.4 mm nozzle · 0.2 mm layers · 4 walls · 25 % infill · no supports

### Hardware

| Qty | Part |
|:---:|---|
| 4 | M2.5 × 20 mm socket head cap screw |
| 4 | M2.5 hex nut |
| 4 | Ø8 mm self-adhesive rubber foot |
| 1 | Raspberry Pi Active Cooler (recommended) |

### Steps

1. Fit the Active Cooler to the board and remove the microSD card.
2. Slide the four nuts into the slots in the lid posts.
3. Place the board on the base, then lower the lid straight down over the ports.
4. Turn the case over and tighten the four screws gently.
5. Stick on the feet and insert the microSD card.

## Customise

The design is driven by the parameter table in [spec.md](spec.md#4-design-parameters).
Change a value, rebuild, and the model follows. The engraved name comes from section 5.

**Requirements:** [FreeCAD 1.1](https://www.freecad.org/), [uv](https://docs.astral.sh/uv/),
and for the AI workflow, [Claude Code](https://claude.com/claude-code) with the
[FreeCAD MCP add-on](https://github.com/neka-nat/freecad-mcp#quick-start) installed and running in FreeCAD.

```bash
git clone https://github.com/charithmadhuranga/raspberry-pi-5-enclosure-freecad.git
cd raspberry-pi-5-enclosure-freecad
claude
```

Approve the `freecad` server when asked (it is set up in [.mcp.json](.mcp.json)), then ask:

> Rebuild the enclosure from spec.md

<details>
<summary><b>Rebuild without Claude Code</b></summary>

In FreeCAD's Python console:

```python
import runpy
runpy.run_path("/path/to/repo/scripts/build_enclosure.py")
runpy.run_path("/path/to/repo/scripts/exploded_view.py")   # optional
```

Then check the result and write the STL and STEP files. This script expects the
Flatpak version of FreeCAD on Linux:

```bash
./scripts/verify.sh
```

To redraw the labels on the exploded picture:

```bash
uv run --no-project --with pillow python scripts/label_exploded_view.py
```

</details>

## How it was made

```mermaid
flowchart LR
    A[Official Pi 5 drawing<br/>and 3D model] --> B[spec.md<br/>parameters]
    B --> C[Claude Code]
    C -->|FreeCAD MCP| D[Parametric<br/>FreeCAD model]
    D --> E{Automated<br/>checks}
    E -->|fix| B
    E -->|pass| F[STL, STEP<br/>and renders]
```

The checks confirm that the parts are valid solids, that nothing collides with the board or
an estimated Active Cooler shape, that the lid can be lowered into place, that every opening
is clear, and that the STL files are watertight. See [section 9 of the spec](spec.md#9-acceptance-criteria).

<details>
<summary><b>Project structure</b></summary>

```text
├── spec.md                  Specification and design parameters
├── .mcp.json                Connects Claude Code to FreeCAD
├── cad/                     FreeCAD models, engraving font, Pi 5 reference
├── export/                  STL and STEP files
├── renders/                 Pictures
└── scripts/
    ├── build_enclosure.py       Builds the model from spec.md
    ├── exploded_view.py         Builds the exploded view
    ├── label_exploded_view.py   Adds the labels
    ├── verify_enclosure.py      Design checks and export
    └── verify.sh                Runs all checks in parallel
```

</details>

## License

The design files, scripts and documentation are released under the [MIT License](LICENSE).
The Raspberry Pi 5 reference model and the engraving font keep their own licences, listed below.

## Credits

- [FreeCAD MCP](https://github.com/neka-nat/freecad-mcp) by neka-nat connects Claude Code to FreeCAD.
- The Raspberry Pi 5 reference is reduced from the [official STEP model](https://datasheets.raspberrypi.com/rpi5/RaspberryPi5-step.zip), © Raspberry Pi Ltd, [MIT licence](cad/reference/LICENSE-RaspberryPi.txt).
- The engraving uses Noto Sans Display, under the [SIL Open Font License](cad/fonts/OFL.txt).

Raspberry Pi is a trademark of Raspberry Pi Ltd. This is an independent project and is not
affiliated with or endorsed by Raspberry Pi Ltd.
