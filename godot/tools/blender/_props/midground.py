"""THE NEXT STREETS (pack props draft 2, 2026-12-20).

make_far_bands() closes a set's horizon with flat silhouettes; between the set
and that band the eye meets nothing. make_midground() fills that gap with a row
of POLY pack houses and yard trees (kind "suburb") or pack trees alone ("forest"),
standing on a line, backs or fronts to the set, toned to the block.

It is a no-op unless the packs are on disk (_props/pack_props.PACK_ROOT), so a
build without them exports exactly what it did before.

Costs: a ranch house is 700 to 2,300 triangles and one mesh; a yard tree 310.
SM_house_40 (11k triangles, two-storey brick) is left out on purpose: it reads
as town, not suburb, and costs as much as six ranch houses.
"""
import math
import os

from . import pack_props as PK

RANCH = ("36", "37", "38", "39")
FOREST = ("03", "04")          # ForestVillage's light cone conifers (188 / 300 triangles)


def _lin(c):
    return (c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def make_midground(prefix, start, end, *, face, kind="suburb", step=16.0, seed=0, z=0.0,
                   house_h=(5.6, 6.8), tree_h=(7.0, 10.0), trees_per=2, depth=9.0,
                   green=(0.24, 0.36, 0.20), house_tint=(1.18, 1.10, 0.98)):
    """Place a row from `start` to `end` (x, y), every `step` metres.

    face   the yaw (degrees, pack convention: 0 = front toward -Y) every house is
           turned to; a row behind a street's back fences shows its backs.
    kind   "suburb": a ranch house per slot with `trees_per` yard trees set
           `depth` metres behind it; "yards": the yard trees alone (crowns over the
           roofs a set already has, 310 triangles each); "forest": pack conifers,
           two per slot.
    green  the set's foliage colour (display values); the trees are toned to it.
    Returns the names placed (empty without the packs)."""
    need = "ForestVillage" if kind == "forest" else "Houses"
    if not os.path.isdir(os.path.join(PK.PACK_ROOT, need)):
        return []
    sx, sy = start
    ex, ey = end
    L = math.hypot(ex - sx, ey - sy)
    if L < 1e-3:
        return []
    ux, uy = (ex - sx) / L, (ey - sy) / L
    # "behind" a house is away from where its front looks
    fx, fy = math.sin(math.radians(face)), -math.cos(math.radians(face))
    g = [_lin(c) for c in green]
    placed = []
    n = int(L // step) + 1
    for i in range(n):
        k = i * 7 + seed
        jit = ((k * 37) % 7 - 3) * 0.35
        px, py = sx + ux * (i * step + jit), sy + uy * (i * step + jit)
        if kind in ("suburb", "yards"):
            h = house_h[0] + (k % 3) / 2.0 * (house_h[1] - house_h[0])
            nm = f"{prefix}_House_{i}"
            if kind == "suburb" and PK.pack_prop(nm, f"Houses/Models/Houses/SM_house_{RANCH[k % 4]}.gltf", at=(px, py, z),
                            height=h, yaw=face, desat=0.65, tint=house_tint) is not None:
                placed.append(nm)
            for t in range(trees_per):
                off = (t - (trees_per - 1) / 2.0) * 5.0 + 2.0
                tx = px - fx * depth + ux * off
                ty = py - fy * depth + uy * off
                th = tree_h[0] + ((k + t * 3) % 5) / 4.0 * (tree_h[1] - tree_h[0])
                nm = f"{prefix}_Tree_{i}_{t}"
                if PK.pack_prop(nm, f"Houses/Models/Street/SM_Tree_01_{'ABCD'[(k + t) % 4]}.gltf",
                                at=(tx, ty, z), height=th, yaw=(k * 61 + t * 97) % 360, desat=1.0,
                                target_col=[v * 0.9 for v in g]) is not None:
                    placed.append(nm)
        else:
            for t in range(2):
                off = t * step * 0.5
                th = tree_h[0] + ((k + t * 3) % 5) / 4.0 * (tree_h[1] - tree_h[0])
                m = FOREST[(k + t) % 2]
                nm = f"{prefix}_Tree_{i}_{t}"
                if PK.pack_prop(nm, f"ForestVillage/Models/SM_Tree_{m}.gltf",
                                at=(px + ux * off - fx * t * 3.0, py + uy * off - fy * t * 3.0, z),
                                height=th, yaw=(k * 53 + t * 41) % 360, desat=1.0,
                                target_col=[v * 0.9 for v in g]) is not None:
                    placed.append(nm)
    return placed
