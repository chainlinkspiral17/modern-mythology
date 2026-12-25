"""The highway deck at the broken end of La Costilla — vol 9, draft 1 (2026-12-24).

The same set as build_la_costilla.py, after the tree has come down. Built from
  vol9_ch40_high_place 73–85 "he came out of the leaves of the crown onto the deck. It was
     enormous up there … the whole of Por Puesto lay below him in its bowl … The old deck
     ran away from him behind, cracked and weedy, back toward the city. And in front of
     him, where the old road stopped, the new road began. It was not joined yet. There was
     a gap between them, two meters perhaps, a slot of empty air with the avenue far below …
     the new section went on, pale and grey and new, and smooth … on its tall grey legs,
     curving gently, rising, toward the mountain"
  ch47 12, 35 the guardrail; "the trunk of the fallen tree, which leans against the deck
     like a ladder somebody gave up on"; ch55 10–11 "the rebar at the broken edge … the only
     shade was under the crown of the fallen tree, where its leaves had gone brown"
  ch39 20–24 "its great crown lay across the broken end of the highway"; everything under
     it swept, "a new fence ran the length of it, chain-link"
Left out on purpose, because they come and go between scenes: the school chair on the
far side (ch47c on), the children, the bird, the bread bag.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_la_costilla as c

if __name__ == "__main__": c.main(day=8, name="costilla_deck_edge")
