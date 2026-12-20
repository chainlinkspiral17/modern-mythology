#!/usr/bin/env python3
"""surface_coverage_sheet.py — contact sheet of SurfaceKit's COVERAGE VIEW (pass 789).

Render lines with the class colours, then sheet them with the legend:

    MM_SURFACE_DEBUG=1 MM_NO_POST=1 <godot> --path godot res://tools/VnLineShot.tscn \
        -- --shots vol6_ch2_dumpster:9,... --out OUT
    python3 godot/tools/surface_coverage_sheet.py OUT sheet.jpg

The legend is read from SurfaceKit.gd's CLASS_COLORS. Each frame's largest
bare parts are in the render's log ("COVERAGE VIEW <room> bare").
"""
import sys,os,re
from PIL import Image, ImageDraw, ImageFont
src=sys.argv[1]; out=sys.argv[2]
gd=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','scripts','vn','SurfaceKit.gd')).read()
cols=re.findall(r'"(\w+)": Color\(([\d.]+), ([\d.]+), ([\d.]+)\)',gd)
legend=[(n,tuple(int(float(x)*255) for x in c)) for n,*c in cols]+[('bare',(115,115,115)),('skipped',(20,20,20))]
files=sorted(f for f in os.listdir(src) if f.endswith('.png'))
W,H=640,360; cols_n=3; rows=(len(files)+cols_n-1)//cols_n
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
except: font=ImageFont.load_default()
sheet=Image.new('RGB',(W*cols_n, H*rows+70),(30,30,30)); d=ImageDraw.Draw(sheet)
for i,f in enumerate(files):
    im=Image.open(os.path.join(src,f)).convert('RGB').resize((W,H))
    x,y=(i%cols_n)*W,(i//cols_n)*H; sheet.paste(im,(x,y))
    d.rectangle([x,y,x+len(f)*9,y+20],fill=(0,0,0)); d.text((x+3,y+2),f[:-4],fill=(255,255,255),font=font)
x=6; y=H*rows+8
for n,c in legend:
    w=d.textlength(n,font=font)+30
    if x+w>W*cols_n: x=6; y+=28
    d.rectangle([x,y,x+20,y+20],fill=c,outline=(200,200,200)); d.text((x+24,y+1),n,fill=(230,230,230),font=font); x+=w+12
sheet.save(out,quality=88)
