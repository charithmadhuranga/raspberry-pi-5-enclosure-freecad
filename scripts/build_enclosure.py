"""Build the Protovision Lab Raspberry Pi 5 enclosure in FreeCAD from spec.md.

Run inside FreeCAD, through the freecad-mcp `execute_code` tool or the Python console:

    import runpy; runpy.run_path("/path/to/repo/scripts/build_enclosure.py")

Every dimension is an expression on the `Params` spreadsheet, which is filled
from the parameter table in spec.md, so the model stays editable afterwards.
"""
import os
import re

import Draft
import FreeCAD as App
import Part

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = "ProtovisionLab_Pi5_Enclosure"
FONT = "./fonts/NotoSansDisplay-Bold.ttf"  # relative to the saved model, so the project can be moved
V = App.Vector

# ------------------------------------------------------------------ parameters
spec = open(os.path.join(ROOT, "spec.md"), encoding="utf-8").read()
table = spec.split("<!-- PARAMS:BEGIN -->")[1].split("<!-- PARAMS:END -->")[0]
params = []
for line in table.strip().splitlines()[2:]:
    name, value, desc = [c.strip() for c in line.strip().strip("|").split("|")]
    params.append((name, value, desc))
NAMES = {p[0] for p in params}
LOGO = re.search(r"^\| \*\*(.+?)\*\* \| Roof", spec, re.M).group(1)  # section 5

if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)
doc.saveAs(os.path.join(ROOT, "cad", DOC + ".FCStd"))  # the font path needs a saved file
sheet = doc.addObject("Spreadsheet::Sheet", "Params")
for col, head in zip("ABC", ("Parameter", "Value", "Description")):
    sheet.set(col + "1", head)
sheet.setStyle("A1:C1", "bold")
sheet.setColumnWidth("A", 150)
sheet.setColumnWidth("C", 380)
for row, (name, value, desc) in enumerate(params, start=2):
    sheet.set(f"A{row}", name)
    sheet.set(f"B{row}", value)
    sheet.setAlias(f"B{row}", name)
    sheet.set(f"C{row}", desc)
doc.recompute()


def P(name):
    return float(getattr(sheet, name))


def ex(expr):
    """Turn 'wall + 2' into 'Params.wall + 2'."""
    return re.sub(r"[A-Za-z_]\w*", lambda m: "Params." + m.group() if m.group() in NAMES else m.group(), str(expr))


# --------------------------------------------------------------------- helpers
def bind(obj, prop, expr):
    obj.setExpression(prop, ex(expr))


def place(obj, x, y, z):
    for axis, e in zip("xyz", (x, y, z)):
        bind(obj, f"Placement.Base.{axis}", e)


def box(name, x, y, z, dx, dy, dz):
    o = doc.addObject("Part::Box", name)
    for prop, e in zip(("Length", "Width", "Height"), (dx, dy, dz)):
        bind(o, prop, e)
    place(o, x, y, z)
    return o


def cyl(name, x, y, z, d, h, axis="z"):
    o = doc.addObject("Part::Cylinder", name)
    if axis == "x":
        o.Placement.Rotation = App.Rotation(V(0, 1, 0), 90)
    bind(o, "Radius", f"({d}) / 2")
    bind(o, "Height", h)
    place(o, x, y, z)
    return o


def rprism(name, x, y, z, dx, dy, length, r, axis="z"):
    """Rounded rectangle extruded along +z, +y or +x.

    axis z: dx along X, dy along Y. axis y: dx along X, dy along Z.
    axis x: dx along Y, dy along Z.
    """
    rot, direction = {
        "z": (App.Rotation(), V(0, 0, 1)),
        "y": (App.Rotation(V(1, 0, 0), 90), V(0, 1, 0)),
        "x": (App.Rotation(V(1, 1, 1), 120), V(1, 0, 0)),
    }[axis]
    rect = Draft.make_rectangle(10, 10, App.Placement(V(), rot), face=True)
    rect.Label = name + "_Profile"
    bind(rect, "Length", dx)
    bind(rect, "Height", dy)
    bind(rect, "FilletRadius", r)
    place(rect, x, y, z)
    o = doc.addObject("Part::Extrusion", name)
    o.Base = rect
    o.DirMode = "Custom"
    o.Dir = direction
    o.Solid = True
    bind(o, "LengthFwd", length)
    return o


def fuse(name, parts):
    o = doc.addObject("Part::MultiFuse", name)
    o.Shapes = parts
    return o


def cut(name, base, tool):
    o = doc.addObject("Part::Cut", name)
    o.Base, o.Tool = base, tool
    return o


def group(name, parts):
    """Compound of tools that do not touch each other."""
    o = doc.addObject("Part::Compound", name)
    o.Links = parts
    return o


def text(name, string, size, depth, rotation, direction, center):
    """Engraving tool. `center` = three expressions for the middle of the text."""
    s = Draft.make_shapestring(String=string, FontFile=FONT, Size=P(size))
    s.Label = name + "_Text"
    s.Justification = "Middle-Center"
    s.JustificationReference = "Shape Height"
    bind(s, "Size", size)
    s.Placement.Rotation = rotation
    place(s, *center)
    o = doc.addObject("Part::Extrusion", name)
    o.Base = s
    o.DirMode = "Custom"
    o.Dir = direction
    o.Solid = True
    bind(o, "LengthFwd", f"{depth} + 1")
    return o


def chamfer(name, base, size, top):
    """Chamfer the full outline of the top or bottom face."""
    doc.recompute()
    bb = base.Shape.BoundBox
    z = bb.ZMax if top else bb.ZMin
    ids = [i for i, e in enumerate(base.Shape.Edges, 1)
           if abs(e.BoundBox.ZMin - z) < 1e-6 and abs(e.BoundBox.ZMax - z) < 1e-6]
    o = doc.addObject("Part::Chamfer", name)
    o.Base = base
    o.Edges = [(i, P(size), P(size)) for i in ids]
    return o


HOLES = [("FL", "hole_x1", "hole_y1", 1), ("BL", "hole_x1", "hole_y2", 1),
         ("FR", "hole_x2", "hole_y1", -1), ("BR", "hole_x2", "hole_y2", -1)]
FRONT = [("USBC", "usbc_x0", "usbc_x1", "usbc_top", "relief_usbc_w"),
         ("HDMI0", "hdmi0_x0", "hdmi0_x1", "hdmi_top", "relief_hdmi_w"),
         ("HDMI1", "hdmi1_x0", "hdmi1_x1", "hdmi_top", "relief_hdmi_w")]
RIGHT = [("Ethernet", "eth_y0", "eth_y1", "eth_top"),
         ("USBA1", "usba1_y0", "usba1_y1", "usba_top"),
         ("USBA2", "usba2_y0", "usba2_y1", "usba_top")]


def shell(name, inset, z, length):
    """Rounded prism following the case outline, inset from the outer face."""
    return rprism(name, f"out_x0 + {inset}", f"out_y0 + {inset}", z,
                  f"out_l - 2 * ({inset})", f"out_w - 2 * ({inset})", length, f"r_outer - ({inset})")


def reliefs(prefix):
    return [rprism(f"{prefix}{n}_Relief", f"({a} + {b}) / 2 - {w} / 2", "out_y0 - 1", "relief_z - relief_h / 2",
                   w, "relief_h", "relief_d + 1", "relief_r", "y") for n, a, b, _, w in FRONT]


# ------------------------------------------------------------------------ base
outer = chamfer("Base_Outer", shell("Base_Blank", "0", "z_bottom", "lip_top - z_bottom"), "cham_bottom", False)
hollow = cut("Base_Tray", outer, shell("Base_Cavity", "wall", "z_floor", "standoff_h + 5"))

# Rim step that leaves the inner lip standing, except at the port keys.
ring = cut("Base_RimRing", box("Base_RimSlab", "out_x0 - 1", "out_y0 - 1", "rim_z", "out_l + 2", "out_w + 2", "5"),
           shell("Base_LipCore", "wall - lip_t", "rim_z - 1", "8"))
keys = [box(f"Base_Key_{n}", f"{a} - port_clr + key_clr", "out_y0 - 2", "rim_z - 1",
            f"{b} - {a} + 2 * (port_clr - key_clr)", "wall + 2", "8") for n, a, b, _, _ in FRONT]
keys += [box(f"Base_Key_{n}", "out_x1 - wall", f"{a} - port_clr + key_clr", "rim_z - 1",
             "wall + 2", f"{b} - {a} + 2 * (port_clr - key_clr)", "8") for n, a, b, _ in RIGHT]
stepped = cut("Base_Stepped", hollow, cut("Base_RimCut", ring, group("Base_Keys", keys)))

adds = [stepped]
adds += [cyl(f"Base_Standoff_{n}", x, y, "z_floor - 0.5", "standoff_d", "standoff_h + 0.5") for n, x, y, _ in HOLES]
KEYS = [("L", "key_x1"), ("R", "key_x2")]
pocket_top = "z_bottom + key_lip + key_pocket"
adds += [box(f"Base_KeyholeBoss_{n}", f"{x} - key_head_d / 2 - 1.2", "key_y - key_head_d / 2 - 1.2", "z_floor - 0.5",
             "key_head_d + 2.4", "key_travel + key_head_d + 2.4", f"{pocket_top} + key_cap - z_floor + 0.5")
         for n, x in KEYS]
solid = fuse("Base_Solid", adds)

tools = []
for n, x, y, _ in HOLES:
    tools.append(fuse(f"Base_Screw_{n}", [cyl(f"Base_ScrewHole_{n}", x, y, "z_bottom - 1", "screw_d", "1 - z_bottom + 1"),
                                          cyl(f"Base_ScrewHead_{n}", x, y, "z_bottom - 1", "head_d", "head_h + 1")]))
for n, x in KEYS:
    tools.append(fuse(f"Base_Keyhole_{n}", [
        cyl(f"Base_KeyEntry_{n}", x, "key_y", "z_bottom - 1", "key_head_d", "key_lip + key_pocket + 1"),
        rprism(f"Base_KeyNeck_{n}", f"{x} - key_slot_w / 2", "key_y - key_slot_w / 2", "z_bottom - 1", "key_slot_w",
               "key_travel + key_slot_w", "key_lip + 2", "key_slot_w * 0.49"),
        rprism(f"Base_KeyPocket_{n}", f"{x} - key_head_d / 2", "key_y - key_head_d / 2", "z_bottom + key_lip", "key_head_d",
               "key_travel + key_head_d", "key_pocket", "key_head_d * 0.49")]))
for i in (1, 2):
    for j in (1, 2):
        tools.append(cyl(f"Base_Foot_{i}{j}", f"foot_x{i}", f"foot_y{j}", "z_bottom - 1", "foot_d", "foot_h + 1"))
n = int(P("floor_vent_n"))
for row in (1, 2):
    for i in range(n):
        tools.append(rprism(f"Base_Vent_{row}_{i + 1:02d}",
                            f"(out_x0 + out_x1) / 2 + ({i} - {(n - 1) / 2}) * floor_vent_pitch - vent_w / 2",
                            f"floor_vent_y{row}", "z_bottom - 1", "vent_w", "floor_vent_l", "floor_t + 2", "vent_w * 0.49"))
tools.append(box("Base_SD_Opening", "out_x0 - 1", "sd_y0", "z_bottom - 1", "sd_reach - out_x0 + 1", "sd_y1 - sd_y0", "20"))
tools += reliefs("Base_")
base = cut("Base", solid, group("Base_Cutters", tools))

# ------------------------------------------------------------------------- lid
outer = chamfer("Lid_Outer", shell("Lid_Blank", "0", "rim_z + rim_gap", "z_top - rim_z - rim_gap"), "cham_top", True)
hollow = cut("Lid_Shell", outer, shell("Lid_Cavity", "wall", "rim_z - 1", "ceiling_z - rim_z + 1"))
stepped = cut("Lid_Stepped", hollow, shell("Lid_Rabbet", "wall - lip_t - lip_clr", "rim_z - 1", "rabbet_top - rim_z + 1"))
adds = [stepped]
for n, x, y, _ in HOLES:
    adds.append(cyl(f"Lid_Post_{n}", x, y, "pcb_t", "post_d", "ceiling_z + 0.5 - pcb_t"))
    adds.append(cyl(f"Lid_PostTop_{n}", x, y, "post_step_z", "post_d2", "ceiling_z + 0.5 - post_step_z"))
adds.append(box("Lid_ButtonPad", "out_x0 - btn_proud", "btn_y - btn_w / 2 + 0.3", "btn_z0 + 0.3",
                "btn_proud + 0.5", "btn_w - 0.6", "btn_pad_z - btn_z0 - 0.6"))
solid = fuse("Lid_Solid", adds)

tools = []
for n, x, y, side in HOLES:
    # Nut slot opens towards the middle of the case.
    x0 = f"{x} - nut_af * 0.59" if side > 0 else f"{x} - post_d2"
    tools.append(fuse(f"Lid_Fastener_{n}", [
        cyl(f"Lid_ScrewHole_{n}", x, y, "pcb_t - 1", "screw_d", "screw_top_z - pcb_t + 1"),
        box(f"Lid_NutSlot_{n}", x0, f"{y} - nut_af / 2", "nut_z", "nut_af * 0.59 + post_d2", "nut_af", "nut_h")]))
for (n, a, b, top, _), relief in zip(FRONT, reliefs("Lid_")):
    notch = box(f"Lid_{n}_Notch", f"{a} - port_clr", "out_y0 - 2", "rim_z - 1", f"{b} - {a} + 2 * port_clr",
                "wall + 2.2", f"{top} + port_clr - rim_z + 1")
    tools.append(fuse(f"Lid_{n}_Opening", [notch, relief]))
for n, a, b, top in RIGHT:
    tools.append(box(f"Lid_{n}_Notch", "out_x1 - wall - 0.2", f"{a} - port_clr", "rim_z - 1", "wall + 2.2",
                     f"{b} - {a} + 2 * port_clr", f"{top} + port_clr - rim_z + 1"))
# Power button: U-shaped gap, thinned arm, and the microSD opening beside it.
y0, y1 = "btn_y - btn_w / 2", "btn_y + btn_w / 2"
tools.append(fuse("Lid_LeftOpenings", [
    box("Lid_BtnGapFront", "out_x0 - 2", f"{y0} - btn_gap", "rabbet_top", "wall + 2.2", "btn_gap", "btn_root_z - rabbet_top"),
    box("Lid_BtnGapBack", "out_x0 - 2", y1, "rabbet_top", "wall + 2.2", "btn_gap", "btn_root_z - rabbet_top"),
    box("Lid_BtnGapBottom", "out_x0 - 2", f"{y0} - btn_gap", "rabbet_top", "wall + 2.2", "btn_w + 2 * btn_gap", "btn_z0 - rabbet_top"),
    box("Lid_BtnArmRelief", "out_x0 - 2", f"{y0} - 0.1", "btn_pad_z", "wall - btn_arm_t + 2", "btn_w + 0.2", "btn_root_z - btn_pad_z"),
    box("Lid_SD_Opening", "out_x0 - 1", "sd_y0", "rim_z - 1", "wall + 1.2", "sd_y1 - sd_y0", "sd_top - rim_z + 1")]))
tools.append(cyl("Lid_LED_Window", "out_x0 - 1", "led_y", "led_z", "led_d", "wall + 1.5", "x"))
# Power symbol on the button: broken ring plus bar.
face, zc = "out_x0 - btn_proud", "(btn_z0 + btn_pad_z) / 2"
ring = cut("Lid_PowerRing", cyl("Lid_PowerRingOuter", f"{face} - 1", "btn_y", zc, "3.6", "1.4", "x"),
           fuse("Lid_PowerRingInner", [cyl("Lid_PowerRingCore", f"{face} - 2", "btn_y", zc, "2.4", "4", "x"),
                                       box("Lid_PowerRingGap", f"{face} - 2", "btn_y - 0.8", zc, "4", "1.6", "3")]))
tools.append(ring)
tools.append(box("Lid_PowerBar", f"{face} - 1", "btn_y - 0.3", f"{zc} + 0.3", "1.4", "0.6", "1.7"))
# Vents.
n = int(P("roof_vent_n"))
for i in range(n):
    tools.append(rprism(f"Lid_RoofVent_{i + 1:02d}",
                        f"(out_x0 + out_x1) / 2 + ({i} - {(n - 1) / 2}) * roof_vent_pitch - vent_w / 2",
                        "roof_vent_y0", "ceiling_z - 0.5", "vent_w", "roof_vent_l", "roof + 1", "vent_w * 0.49"))
for i in range(int(P("back_vent_n"))):
    tools.append(rprism(f"Lid_BackVent_{i + 1:02d}", f"back_vent_x0 + {i} * back_vent_pitch - vent_w / 2",
                        "out_y1 - wall - 0.5", "side_vent_z0", "vent_w", "side_vent_h", "wall + 1.5", "vent_w * 0.49", "y"))
for i in range(int(P("left_vent_n"))):
    tools.append(rprism(f"Lid_LeftVent_{i + 1:02d}", "out_x0 - 1", f"left_vent_y0 + {i} * left_vent_pitch - vent_w / 2",
                        "side_vent_z0", "vent_w", "side_vent_h", "wall + 1.5", "vent_w * 0.49", "x"))
# Engraving.
logo = text("Lid_Logo", LOGO, "logo_size", "logo_depth", App.Rotation(), V(0, 0, 1),
            ("(out_x0 + out_x1) / 2", "logo_y", "z_top - logo_depth"))
tools.append(logo)
for (n, a, b, _, _), label in zip(FRONT, ("PWR", "HDMI0", "HDMI1")):
    tools.append(text(f"Lid_Label_{n}", label, "label_size", "label_depth", App.Rotation(V(1, 0, 0), 90), V(0, -1, 0),
                      (f"({a} + {b}) / 2", "out_y0 + label_depth", "label_z")))
lid = cut("Lid", solid, group("Lid_Cutters", tools))

# Official Raspberry Pi 5 geometry (reduced), for reference and clash checks only.
pi = doc.addObject("Part::Feature", "Pi5_Reference")
pi.Label = "Raspberry Pi 5 (reference, do not print)"
pi_shape = Part.Shape()
pi_shape.read(os.path.join(ROOT, "cad/reference/pi5_reference.brep"))
pi.Shape = pi_shape

doc.recompute()
bad = [o.Name for o in doc.Objects if not o.isValid() or "Invalid" in o.State]
for o in (base, lid):
    s = o.Shape
    print(o.Name, "valid", s.isValid(), "solids", len(s.Solids), "vol", round(s.Volume, 1), s.BoundBox)
print("objects", len(doc.Objects), "broken", bad)

# ------------------------------------------------------------------ appearance
if App.GuiUp:
    for o in doc.Objects:
        if hasattr(o, "ViewObject") and o.ViewObject and o not in (base, lid, pi):
            o.ViewObject.Visibility = False
    base.ViewObject.ShapeColor = (0.16, 0.17, 0.19)
    lid.ViewObject.ShapeColor = (0.30, 0.33, 0.37)
    pi.ViewObject.ShapeColor = (0.10, 0.45, 0.25)
    for o in (base, lid, pi):
        o.ViewObject.Visibility = True
        o.ViewObject.LineWidth = 1

os.makedirs(os.path.join(ROOT, "export"), exist_ok=True)
doc.save()
print("saved")
