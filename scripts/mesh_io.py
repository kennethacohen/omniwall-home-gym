#!/usr/bin/env python3
"""Pure Python 3 stdlib mesh builder, binary STL writer, and Bambu Studio .3MF exporter.

Self-contained geometry and packaging helpers for the OmniSlot v2 modular OmniWall
system. Requires no external pip packages and no local Bambu Studio installation.
"""

from __future__ import annotations

from collections import defaultdict
import copy
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import struct
from typing import Dict, List, Optional, Sequence, Tuple
import uuid
from xml.sax.saxutils import escape as xml_escape
import zipfile

INCH = 25.4
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
DEFAULT_PETG_CONFIG_PATH = TEMPLATES_DIR / "a1_petg_config.json"

UUID_NS = uuid.UUID("8b2d5f10-4c9a-4e2b-9f31-7a6d201c9e44")

CONTENT_TYPES_XML = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
 <Default Extension="png" ContentType="image/png"/>
 <Default Extension="gcode" ContentType="text/x.gcode"/>
</Types>
"""

ROOT_RELS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""

Point2D = Tuple[float, float]
Point3D = Tuple[float, float, float]
Tri = Tuple[int, int, int]


def det_uuid(name: str) -> str:
    return str(uuid.uuid5(UUID_NS, name))


# ---------------------------------------------------------------------------
# 2D polygon helpers & triangulator
# ---------------------------------------------------------------------------

def poly_area_2d(pts: Sequence[Point2D]) -> float:
    area = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return 0.5 * area


def cross2(a: Point2D, b: Point2D, c: Point2D) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def point_in_tri_inclusive(p: Point2D, a: Point2D, b: Point2D, c: Point2D, eps: float = 1e-9) -> bool:
    c1 = cross2(a, b, p)
    c2 = cross2(b, c, p)
    c3 = cross2(c, a, p)
    return c1 >= -eps and c2 >= -eps and c3 >= -eps


def ear_clip_ccw(pts: Sequence[Point2D]) -> List[Tri]:
    """Ear-clipping triangulator for a simple (or bridge-slit) CCW 2D polygon."""
    n = len(pts)
    if n < 3:
        raise ValueError(f"Polygon needs >=3 vertices, got {n}")
    if poly_area_2d(pts) <= 0:
        raise ValueError("ear_clip_ccw expects positive (CCW) area")

    idx = list(range(n))
    tris: List[Tri] = []
    guard = 0
    max_iters = n * n * 4

    while len(idx) > 3:
        guard += 1
        if guard > max_iters:
            raise RuntimeError(f"Ear clipping stalled with {len(idx)} vertices remaining")
        m = len(idx)
        clipped = False
        for k in range(m):
            i_prev = idx[(k - 1) % m]
            i_curr = idx[k]
            i_next = idx[(k + 1) % m]
            a, b, c = pts[i_prev], pts[i_curr], pts[i_next]
            area2 = cross2(a, b, c)
            if area2 <= 1e-10:
                continue

            blocked = False
            for j_idx in idx:
                if j_idx == i_prev or j_idx == i_curr or j_idx == i_next:
                    continue
                p = pts[j_idx]
                if (
                    (abs(p[0] - a[0]) < 1e-11 and abs(p[1] - a[1]) < 1e-11)
                    or (abs(p[0] - b[0]) < 1e-11 and abs(p[1] - b[1]) < 1e-11)
                    or (abs(p[0] - c[0]) < 1e-11 and abs(p[1] - c[1]) < 1e-11)
                ):
                    continue
                if point_in_tri_inclusive(p, a, b, c, eps=1e-9):
                    blocked = True
                    break
            if blocked:
                continue

            tris.append((i_prev, i_curr, i_next))
            del idx[k]
            clipped = True
            break

        if not clipped:
            raise RuntimeError(f"No valid ear found ({len(idx)} vertices left)")

    a, b, c = pts[idx[0]], pts[idx[1]], pts[idx[2]]
    if cross2(a, b, c) > 1e-10:
        tris.append((idx[0], idx[1], idx[2]))
    return tris


def _segment_hit_ray_right(m: Point2D, a: Point2D, b: Point2D) -> Tuple[bool, float]:
    """Check if horizontal ray from m toward +X intersects segment a-b."""
    ax, ay = a
    bx, by = b
    mx, my = m
    if (ay > my and by > my) or (ay < my and by < my):
        return False, float("inf")
    if abs(ay - by) < 1e-12:
        return False, float("inf")
    if (ay <= my < by) or (by <= my < ay):
        t = (my - ay) / (by - ay)
        x_int = ax + t * (bx - ax)
        if x_int >= mx - 1e-9:
            return True, x_int
    return False, float("inf")


def _in_interior_cone(prev_pt: Point2D, curr_pt: Point2D, next_pt: Point2D, target_pt: Point2D) -> bool:
    """Return True if ray curr->target lies inside the CCW polygon interior cone at curr."""
    vn = (next_pt[0] - curr_pt[0], next_pt[1] - curr_pt[1])
    vp = (prev_pt[0] - curr_pt[0], prev_pt[1] - curr_pt[1])
    vt = (target_pt[0] - curr_pt[0], target_pt[1] - curr_pt[1])
    an = math.atan2(vn[1], vn[0])
    ap = math.atan2(vp[1], vp[0])
    at = math.atan2(vt[1], vt[0])
    two_pi = 2.0 * math.pi
    span = (ap - an) % two_pi
    if span < 1e-12:
        span = two_pi
    ang = (at - an) % two_pi
    return 1e-11 < ang < span - 1e-11


def _bridge_hole_into_outer(outer: List[Point2D], hole_cw: List[Point2D]) -> List[Point2D]:
    """Splice one CW hole into a CCW outer loop using cone-aware Eberly bridging."""
    hi = max(range(len(hole_cw)), key=lambda i: (hole_cw[i][0], -hole_cw[i][1]))
    m = hole_cw[hi]

    best_x = float("inf")
    best_edge = -1
    no = len(outer)
    for i in range(no):
        a = outer[i]
        b = outer[(i + 1) % no]
        if b[1] <= a[1]:
            continue
        hit, x_int = _segment_hit_ray_right(m, a, b)
        if hit and x_int < best_x:
            best_x = x_int
            best_edge = i

    if best_edge < 0:
        raise RuntimeError(f"Bridge ray failed for hole vertex {m}")

    i0 = best_edge
    i1 = (i0 + 1) % no
    p0, p1 = outer[i0], outer[i1]
    if abs(best_x - p0[0]) < 1e-9 and abs(m[1] - p0[1]) < 1e-9:
        p_idx = i0
    elif abs(best_x - p1[0]) < 1e-9 and abs(m[1] - p1[1]) < 1e-9:
        p_idx = i1
    else:
        p_idx = i0 if p0[0] >= p1[0] else i1
    p_cand = outer[p_idx]

    ix = (best_x, m[1])
    tri_area = cross2(m, ix, p_cand)
    if abs(tri_area) > 1e-11:
        t_a, t_b, t_c = (m, ix, p_cand) if tri_area > 0 else (m, p_cand, ix)
        best_reflex = -1
        best_cos = -2.0
        best_dist2 = float("inf")
        for k in range(no):
            curr_pt = outer[k]
            if k == p_idx or (
                abs(curr_pt[0] - p_cand[0]) < 1e-9 and abs(curr_pt[1] - p_cand[1]) < 1e-9
            ):
                continue
            prev_pt = outer[(k - 1) % no]
            next_pt = outer[(k + 1) % no]
            if cross2(prev_pt, curr_pt, next_pt) >= -1e-11:
                continue
            if point_in_tri_inclusive(curr_pt, t_a, t_b, t_c, eps=1e-9):
                vx, vy = curr_pt[0] - m[0], curr_pt[1] - m[1]
                d2 = vx * vx + vy * vy
                if d2 < 1e-12:
                    continue
                cos_ang = vx / math.sqrt(d2)
                if cos_ang > best_cos + 1e-11 or (abs(cos_ang - best_cos) <= 1e-11 and d2 < best_dist2):
                    best_cos = cos_ang
                    best_dist2 = d2
                    best_reflex = k
        if best_reflex >= 0:
            p_idx = best_reflex

    p_final = outer[p_idx]
    matches = [
        k for k in range(no)
        if abs(outer[k][0] - p_final[0]) < 1e-9 and abs(outer[k][1] - p_final[1]) < 1e-9
    ]
    if len(matches) > 1:
        for k in matches:
            if _in_interior_cone(outer[(k - 1) % no], outer[k], outer[(k + 1) % no], m):
                p_idx = k
                break

    hole_rot = hole_cw[hi:] + hole_cw[:hi]
    return outer[: p_idx + 1] + hole_rot + [hole_rot[0], outer[p_idx]] + outer[p_idx + 1 :]


def triangulate_polygon_with_holes(
    outer_ccw: Sequence[Point2D], holes_cw: Sequence[Sequence[Point2D]]
) -> Tuple[List[Point2D], List[Tri]]:
    """Triangulate a CCW outer polygon with CW holes, returning vertices and local triangle indices."""
    poly = list(outer_ccw)
    if poly_area_2d(poly) <= 0:
        poly.reverse()

    norm_holes: List[List[Point2D]] = []
    for h in holes_cw:
        hl = list(h)
        if poly_area_2d(hl) >= 0:
            hl.reverse()
        norm_holes.append(hl)

    norm_holes.sort(key=lambda h: max(p[0] for p in h), reverse=True)
    for h in norm_holes:
        poly = _bridge_hole_into_outer(poly, h)

    tris = ear_clip_ccw(poly)
    return poly, tris


def rounded_rect_loop(
    cx: float, cy: float, w: float, h: float, r: float, segs_per_corner: int = 16, ccw: bool = True
) -> List[Point2D]:
    """Rounded rectangle loop with exact corner tangent endpoints."""
    hx = w / 2.0
    hy = h / 2.0
    corners = [
        (cx + hx - r, cy + hy - r, 0.0, math.pi / 2.0),
        (cx - hx + r, cy + hy - r, math.pi / 2.0, math.pi),
        (cx - hx + r, cy - hy + r, math.pi, 1.5 * math.pi),
        (cx + hx - r, cy - hy + r, 1.5 * math.pi, 2.0 * math.pi),
    ]
    pts: List[Point2D] = []
    for ox, oy, a0, a1 in corners:
        for k in range(segs_per_corner + 1):
            ang = a0 + (a1 - a0) * (k / segs_per_corner)
            pts.append((round(ox + r * math.cos(ang), 6), round(oy + r * math.sin(ang), 6)))
    if not ccw:
        pts.reverse()
    return pts


def _line_intersect(p1: Point2D, p2: Point2D, p3: Point2D, p4: Point2D) -> Point2D:
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-12:
        raise ValueError("Parallel lines in offset intersection")
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def _offset_seg_ccw(a: Point2D, b: Point2D, d: float) -> Tuple[Point2D, Point2D]:
    """Offset directed CCW boundary edge a->b inward (to the LEFT) by distance d."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    nx, ny = -dy / length, dx / length
    return ((a[0] + d * nx, a[1] + d * ny), (b[0] + d * nx, b[1] + d * ny))


# ---------------------------------------------------------------------------
# Closed 2-manifold mesh builder & validator
# ---------------------------------------------------------------------------

class MeshBuilder:
    def __init__(self) -> None:
        self.verts: List[Point3D] = []
        self._vmap: Dict[Tuple[float, float, float], int] = {}
        self.tris: List[Tri] = []

    def v(self, x: float, y: float, z: float) -> int:
        key = (round(x, 6) + 0.0, round(y, 6) + 0.0, round(z, 6) + 0.0)
        idx = self._vmap.get(key)
        if idx is None:
            idx = len(self.verts)
            self.verts.append(key)
            self._vmap[key] = idx
        return idx

    def tri(self, a: int, b: int, c: int) -> None:
        if a == b or b == c or c == a:
            raise ValueError(f"Degenerate vertex indices in tri: {(a, b, c)}")
        pa, pb, pc = self.verts[a], self.verts[b], self.verts[c]
        ux, uy, uz = pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]
        vx, vy, vz = pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2]
        cx = uy * vz - uz * vy
        cy = uz * vx - ux * vz
        cz = ux * vy - uy * vx
        if cx * cx + cy * cy + cz * cz < 1e-18:
            raise ValueError(f"Zero-area triangle: {pa}, {pb}, {pc}")
        self.tris.append((a, b, c))

    def quad(self, a: int, b: int, c: int, d: int) -> None:
        self.tri(a, b, c)
        self.tri(a, c, d)

    def wall_strip(self, loop_bot: Sequence[Point2D], z_bot: float, loop_top: Sequence[Point2D], z_top: float) -> None:
        """Connect two equal-length XY loops (bot -> top) with outward normals for CCW outer / CW hole."""
        assert len(loop_bot) == len(loop_top)
        n = len(loop_bot)
        for i in range(n):
            j = (i + 1) % n
            a0 = self.v(loop_bot[i][0], loop_bot[i][1], z_bot)
            b0 = self.v(loop_bot[j][0], loop_bot[j][1], z_bot)
            b1 = self.v(loop_top[j][0], loop_top[j][1], z_top)
            a1 = self.v(loop_top[i][0], loop_top[i][1], z_top)
            if a0 == b0 and a1 == b1:
                continue
            if a0 == a1 and b0 == b1:
                continue
            if a0 == a1:
                self.tri(a0, b0, b1)
            elif b0 == b1:
                self.tri(a0, b0, a1)
            else:
                self.quad(a0, b0, b1, a1)

    def cap_z_with_holes(
        self, outer_ccw: Sequence[Point2D], holes_cw: Sequence[Sequence[Point2D]], z: float, normal_up: bool
    ) -> None:
        pts2d, local_tris = triangulate_polygon_with_holes(outer_ccw, holes_cw)
        vids = [self.v(x, y, z) for x, y in pts2d]
        for i1, i2, i3 in local_tris:
            v1, v2, v3 = vids[i1], vids[i2], vids[i3]
            if v1 == v2 or v2 == v3 or v3 == v1:
                continue
            if normal_up:
                self.tri(v1, v2, v3)
            else:
                self.tri(v1, v3, v2)

    def cap_z_simple(self, poly_ccw: Sequence[Point2D], z: float, normal_up: bool) -> None:
        self.cap_z_with_holes(poly_ccw, [], z, normal_up)

    def mirrored_x(self) -> "MeshBuilder":
        m = MeshBuilder()
        m.verts = [(-x + 0.0, y, z) for x, y, z in self.verts]
        m._vmap = {pt: i for i, pt in enumerate(m.verts)}
        m.tris = [(v1, v3, v2) for v1, v2, v3 in self.tris]
        return m

    def rotated_x_180(self) -> "MeshBuilder":
        """Rotate 180 degrees around the X axis (det=+1, preserves outward winding)."""
        m = MeshBuilder()
        m.verts = [(x, -y + 0.0, -z + 0.0) for x, y, z in self.verts]
        m._vmap = {pt: i for i, pt in enumerate(m.verts)}
        m.tris = list(self.tris)
        return m

    def validate(self, label: str) -> dict:
        edge_counts: Dict[Tuple[int, int], int] = defaultdict(int)
        tri_set = set()
        for v1, v2, v3 in self.tris:
            key = tuple(sorted((v1, v2, v3)))
            if key in tri_set:
                raise AssertionError(f"{label}: duplicate triangle {key}")
            tri_set.add(key)
            for a, b in ((v1, v2), (v2, v3), (v3, v1)):
                edge_counts[(a, b)] += 1

        bad_directed = [e for e, c in edge_counts.items() if c != 1]
        missing_rev = [(a, b) for (a, b) in edge_counts if edge_counts.get((b, a), 0) != 1]
        if bad_directed or missing_rev:
            raise AssertionError(
                f"{label}: non-manifold/open mesh (bad_directed={len(bad_directed)}, missing_rev={len(missing_rev)})"
            )

        vol6 = 0.0
        for v1, v2, v3 in self.tris:
            ax, ay, az = self.verts[v1]
            bx, by, bz = self.verts[v2]
            cx, cy, cz = self.verts[v3]
            vol6 += ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx)
        vol = vol6 / 6.0
        if vol <= 0:
            raise AssertionError(f"{label}: inverted normals / non-positive volume={vol:.3f}")

        xs = [p[0] for p in self.verts]
        ys = [p[1] for p in self.verts]
        zs = [p[2] for p in self.verts]
        return {
            "verts": len(self.verts),
            "tris": len(self.tris),
            "volume_cm3": vol / 1000.0,
            "bbox": ((min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))),
        }


# ---------------------------------------------------------------------------
# Bambu Studio .3mf & binary .stl exporters
# ---------------------------------------------------------------------------

@dataclass
class ObjectSpec:
    name: str
    mesh: MeshBuilder
    meta: Dict[str, str]
    placements: List[Tuple[float, float, float]]


def build_a1_petg_project_settings() -> dict:
    """Load the bundled Bambu Lab A1 0.4 + Generic PETG (GFG99) project settings."""
    with open(DEFAULT_PETG_CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    cfg = copy.deepcopy(cfg)
    cfg["filament_ids"] = ["GFG99"]
    cfg["filament_colour"] = ["#000000"]
    cfg["filament_settings_id"] = ["Generic PETG @BBL A1"]
    cfg["printer_model"] = "Bambu Lab A1"
    cfg["printer_settings_id"] = "Bambu Lab A1 0.4 nozzle"
    cfg["curr_bed_type"] = "Textured PEI Plate"
    return cfg


def peg_meta() -> Dict[str, str]:
    return {
        "extruder": "1",
        "wall_loops": "6",
        "sparse_infill_density": "40%",
        "sparse_infill_pattern": "gyroid",
        "top_shell_layers": "5",
        "bottom_shell_layers": "5",
        "top_shell_thickness": "1.0",
        "bottom_shell_thickness": "1.0",
        "wall_generator": "arachne",
        "infill_wall_overlap": "25%",
        "seam_position": "aligned",
        "enable_support": "0",
    }


def pin_meta() -> Dict[str, str]:
    return {
        "extruder": "1",
        "wall_loops": "4",
        "sparse_infill_density": "100%",
        "sparse_infill_pattern": "alignedrectilinear",
        "top_shell_layers": "4",
        "bottom_shell_layers": "4",
        "top_shell_thickness": "0.8",
        "bottom_shell_thickness": "0.8",
        "wall_generator": "arachne",
        "infill_wall_overlap": "25%",
        "seam_position": "aligned",
        "enable_support": "0",
    }


def format_object_model(obj_id: int, uuid_seed: str, mesh: MeshBuilder) -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">',
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>',
        ' <resources>',
        f'  <object id="{obj_id}" p:UUID="{det_uuid(uuid_seed)}" type="model">',
        '   <mesh>',
        '    <vertices>',
    ]
    for x, y, z in mesh.verts:
        lines.append(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>')
    lines.append('    </vertices>')
    lines.append('    <triangles>')
    for v1, v2, v3 in mesh.tris:
        lines.append(f'     <triangle v1="{v1}" v2="{v2}" v3="{v3}"/>')
    lines.extend([
        '    </triangles>',
        '   </mesh>',
        '  </object>',
        ' </resources>',
        ' <build/>',
        '</model>',
        '',
    ])
    return "\n".join(lines)


def xml_attr(val: str) -> str:
    return xml_escape(val, {'"': "&quot;"})


def write_3mf(
    out_path: str,
    title: str,
    objects: Sequence[ObjectSpec],
    proj_template: dict,
    default_meta: Dict[str, str],
) -> None:
    """Write a complete Bambu Studio .3mf project archive."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    rel_name = os.path.basename(out_path)
    title_text = xml_escape(title)
    title_attr = xml_attr(title)

    flat_items: List[Tuple[int, int, str, MeshBuilder, Dict[str, str], Tuple[float, float, float]]] = []
    next_id = 1
    for spec in objects:
        count = len(spec.placements)
        for idx, pos in enumerate(spec.placements):
            inst_name = spec.name if count == 1 else f"{spec.name}_{idx + 1}"
            mesh_obj_id = next_id
            comp_obj_id = next_id + 1
            next_id += 2
            flat_items.append((mesh_obj_id, comp_obj_id, inst_name, spec.mesh, spec.meta, pos))

    rels_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for idx in range(len(flat_items)):
        rels_lines.append(
            f' <Relationship Target="/3D/Objects/object_{idx + 1}.model" Id="rel-{idx + 1}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        )
    rels_lines.append('</Relationships>\n')

    model_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">',
        ' <metadata name="Application">BambuStudio-02.00.00.00</metadata>',
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>',
        f' <metadata name="Title">{title_text}</metadata>',
        ' <metadata name="Description">OmniSlot v2 - Modular Slot-Only OmniWall Home Gym System (PETG, zero pins, zero hardware)</metadata>',
        ' <resources>',
    ]
    for idx, (mesh_id, comp_id, inst_name, _, _, _) in enumerate(flat_items):
        obj_path = f"/3D/Objects/object_{idx + 1}.model"
        model_lines.extend([
            f'  <object id="{comp_id}" p:UUID="{det_uuid(f"{rel_name}:{inst_name}:comp")}" type="model">',
            '   <components>',
            f'    <component p:path="{obj_path}" objectid="{mesh_id}" p:UUID="{det_uuid(f"{rel_name}:{inst_name}:cref")}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>',
            '   </components>',
            '  </object>',
        ])
    model_lines.extend([
        ' </resources>',
        f' <build p:UUID="{det_uuid(f"{rel_name}:build")}">',
    ])
    for _, comp_id, inst_name, _, _, (px, py, pz) in flat_items:
        model_lines.append(
            f'  <item objectid="{comp_id}" p:UUID="{det_uuid(f"{rel_name}:{inst_name}:item")}" transform="1 0 0 0 1 0 0 0 1 {px:.6f} {py:.6f} {pz:.6f}" printable="1"/>'
        )
    model_lines.extend([
        ' </build>',
        '</model>\n',
    ])

    ms_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<config>']
    for mesh_id, comp_id, inst_name, mesh, meta, _ in flat_items:
        tri_n = len(mesh.tris)
        ms_lines.append(f'  <object id="{comp_id}">')
        ms_lines.append(f'    <metadata key="name" value="{inst_name}"/>')
        for k, v in meta.items():
            ms_lines.append(f'    <metadata key="{k}" value="{v}"/>')
        ms_lines.extend([
            f'    <metadata face_count="{tri_n}"/>',
            f'    <part id="{mesh_id}" subtype="normal_part">',
            f'      <metadata key="name" value="{inst_name}"/>',
            '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>',
            f'      <metadata key="source_file" value="{inst_name}.stl"/>',
            '      <metadata key="source_object_id" value="0"/>',
            '      <metadata key="source_volume_id" value="0"/>',
            f'      <mesh_stat face_count="{tri_n}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>',
            '    </part>',
            '  </object>',
        ])
    ms_lines.extend([
        '  <plate>',
        '    <metadata key="plater_id" value="1"/>',
        f'    <metadata key="plater_name" value="{title_attr}"/>',
        '    <metadata key="locked" value="false"/>',
    ])
    for idx, (_, comp_id, _, _, _, _) in enumerate(flat_items):
        ms_lines.extend([
            '    <model_instance>',
            f'      <metadata key="object_id" value="{comp_id}"/>',
            '      <metadata key="instance_id" value="0"/>',
            f'      <metadata key="identify_id" value="{(idx + 1) * 100}"/>',
            '    </model_instance>',
        ])
    ms_lines.extend([
        '  </plate>',
        '  <assemble>',
    ])
    for _, comp_id, _, _, _, (px, py, pz) in flat_items:
        ms_lines.append(
            f'    <assemble_item object_id="{comp_id}" instance_id="0" transform="1 0 0 0 1 0 0 0 1 {px:.6f} {py:.6f} {pz:.6f}" offset="0 0 0"/>'
        )
    ms_lines.extend(['  </assemble>', '</config>\n'])

    proj = dict(proj_template)
    for k, v in default_meta.items():
        if k != "extruder":
            proj[k] = v

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
        z.writestr("_rels/.rels", ROOT_RELS_XML)
        z.writestr("3D/_rels/3dmodel.model.rels", "\n".join(rels_lines))
        z.writestr("3D/3dmodel.model", "\n".join(model_lines))
        for idx, (mesh_id, _, inst_name, mesh, _, _) in enumerate(flat_items):
            z.writestr(
                f"3D/Objects/object_{idx + 1}.model",
                format_object_model(mesh_id, f"{rel_name}:{inst_name}:mesh", mesh),
            )
        z.writestr("Metadata/model_settings.config", "\n".join(ms_lines))
        z.writestr("Metadata/project_settings.config", json.dumps(proj, indent=4) + "\n")


def write_binary_stl(
    out_path: str | Path,
    mesh: MeshBuilder,
    label: str,
    z_shift: Optional[float] = None,
) -> None:
    """Validate a closed 2-manifold mesh and write a flat-on-bed (Z_min=0) binary STL."""
    mesh.validate(label)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if z_shift is None:
        z_shift = -min(v[2] for v in mesh.verts)
    shifted = [(v[0], v[1], v[2] + z_shift) for v in mesh.verts]
    header = f"OmniSlot v2 - {label}".encode("ascii", errors="replace")[:80].ljust(80, b" ")
    with out.open("wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(mesh.tris)))
        for a, b, c in mesh.tris:
            pa, pb, pc = shifted[a], shifted[b], shifted[c]
            ux, uy, uz = pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]
            vx, vy, vz = pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2]
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            length = math.sqrt(nx * nx + ny * ny + nz * nz)
            if length <= 1e-12:
                raise ValueError(f"{label}: degenerate triangle encountered during STL export")
            f.write(struct.pack(
                "<12fH",
                nx / length, ny / length, nz / length,
                pa[0], pa[1], pa[2],
                pb[0], pb[1], pb[2],
                pc[0], pc[1], pc[2],
                0,
            ))
