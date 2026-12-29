"""plan_draw.py OUT.png: the street from above, drawn from what check_plan.py measured on the finished set: every house with its garage, drive, door, walk, roof and car"""
import json,sys,numpy as np,build as B,plan as PL
from PIL import Image,ImageDraw,ImageFont
M=json.load(open('plan_measured.json')); S=30.; X0,X1,Z0,Z1=-121.,78.,-27.5,27.5; HALF=2; SS=1
import glob; fp=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSans.ttf' in f or 'LiberationSans-Regular' in f][:1]; font=lambda s: ImageFont.truetype(fp[0],s) if fp else ImageFont.load_default(s)
cut=[(-121.,-47.),(-47.,25.),(5.,78.)]; W=int(74*S); H=int((Z1-Z0)*S); GAP=90; TOP=190; im=Image.new('RGB',(W+80,TOP+len(cut)*(H+GAP)),(250,249,246)); d=ImageDraw.Draw(im)
col=dict(bed=(150,112,84),plant=(74,128,66),thing=(214,110,30),road=(196,196,200),walk=(226,222,214),lawn=(217,229,203),house=(205,178,158),drive=(170,170,176),front=(240,214,150),roof=(70,92,120),door=(200,40,40),garage=(35,95,190),car=(120,125,132),box=(120,60,140),lamp=(235,150,20),head=(20,140,150))
bn=B.nm; up=B.keepT&(B.nrm[:,1]>.3)
def tri(names,c,off,x0): 
    for t in B.T[up&np.isin(bn,names)]:
        if t[:,0].max()<x0 or t[:,0].min()>x0+74: continue
        d.polygon([((x-x0)*S+40,(z-Z0)*S+off) for x,_,z in t],fill=c)
def spot(names,r,c,off,x0,shape='o'):
    for n in names:
        q=B.T[(bn==n)&B.keepT|(bn==n)&np.isin(bn,B.FINE)].reshape(-1,3)
        if not len(q): continue
        x,z=(q[:,0].min()+q[:,0].max())/2,(q[:,2].min()+q[:,2].max())/2
        if not x0<x<x0+74: continue
        a,b=(x-x0)*S+40,(z-Z0)*S+off; (d.ellipse if shape=='o' else d.rectangle)((a-r,b-r,a+r,b+r),fill=c)
d.text((40,22),'Meadowlark Circle from above: one house plan, some houses turned over',fill=(30,30,30),font=font(44)); d.text((40,84),'Measured on the finished 3D set, not drawn from the plan. Seen from west (top strip) to the far end (bottom strip); north is up.',fill=(80,80,80),font=font(26))
x=40
for k,t in (('garage','garage door'),('drive','its driveway'),('door','front door'),('front','front walk'),('roof','entry roof'),('car','car'),('box','mailbox'),('lamp','street or yard lamp'),('head','sprinkler'),('bed','bed'),('plant','plants'),('thing','yard things')): d.rectangle((x,136,x+30,166),fill=col[k] if k!='roof' else None,outline=col[k],width=5); d.text((x+40,136),t,fill=(40,40,40),font=font(26)); x+=60+int(d.textlength(t,font=font(26)))+22
for s_,(x0,x1) in enumerate(cut):
    off=TOP+s_*(H+GAP); d.rectangle((40,off,40+W,off+H),fill=col['lawn']); tri(['Meadowlark_Asphalt','Meadowlark_Bulb','Meadowlark_Gutter'],col['road'],off,x0); tri(['Meadowlark_Walk','Meadowlark_Curb'],col['walk'],off,x0)
    P=lambda n,e,f: [tuple(((q[0]-x0)*S+40,(q[2]-Z0)*S+off)) for q in PL.out(n,np.array([(e[0],0,f[0]),(e[1],0,f[0]),(e[1],0,f[1]),(e[0],0,f[1])],float))]
    tri(['Front_Drive_'+n for n in M],col['drive'],off,x0); tri(['Front_Walk_'+n for n in M]+['Front_Pour_'+n for n in M],col['front'],off,x0)
    tri([n+'_Yard' for n in M],col['bed'],off,x0)
    for n,m in M.items():
        c=PL.out(n,np.array([[0,0,-4.]]))[0]; w=PL.HOMES[n]['W']
        if not x0-9<c[0]<x0+83: continue
        d.polygon(P(n,(-w,w),(-8,0)),fill=col['house'],outline=(120,100,88)); d.polygon(P(n,m['slab'],(0,1.5)),fill=(214,210,202))
        for cn,a,b,f0,f1 in m['cars']: d.polygon(P(n,(a,b),(f0,f1)),fill=col['car'],outline=(70,70,75))
        d.polygon(P(n,m['roof'],(0,m['roof_f'])),outline=col['roof'],width=4)
        if 'garage' in m: d.polygon(P(n,m['garage'],(-.38,.05)),fill=col['garage']); q=P(n,(sum(m['garage'])/2,)*2,(0,11.6)); d.line((q[0],q[2]),fill=(255,255,255),width=2)
        d.polygon(P(n,m['door'],(-.38,.05)),fill=col['door']); name=dict(Geller='Geller, the end house').get(n,n.replace('Lot','').replace('Block_','Block ').replace('_',' ')); q=((c[0]-x0)*S+40,(c[2]-Z0)*S+off); t=name+('' if m['faults'] else '\nin line'+(', turned over' if PL.HOMES[n]['m']<0 else '')); d.multiline_text(q,t,fill=(50,35,28),font=font(28),anchor='mm',align='center')
    spot([n for n in B.N if n.endswith('_Mailbox')],7,col['box'],off,x0,'r'); spot([n for n in B.N if n.startswith('Sprinkler_Head') or n=='Miller_Cracked_Head'],6,col['head'],off,x0); spot([n for n in B.N if n.startswith(('Streetlamp','Henderson_Light_Post_H'))],9,col['lamp'],off,x0)
    for n,Y in B.YD.YARDS.items():
        for k,e,f,o in Y['plants']:
            if o.get('at') and not (e or f): continue
            q=B.YD.place(n,e,f); r=(.5 if k=='crepe' else o.get('r',.36)); a_,b_=(q[0]-x0)*S+40,(q[2]-Z0)*S+off
            if not x0<q[0]<x0+74: continue
            r2=o.get('r',1.15) if k=='crepe' else r; c_=tuple(int(255*min(1,v**(1/2.2)*1.15)) for v in (B.YD.F[o['flower']] if isinstance(o.get('flower'),str) else B.YD.F['orange'])) if o.get('flower') else col['plant']; d.ellipse((a_-r2*S,b_-r2*S,a_+r2*S,b_+r2*S),fill=col['plant'],outline=(50,90,45)); d.ellipse((a_-r2*S*.45,b_-r2*S*.45,a_+r2*S*.45,b_+r2*S*.45),fill=c_)
        for p in Y['props']:
            q=B.YD.place(n,p[1],p[2]); a_,b_=(q[0]-x0)*S+40,(q[2]-Z0)*S+off
            if x0<q[0]<x0+74: d.rectangle((a_-9,b_-9,a_+9,b_+9),fill=col['thing'],outline=(90,45,10))
    for n,i in B.post.items():                          # a mailbox that came with its house
        q=B.T[np.concatenate(i)].reshape(-1,3); x,z=(q[:,0].min()+q[:,0].max())/2,(q[:,2].min()+q[:,2].max())/2
        if x0<x<x0+74: a,b=(x-x0)*S+40,(z-Z0)*S+off; d.rectangle((a-7,b-7,a+7,b+7),fill=col['box'])
    d.rectangle((0,off-GAP+0 if s_ else off-14,39,off+H),fill=(250,249,246)); d.rectangle((41+W,off-14,W+80,off+H),fill=(250,249,246)); d.rectangle((0,off+H+1,W+80,off+H+GAP),fill=(250,249,246)); d.rectangle((40,off,40+W,off+H),outline=(150,150,150),width=2)
im.save(sys.argv[1]); print(im.size)
