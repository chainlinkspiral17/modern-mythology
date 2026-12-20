"""The Miller kitchen — vol 6 (ch 0, 11 and on): Mike's 6:24 coffee, Eileen's mornings.

DRAFT 9 (2026-10-07, BUILD BIG): this locale and `bianca_kitchen_morning` were template
builds of ONE room — the Miller kitchen on Meadowlark Circle. Both now build
the room from `_props/miller_kitchen.py` (its docstring carries the prose
anchors and the plan: a 9 x 7 m open kitchen on `_props/kitchen_kit`, the
family room through a wide opening, the front hall and its stair) and differ
only in the DRESSING:
Mike's coffee and phone at the counter, the French toast on the range, the
cinnamon roll, the kolaches and the jar on the table, the Sentinel at Mike's
end, the photographs on the island, the white sedan at the curb; 6:24.
The story props of the earlier Miller passes (the landline and its worn
patch, the French toast, the hands' worn places, the kolaches, the jar, the
photographs, the chair wear including Mike's two ages, the sedan, the lit
garage window) are carried in the module at their new places.
"""
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path:
    sys.path.insert(0, _BT)
from _props.geometry import clear_scene, export_glb
from _props.miller_kitchen import build_kitchen


def main():
    clear_scene()
    build_kitchen("family")
    # (2026-12-20) the POLY pack props (_props/pack_props.py), one mesh each, palette baked into Col;
    # the fridge and the range are swapped in _props/kitchen_kit
    from _props.pack_props import pack_prop, PACK_ROOT
    if os.path.isdir(os.path.join(PACK_ROOT, "HouseAppliances")):
        pack_prop("Range_Hood", "HouseAppliances/Prefabs/kitchen_hood_01_B.tscn", replace=["Range_Hood"], fit="width", align="back", desat=1.0, tint=(1.7, 1.72, 1.76))
        pack_prop("Microwave", "HouseAppliances/Prefabs/microwave_01_E.tscn", replace=["Microwave"], fit="width", align="back")
        pack_prop("Nook_Toaster", "HouseAppliances/Prefabs/toasteroawl_01_B.tscn", replace=["Nook_Toaster"], fit="width", desat=1.0, tint=(1.5, 1.5, 1.52))
        for k, hs in enumerate(("36", "37", "38")):   # the houses across the cul-de-sac, through the sink window
            pack_prop(f"Thru_N_House_{k}", f"Houses/Models/Houses/SM_house_{hs}.gltf", replace=[f"Thru_N_House_{k}"], fit="box", align="front", desat=0.75, tint=(1.25, 1.15, 1.0))
        for k, (t, x, y, h) in enumerate((("A", -4.5, 12.5, 5.5), ("C", 4.8, 13.0, 4.8), ("B", -5.5, 26.5, 6.0), ("D", 6.5, 27.0, 5.0))):
            pack_prop(f"Thru_N_Tree_{k}", f"Houses/Models/Street/SM_Tree_01_{t}.gltf", at=(x, y, 0.0), height=h, desat=0.7, tint=(0.62, 1.05, 0.5))
        pack_prop("Thru_N_Street_Light", "Houses/Models/Street/SM_street_light.gltf", at=(-6.0, 15.75, 0.0), height=4.2)
        pack_prop("Thru_N_Flower_Bed", "Houses/Models/Street/SM_flower_bed.gltf", at=(2.75, 29.0, 0.0), height=0.45)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/miller_kitchen.glb"))
    print(f"\n[build_miller_kitchen] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
