"""Check the finished model against section 9 of spec.md and export it.

Run with freecadcmd. CHECK selects one part of the work so that the parts can
run at the same time: basic, pi, lift0 to lift8, lower, openings, export. Default: all.
"""
import math
import os
import sys
import traceback

import FreeCAD as App
import Part

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.environ.get("CHECK", "all")
V = App.Vector
failures = []


def report(tag, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'} {tag}: {detail}", flush=True)
    if not ok:
        failures.append(tag)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def overlap(a, b):
    return a.common(b).Volume if a.BoundBox.intersect(b.BoundBox) else 0.0


def main():
    doc = App.openDocument(os.path.join(ROOT, "cad/ProtovisionLab_Pi5_Enclosure.FCStd"))
    base, lid = doc.Base.Shape, doc.Lid.Shape
    pi = [s for s in doc.Pi5_Reference.Shape.SubShapes]
    p = lambda n: float(getattr(doc.Params, n))
    want = lambda n: CHECK in ("all", n)
    holes = [(x, y) for x in (p("hole_x1"), p("hole_x2")) for y in (p("hole_y1"), p("hole_y2"))]
    parts = (("base", base), ("lid", lid))

    if want("basic"):
        for n, s in parts:
            report("A1", s.isValid() and len(s.Solids) == 1 and s.Solids[0].isClosed(),
                   f"{n}: valid={s.isValid()} solids={len(s.Solids)} volume={s.Volume / 1000:.1f} cm3")
        bb = base.BoundBox
        size = (bb.XLength, bb.YLength, lid.BoundBox.ZMax - bb.ZMin)
        report("A2", all(abs(a - b) < 0.05 for a, b in zip(size, (91.6, 61.8, 29.3))),
               "size %.2f x %.2f x %.2f" % size)
        report("A3", overlap(base, lid) < 1e-4, f"base/lid overlap {overlap(base, lid):.5f} mm3, gap {base.distToShape(lid)[0]:.3f}")
        # Active Cooler, scaled from its drawing; heights are worst case.
        cooler = {"heatsink": box(7.3, 27.5, 8.9, 49.1, 1.5, 15.04), "fan": box(27.4, 57.6, 17.8, 48.2, 1.5, 15.04),
                  "pin front": Part.makeCylinder(3.2, 11, V(3.5, 9.5, 1.4)), "pin back": Part.makeCylinder(3.2, 11, V(61.5, 46.5, 1.4))}
        for n, s in cooler.items():
            report("A5", overlap(lid, s) < 1e-4, f"cooler {n}: clearance {lid.distToShape(s)[0]:.2f}")
        # Screw and nut stack: M2.5 x 20 from the counterbore seat.
        tip = p("z_bottom") + p("head_h") + 20
        report("A5", p("nut_z") + 2.0 + 0.4 < tip < p("screw_top_z"), f"screw tip z={tip:.2f}, nut top {p('nut_z') + 2:.2f}, hole end {p('screw_top_z'):.2f}")

    if want("pi"):
        for n, s in parts:
            hits = [(round(v, 4), str(q.BoundBox)) for q in pi for v in [overlap(s, q)] if v > 1e-4]
            report("A4", not hits, f"{n} against {len(pi)} Pi parts: {len(hits)} overlaps {hits[:6]}")

    lifts = [0.3, 1, 2, 3, 5, 8, 12, 16, 20]
    for k in range(len(lifts)):
        if want(f"lift{k}"):
            hits, mine = [], [lifts[k]]
            for dz in mine:
                up = lid.copy()
                up.translate(V(0, 0, dz))
                hits += [("base", dz)] if overlap(base, up) > 1e-4 else []
                hits += [(str(q.BoundBox), dz) for q in pi if overlap(up, q) > 1e-4]
            report("A6", not hits, f"lid lifted by {mine}: {len(hits)} collisions {hits[:4]}")
    if want("lower"):
        hits = []
        for dz in lifts:
            down = base.copy()
            down.translate(V(0, 0, -dz))
            hits += [(str(q.BoundBox), dz) for q in pi if overlap(down, q) > 1e-4]
        report("A6", not hits, f"board lowered into base, {lifts}: {len(hits)} collisions {hits[:4]}")

    if want("openings"):
        both = Part.makeCompound([base, lid])
        x0, x1, y0, y1 = (p(n) for n in ("out_x0", "out_x1", "out_y0", "out_y1"))
        zb, zt, vw = p("z_bottom"), p("z_top"), 0.8 * p("vent_w")
        probes = {}
        for n, a, b, t in (("USB-C", "usbc_x0", "usbc_x1", "usbc_top"), ("HDMI0", "hdmi0_x0", "hdmi0_x1", "hdmi_top"), ("HDMI1", "hdmi1_x0", "hdmi1_x1", "hdmi_top")):
            probes[n] = box(p(a), p(b), y0 - 1, y0 + p("wall") + .3, 0.2, p(t))
        for n, a, b, t in (("Ethernet", "eth_y0", "eth_y1", "eth_top"), ("USB-A 1", "usba1_y0", "usba1_y1", "usba_top"), ("USB-A 2", "usba2_y0", "usba2_y1", "usba_top")):
            probes[n] = box(x1 - p("wall") - .1, x1 + 1, p(a), p(b), 0, p(t))
        probes["microSD"] = box(x0 - 1, 0, 22.6, 33.6, -1.45, 0)
        probes["LED"] = Part.makeCylinder(1.1, p("wall") + 1, V(x0 - .5, p("led_y"), p("led_z")), V(1, 0, 0))
        for i, (x, y) in enumerate(holes):
            probes[f"screw {i + 1}"] = Part.makeCylinder(1.25, 23.6, V(x, y, zb - .1))
            side = 1 if x < 30 else -1
            nut = box(x - 2.5, x + 2.5, y - 2.5, y + 2.5, p("nut_z") + .1, p("nut_z") + 2.1)
            nut2 = nut.copy(); nut2.translate(V(5 * side, 0, 0))
            probes[f"nut path {i + 1}"] = nut.fuse(nut2)
        mid = (x0 + x1) / 2
        n = int(p("roof_vent_n"))
        for i in range(n):
            x = mid + (i - (n - 1) / 2) * p("roof_vent_pitch")
            probes[f"roof vent {i + 1}"] = box(x - vw / 2, x + vw / 2, p("roof_vent_y0") + 1.2, p("roof_vent_y0") + p("roof_vent_l") - 1.2, p("ceiling_z") - .2, zt + 1)
        for i in range(int(p("back_vent_n"))):
            x = p("back_vent_x0") + i * p("back_vent_pitch")
            probes[f"back vent {i + 1}"] = box(x - vw / 2, x + vw / 2, y1 - p("wall") - .2, y1 + 1, p("side_vent_z0") + 1.2, p("side_vent_z0") + p("side_vent_h") - 1.2)
        for i in range(int(p("left_vent_n"))):
            y = p("left_vent_y0") + i * p("left_vent_pitch")
            probes[f"left vent {i + 1}"] = box(x0 - 1, x0 + p("wall") + .2, y - vw / 2, y + vw / 2, p("side_vent_z0") + 1.2, p("side_vent_z0") + p("side_vent_h") - 1.2)
        n = int(p("floor_vent_n"))
        for r in (1, 2):
            for i in range(n):
                x, y = mid + (i - (n - 1) / 2) * p("floor_vent_pitch"), p(f"floor_vent_y{r}")
                probes[f"floor vent {r}.{i + 1}"] = box(x - vw / 2, x + vw / 2, y + 1.2, y + p("floor_vent_l") - 1.2, zb - 1, p("z_floor") + .2)
        blocked = {n: round(overlap(both, s), 3) for n, s in probes.items() if overlap(both, s) > 1e-3}
        report("A7", not blocked, f"{len(probes)} openings probed, blocked: {blocked}")
        text = doc.Lid_Logo.Shape
        tb = text.BoundBox
        cutaway = overlap(lid, text.common(box(tb.XMin, tb.XMax, tb.YMin, tb.YMax, zt - p("logo_depth"), zt)))
        area = text.Volume / (p("logo_depth") + 1)
        under = Part.makeBox(tb.XLength, tb.YLength, 1.2, V(tb.XMin, tb.YMin, zt - p("logo_depth") - 1.2 - .001))
        solid = overlap(lid, under) / under.Volume
        report("A8", cutaway < 1e-3 and area > 50 and solid > 0.9999 and doc.getObject("Lid_Logo").Base.String == "Protovision Lab",
               f"'{doc.getObject('Lid_Logo').Base.String}' engraved, area {area:.0f} mm2, width {tb.XLength:.1f}, 1.2 below is {solid * 100:.2f}% solid")

    if want("export"):
        import MeshPart
        out = os.path.join(ROOT, "export")
        for n, s in parts:
            s = s.copy()
            if n == "lid":
                s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
            b = s.BoundBox
            s.translate(V(-b.XMin, -b.YMin, -b.ZMin))
            m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.004, AngularDeflection=0.2, Relative=False)
            path = os.path.join(out, f"ProtovisionLab_Pi5_{n}.stl")
            m.write(path)
            import Mesh
            r = Mesh.Mesh(path)
            ok = r.isSolid() and not r.hasNonManifolds() and not r.hasSelfIntersections() and math.isclose(r.Volume, s.Volume, rel_tol=0.005)
            report("A9", ok, f"{n}.stl: closed={r.isSolid()} nonmanifold={r.hasNonManifolds()} selfint={r.hasSelfIntersections()} facets={r.CountFacets} volume {r.Volume / 1000:.2f}/{s.Volume / 1000:.2f} cm3")
        import Import
        Import.export([doc.Base, doc.Lid], os.path.join(out, "ProtovisionLab_Pi5_Enclosure.step"))
        back = Part.read(os.path.join(out, "ProtovisionLab_Pi5_Enclosure.step"))
        report("A9", len(back.Solids) == 2 and back.isValid(), f"STEP re-read: {len(back.Solids)} solids, valid={back.isValid()}")


try:
    main()
    print(f"DONE {CHECK}: {'all passed' if not failures else 'FAILED ' + ', '.join(failures)}", flush=True)
except BaseException:
    print("ERROR", CHECK, traceback.format_exc(), flush=True)
