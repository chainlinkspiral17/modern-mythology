"""where.py: the folders the two rooms of chapter 2 are built in. Their pictures and what comes out lie outside git:
SET_WORK/bung (tex, out) and SET_WORK/din (in_*.png, out), SET_WORK/off (in/*.png: Dante's office, chapters 3 and 4), the bungalow's paintings in SET_WORK/ch2/in/back (ask/v###.back.png of the Drive)"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); G=(os.environ.get('GODOT_DIR') or os.path.abspath(HERE+'/../../..'))+'/'; WORK=os.environ.get('SET_WORK',os.path.expanduser('~/set_work'))
BUNG=WORK+'/bung'; DIN=WORK+'/din'; CH2=WORK+'/ch2'; OFF=WORK+'/off'
sys.path[:0]=[HERE,G+'tools/splat']
for d in (BUNG+'/tex',BUNG+'/out',DIN+'/out',OFF+'/out',OFF+'/tex'): os.makedirs(d,exist_ok=True)
