"""where things lie. What is too big for git (the hand's shape and paint, MakeHuman's own files, the figures) is on the Drive
under ModernMythology/figure-workshop/hands/; put it in a folder and name that in HANDS_WORK (or leave it in ./work)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.abspath(HERE + '/../../..'); WORK = os.environ.get('HANDS_WORK', HERE + '/work')
sys.path[:0] = [HERE, HERE + '/..']
