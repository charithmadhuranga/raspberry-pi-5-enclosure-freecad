"""Create the exploded view from the finished enclosure model.

Run inside FreeCAD after build_enclosure.py, in the same way (see that file). Writes cad/ProtovisionLab_Pi5_Exploded.FCStd and
renders/exploded_view.png, plus label positions for label_exploded_view.py.
The main model is only read. Hardware, cooler and card are simplified.
"""
import json
import math
import os
import time

import FreeCAD as App
import FreeCADGui as Gui
import Part

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, DOC = "ProtovisionLab_Pi5_Enclosure", "ProtovisionLab_Pi5_Exploded"
V = App.Vector
# How far each part moves along Z (the card moves along X instead).
LIFT = {"lid": 78, "nut": 50, "cooler": 26, "board": 0, "base": -34, "foot": -48, "screw": -58}

src = App.listDocuments().get(SRC) or App.openDocument(f"{ROOT}/cad/{SRC}.FCStd")
p = lambda n: float(getattr(src.Params, n))
if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)


def add(name, label, shape, color, offset):
    o = doc.addObject("Part::Feature", name)
    o.Label = label
    o.Shape = shape
    o.Placement.Base = offset
    o.ViewObject.ShapeColor = color
    o.ViewObject.LineWidth = 1
    return o


def up(key):
    return V(0, 0, LIFT[key])


def hexagon(af, h, at):
    r = af / math.sqrt(3)
    pts = [at + V(r * math.sin(math.radians(60 * i)), r * math.cos(math.radians(60 * i)), 0) for i in range(7)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, h))


holes = [(x, y) for y in (p("hole_y1"), p("hole_y2")) for x in (p("hole_x1"), p("hole_x2"))]
feet = [(x, y) for y in (p("foot_y1"), p("foot_y2")) for x in (p("foot_x1"), p("foot_x2"))]
STEEL, BLACK = (0.72, 0.74, 0.77), (0.10, 0.10, 0.11)

add("Lid", "Lid", src.Lid.Shape.copy(), (0.36, 0.40, 0.45), up("lid"))
add("Base", "Base", src.Base.Shape.copy(), (0.24, 0.26, 0.29), up("base"))

board = add("Board", "Raspberry Pi 5", src.Pi5_Reference.Shape.copy(), (0.1, 0.45, 0.25), up("board"))
colors = []
for s in board.Shape.SubShapes:
    b = s.BoundBox
    if b.XLength > 80:
        c = (0.05, 0.42, 0.22)
    elif b.XMax > 86 or b.YMin < -1:
        c = (0.78, 0.79, 0.81)
    elif b.ZMax > 9 and b.XLength < 1:
        c = (0.85, 0.68, 0.25)
    elif b.XMin > 24 and b.XMax < 42 and b.YMax < 32:
        c = (0.70, 0.71, 0.73)
    else:
        c = (0.13, 0.13, 0.14)
    colors += [c + (1.0,)] * len(s.Faces)
if len(colors) == len(board.Shape.Faces):
    board.ViewObject.DiffuseColor = colors

# Active Cooler, simplified from its official drawing (sizes approximate).
plate = Part.makePolygon([V(x, y, 3.8) for x, y in ((.5, 6.3), (7, 6.3), (9, 9), (36, 9), (45, 18), (64, 18), (64, 48.8), (7, 48.8), (7, 15), (.5, 12.5), (.5, 6.3))])
sink = [Part.Face(plate).extrude(V(0, 0, 1.2))]
sink += [Part.makeBox(1.8, 39, 7.4, V(7.8 + 3.4 * i, 9.4, 4.9)) for i in range(6)]
add("Cooler", "Active Cooler (simplified)", Part.makeCompound(sink), (0.80, 0.82, 0.84), up("cooler"))
fan = Part.makeBox(30, 30, 7.4, V(27.5, 18, 5.6)).cut(Part.makeCylinder(10.5, 9, V(42.5, 33, 6.8)))
hub = Part.makeCylinder(5.5, 5.4, V(42.5, 33, 6.8))
blades = [Part.makeBox(4.4, 0.8, 4.6, V(5.2, -.4, 0)) for _ in range(9)]
for i, b in enumerate(blades):
    b.rotate(V(), V(0, 0, 1), 40 * i)
    b.translate(V(42.5, 33, 6.8))
add("CoolerFan", "Active Cooler fan (simplified)", Part.makeCompound([fan, hub] + blades), BLACK, up("cooler"))
pins = [q for x, y in ((3.5, 9.5), (61.5, 46.5)) for q in (hexagon(6, 1.6, V(x, y, 11)), Part.makeCylinder(1.4, 12.4, V(x, y, -1.4)))]
add("CoolerPins", "Active Cooler push pins (simplified)", Part.makeCompound(pins), (0.93, 0.93, 0.93), up("cooler"))

add("MicroSD", "microSD card", Part.makeBox(15, 11, 0.8, V(-1.8, 22.6, -1.2)), (0.12, 0.13, 0.20), V(-26, 0, 0))
seat = p("z_bottom") + p("head_h")
for i, (x, y) in enumerate(holes, 1):
    nut = hexagon(5, 2, V(x, y, p("nut_z") + .1)).cut(Part.makeCylinder(1.25, 4, V(x, y, p("nut_z") - 1)))
    add(f"Nut_{i}", f"M2.5 nut {i}", nut, (0.85, 0.70, 0.35), up("nut"))
    screw = Part.makeCylinder(1.25, 20, V(x, y, seat)).fuse(Part.makeCylinder(2.25, 2.5, V(x, y, seat - 2.5)))
    add(f"Screw_{i}", f"M2.5 x 20 screw {i}", screw.cut(hexagon(2, 1.3, V(x, y, seat - 2.6))), STEEL, up("screw"))
for i, (x, y) in enumerate(feet, 1):
    f = Part.makeCylinder(4, 2.4, V(x, y, p("z_bottom") + p("foot_h") - 2.4))
    add(f"Foot_{i}", f"Rubber foot {i}", f, (0.16, 0.16, 0.17), up("foot"))


def dashed(x, y, z0, z1):
    out, z = [], z0
    while z < z1 - .5:
        out.append(Part.makeLine(V(x, y, z), V(x, y, min(z + 2.6, z1))))
        z += 4.2
    return out


# Alignment lines, only in the open space between parts.
lb, bb = LIFT["lid"], LIFT["base"]
lines = []
for x, y in holes:
    tip = LIFT["screw"] + seat + 20
    lines += dashed(x, y, tip, bb + seat) + dashed(x, y, bb, 0)
    lines += dashed(x, y, p("pcb_t"), LIFT["nut"] + p("nut_z")) + dashed(x, y, LIFT["nut"] + p("nut_z") + 2.1, lb + p("pcb_t"))
for x, y in feet:
    lines += dashed(x, y, LIFT["foot"] + p("z_bottom") + .8, bb + p("z_bottom") + .8)
lines += [Part.makeLine(V(x, 28.1, -.8), V(x + 2, 28.1, -.8)) for x in range(-12, -2, 3)]
guide = doc.addObject("Part::Feature", "AlignmentLines")
guide.Shape = Part.makeCompound(lines)
guide.ViewObject.LineColor = (0.85, 0.30, 0.10)
guide.ViewObject.LineWidth = 2
doc.recompute()

# --------------------------------------------------------------------- picture
view = Gui.getDocument(DOC).mdiViewsOfType("Gui::View3DInventor")[0]


def settle(s=1.0):
    t = time.time()
    while time.time() - t < s:
        Gui.updateGui()
        time.sleep(.02)


W, H = 1800, 2200
rot = App.Rotation(V(0, 0, 1), 28).multiply(App.Rotation(V(1, 0, 0), 66))
view.setCameraType("Orthographic")
view.setCameraOrientation(rot.Q)
settle()
view.fitAll()
settle()
# Frame the assembly in the picture's own proportions.
right, upv, back = (rot.multVec(a) for a in (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)))
pts = [q.Point for o in doc.Objects for q in o.Shape.Vertexes[::3]]
us, vs = [q.dot(right) for q in pts], [q.dot(upv) for q in pts]
cu, cv = (min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2
height = max((max(vs) - min(vs)) * 1.06, (max(us) - min(us)) * 1.75 * H / W)
cam = view.getCameraNode()
cam.height.setValue(height * min(1, W / H))  # portrait pictures are scaled by width
cam.position.setValue(*(right * cu + upv * cv + back * 400))
cam.orientation.setValue(*rot.Q)  # set last: the view's own animation can undo setCameraOrientation
cam.nearDistance.setValue(50)
cam.farDistance.setValue(800)
view.redraw()
view.saveImage(f"{ROOT}/renders/exploded_view.png", W, H, "White")


def px(x, y, z):
    q = V(x, y, z)
    return [W / 2 + (q.dot(right) - cu) * H / height, H / 2 - (q.dot(upv) - cv) * H / height]


hx, hy = holes[1]
labels = [
    ["1", "Lid", "engraved, 3D printed", "R", px(88.5, 25, lb + 19.8)],
    ["2", "M2.5 nut × 4", "slide into the lid posts", "R", px(hx + 2.5, hy, LIFT["nut"] + 14.6)],
    ["3", "Active Cooler", "recommended, simplified here", "L", px(8, 9.4, LIFT["cooler"] + 9)],
    ["4", "Raspberry Pi 5", "", "R", px(88, 28, 9)],
    ["5", "microSD card", "goes in from the side", "L", px(-26, 23, -.8)],
    ["6", "Base", "3D printed", "R", px(88.5, 30, bb - 4)],
    ["7", "Rubber foot × 4", "Ø8 mm, self-adhesive", "R", px(feet[1][0] + 4, feet[1][1], LIFT["foot"] - 6.8)],
    ["8", "M2.5 × 20 screw × 4", "socket head, from below", "L", px(holes[0][0] - 1.25, holes[0][1], LIFT["screw"] + 2)],
]
json.dump(labels, open(f"{ROOT}/renders/.exploded_labels.json", "w"))
doc.saveAs(f"{ROOT}/cad/{DOC}.FCStd")
assert max(abs(a - b) for a, b in zip(cam.orientation.getValue().getValue(), rot.Q)) < 1e-4, "camera moved, run again"
print("parts", len(doc.Objects), "invalid", [o.Name for o in doc.Objects if not o.Shape.isValid()], "coloured", len(colors) == len(board.Shape.Faces))
