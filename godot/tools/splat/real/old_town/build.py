"""build.py (old town): two places of Graustark that stand outdoors, for Major Arcana 5: LOT=st_jude|armory_park. Each is its own set (assets/3d/locales, built by tools/blender/locales), every piece
told what it is made of; crowns, moss, hedges, flowers and weeds become splats (grow.py). The set is moved so that the place where the scene plays lies round 0 (SHIFT). Kind 22 is the town's own
stone, cut from Andy's painting of the church (stone.py), one layer more than the shared surfaces have. Run in its own folder with PLACE_DIR set to it (run.sh). Out: solid.npz"""
import sys,os,re,numpy as np,math
H_=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(os.path.join(H_,'..','..','..','..'))+'/'; sys.path.insert(0,G+'tools/splat'); import set_mesh as S
from common import *
import plan as PL,yards as YD
LOT=os.environ['LOT']; HOME=LOT=='roberts_street'; MAR=LOT=='marigny'; JUDE=LOT=='st_jude' or HOME      # (HOME: the Roberts' street, one clear morning; what St. Jude's has of greens and roads is right there too. marigny: the New Orleans street Antonio's office looks out on (../../antonio_office), in the room's own measures)
L_=dict(st_jude=dict(glb='st_jude_sunday',shift=(200.,-.02,176.),drop='Long_Black_Car|Dark_Car_Corner|Street_Car_0_',way=[.62,.40,.68],light=[1.,.78,.50],strength=3.5,
  path=[[-16,3],[-11,1],[-6,-2],[-6,-6],[-2,-3],[0,-8],[3,-3],[9,-3],[12,2],[8,7],[0,7],[-8,7],[-16,3]],air=dict(haze=[.86,.60,.36,.0016],wet=.42,along_z=False,bright=[.45,.55,.40],calmer=.10,dawn=1.15,lamps=.9,exposure=.80)),
 marigny=dict(glb='new_orleans_office',shift=(0.,0.,0.),drop='(?!Nothing)',way=[-.80,.46,-.40],light=[1.,.76,.48],strength=4.6,
  path=[[-9,1.5],[-4,2.5],[4,2.5],[9,1.5]],air=dict(haze=[.90,.72,.50,.0018],wet=0.,along_z=False,bright=[.45,.55,-.40],calmer=.08,dawn=1.75,lamps=.5,exposure=1.35)),
 armory_park=dict(glb='armory_park',shift=(-230.,-2.92,-336.),drop='Street_Car_0_|Park_Leaves',way=[.74,.36,.58],light=[1.,.60,.28],strength=4.2,
  path=[[-5,14],[-1,10],[2,6],[4,0],[2,-4],[3,-9],[8,-9.5],[13,-9],[12,-15],[5,-17],[-4,-13],[-8,-2],[-6,6],[-5,14]],air=dict(haze=[.90,.54,.28,.0016],wet=0.,along_z=False,bright=[.5,.50,.40],calmer=.08,dawn=1.5,lamps=1.3,exposure=1.05)),
 roberts_street=dict(glb='roberts_kitchen',shift=(0.,0.,0.),drop=r'(?!Out_|Garden_|Porch|Gravel|Mailbox|Philips|Clothes|Cedar|Back_Step)|Garden_Boots|Garden_Gloves|Porch_Chair|Out_Car_0',way=[.66,.46,.60],light=[1.,.84,.60],strength=3.9,
  path=[[46,13],[20,12],[12,12],[6,8],[3,5],[1,2],[-1,2],[-2,6],[-4,12],[-10,12],[-9,4],[-7.5,-4],[-5,-9],[0,-10],[3,-9.5]],air=dict(haze=[.95,.84,.62,.0012],wet=0.,along_z=False,bright=[.45,.50,.45],calmer=.06,dawn=1.75,lamps=.0,exposure=1.28,old_paint=1.)))[LOT]
T,C,W,N=S.glb(os.environ.get('LOCALES',G+'assets/3d/locales/')+'%s.glb'%L_['glb']); C=C[:,:3].copy(); T=T.astype(float)+np.array(L_['shift']); N=['Nothing' if MAR and (not n.startswith(('Out_','Yard_')) or n.startswith(('Out_Facade','Out_Roof','Out_Side_W','Out_Charcoal','Yard_Things','Out_Car_','Out_Sedan')) or n=='Out_Back') else n[4:] if MAR and n.startswith('Out_') else n for n in N]; FINE=(); UNDER=('Town_Asphalt','Park_Leaves','Out_Town_Asphalt')      # (the asphalt runs on under the lawns)
SUN=dict(way=L_['way'],light=L_['light'],strength=L_['strength']); AIR=L_['air']; TOWER=[0.,0.,0.,0.]; DRY=not JUDE
P0=np.array(N,object); mid=T.mean(1); far=np.abs(mid[:,[0,2]]).max(1)
# what lies beyond the last street is only ground and woods: the rest of it is never seen
k_=(far<(62 if MAR else 175))|np.array([bool(re.search('Ground|^(Out_)?Town_(Lawns|Asphalt)|Wood|River|Levee$|Rough|Sinkhole|Rim_|Broken|Barricade',n)) for n in N])[W]; T,C,W,mid=T[k_],C[k_],W[k_],mid[k_]
nm=P0[W]; st=lambda rx: np.array([bool(re.search(rx,n)) for n in N])[W]; s=srgb(C); r,g,b=s.T; top=s.max(1); low_=s.min(1)
nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; nrm=nrm/np.maximum(2*ar,1e-12)[:,None]; up=nrm[:,1]
near=lambda c,t: np.abs(s-np.array(c)).max(1)<t
def lawn_tones(n):
    q=np.random.default_rng(3); a=np.array([[.30,.34,.13],[.36,.37,.17],[.26,.31,.11],[.44,.41,.21],[.33,.36,.14]] if JUDE else [[.42,.38,.17],[.47,.38,.20],[.36,.33,.14],[.52,.41,.24],[.40,.36,.17]]); return a[q.integers(0,5,n)]*q.uniform(.75,1.2,(n,1))
LAWN=np.array([2.1,1.75,1.15] if HOME else [1.9,1.9,1.3] if JUDE else [2.0,1.55,1.0])
GREENS='_Leaves|_Moss|Far_Wood|^Woods$|(?<!Garden)_Beds|_Yard$|Bushes|Vine|Weeds|Seedlings|Rim_Wood$'
# 0 brick 1 slate 2 painted 3 concrete 4 asphalt 5 fence 6 bark 7 earth 8 plain 9 glass 12 lawn 13 car paint 14 metal 15 a lamp 17 yellow line 20 wood 22 the town's stone
K=np.full(len(T),2); grey=(top-low_<.05); warm=(r>b*1.22)&(top<.74)
HOUSE='^(South|Church|East|Shop|North|Northeast|West_North|West_Far|Highway_East)_(Block_)?\\w*\\d$|^Block_\\d'; h_=st(HOUSE); K[h_&(up>.22)&(up<.97)&(top<.62)]=1; K[(h_|st('Shops'))&warm&(np.abs(up)<.5)&(r-b>.10)&(r<.72)]=0
if MAR:                                                 # stucco on the big houses, boards on the narrow ones, shutters and doors of wood, slate over them
    H2='^(House|Near_House|End|Side|Home|Across|South|North|Corner_Shop)_?'; m_=st(H2)&~st('Iron|Yard|Fence'); K[m_]=2
    for n_ in [n for n in set(N) if re.search(H2,n) and not re.search('Iron|Yard|Fence',n)]:
        q_=nm==n_; e_=q_&(np.abs(up)<.3)&(top<.90)&(low_>.36); 
        if not e_.any(): continue
        u_,i_=np.unique(np.round(s[e_],2),axis=0,return_inverse=True); w_=u_[np.argmax(np.bincount(i_.ravel(),ar[e_]))]; wide=np.ptp(T[q_][...,0])>7.2 or np.ptp(T[q_][...,2])>14.; K[q_&(np.abs(s-w_).max(1)<.075)]=22 if wide else 2
    K[m_&(up>.22)&(up<.97)&(top<.66)]=1; K[m_&(np.abs(up)<.6)&(top<.62)&(top-low_>.055)&(K!=22)]=20; K[st('_Iron$')]=14; K[st('Back_Yard')]=7; K[st('Yard_Ground')]=3; K[st('Dumpster')]=np.where((r>b*1.25)[st('Dumpster')],20,np.where((top>.5)[st('Dumpster')],3,14)); K[st('Streetlight')]=14
K[st('Town_Asphalt')]=4; K[st('Town_Walks|Town_Kerbs|Town_Drives|StJude_Path|Park_Walks')]=3; K[st('Town_Lawns|^Levee$|Rough_Ground')]=12; K[st('River')]=9; K[st('Railway')]=7
K[st('Road_Lines')]=8; K[st('Road_Lines')&(r>b*1.5)&(top>.6)]=17; gone=st('Road_Lines')&(top<.4)
K[st('_Wood$')]=6; K[st('Poles')&(r>b*1.12)]=20; K[st('Poles')&grey]=14; K[st('Fence|Park_Rail')&grey]=14; K[st('_Fence_')&~grey]=2
K[st('StJude_(Walls|Tower|Porch|Pillar|Loft_Stair)|Rectory_(Walls|Stone)')]=8; K[st('StJude|Rectory')&(r>b*1.10)&(top>.60)&(g>r*.85)&~st('Nave|Table|Small|Sign|Beds|Path|Roof')]=22; K[st('StJude|Rectory|Armory|Band|Park')&grey&(top<.30)]=14
K[st('StJude_(Porch|Pillar)')&(K==22)]=23
K[st('StJude_Roof|Rectory_Stone')&(np.abs(r-b)<.06)&(top<.56)]=1; K[st('StJude|Rectory')&(top<.72)&(r>b*1.25)&(r-b<.24)&(g<r*.82)]=20; K[st('StJude_Sign')]=20
K[st('StJude_Nave')&(top>.70)]=2; K[st('StJude_Nave')&(top<=.56)]=20; K[st('StJude_Table')]=2; K[st('StJude_Small')&grey&(top>.7)]=14; K[st('StJude_Small')&(g>r*1.05)]=14; K[st('StJude_Small')&(r>b*1.2)]=20
K[st('Armory_Walls')]=8; K[st('Armory_Walls')&(r>b*1.4)]=0; K[st('Armory_Walls')&near((.76,.73,.67),.07)]=22; K[st('Armory_Walls')&near((.38,.42,.40),.05)]=14; K[st('Armory_Panes')]=9; K[st('Armory_Roof')]=3; K[st('Armory_Hall')]=8
K[st('Bandstand_Deck')]=20; K[st('Bandstand_(Posts|Fallen|Roof)')]=2; K[st('Park_Benches')&~(grey&(top<.3))]=20; K[st('Park_Small')]=3; K[st('Park_Small')&(g>r*1.05)]=14
CAR='Car_\\w*Body|Dark_Car|_Car_\\d'; c_=st(CAR+('|^Sedan_Body|^Crew_Truck' if MAR else '')); K[c_]=13; K[c_&grey&(top<.30)]=8; K[c_&near((.76,.78,.79),.06)]=14; K[st('Freight')]=2
K[(st('Glass')|((h_|st('Shops|Body'))&(b>r*1.10)&(top<.72)&(top>.24)&(np.abs(up)<.5)))&~(MAR&st('Dumpster'))]=9
K[st('Park_Lamps|Streetlight')&near((.96,.92,.78),.05)]=15; K[st('Poles')&near((.97,.92,.73),.03)]=15; K[st('StJude_(Porch|Nave)')&near((.97,.92,.73),.09)&(mid[:,1]>2.4)&(ar<.02)]=15
if HOME:                                                # a wooden quarter: weatherboards, shingles, tin, cedar, gravel
    K[st('^Out_(Across|Home|West|Broken)')]=2; q_=st('^Out_(Across|Home|West)_')&~st('Yard|Fence'); K[q_&(np.abs(up)>.22)&(np.abs(up)<.97)&(top-low_<.12)&(top<.72)]=1; K[q_&(top<.36)&(np.abs(up)<.3)]=9; K[q_&near((.67,.58,.50),.06)]=3
    K[st('^Out_(Roof|Wing_Roof)$')]=2; K[st('^Out_(Roof|Wing_Roof)$')&(top<.60)&(up>.2)]=1; K[st('^Out_W(all|ing)_[NSEW]$')]=2; K[st('^Out_Wall_')&(mid[:,1]<-.04)]=3; K[st('Wing_Panes')]=9; K[st('^Porch_Roof')]=2; K[st('^Porch_Roof')&(up>.5)]=1
    K[st('^Porch$')]=20; K[st('^Porch$')&(top>.62)]=2; K[st('^Porch$')&(mid[:,1]<-.3)&grey]=3; K[st('^Porch_Things|Garden_Things')]=8; K[st('Gravel|Garden_Path')]=3; K[st('Garden_(Beds|Fence)|Cedar|Clothes')]=20; K[st('Garden_Beds')&(top<.50)&(up>.5)]=7; K[st('Philips')]=2; K[st('Philips')&(up>.3)]=1; K[st('Back_Step')]=20; K[st('Back_Step_Roof')]=1
    K[st('Mailbox')]=14; K[st('Mailbox')&(r>b*1.2)]=20; K[st('Sinkhole_Land')]=12; K[st('Sinkhole_Wall')]=7; K[st('Barricade')]=8; K[st('Barricade')&grey]=14; K[st('_Fence')&st('^Out_')]=2; K[st('Clothes')&(top>.70)]=8
# lamps are on at people's homes: some of their panes are lit
hs=np.array([hash(('%s|%d|%d'%(n,int(z//1.6),int(x//1.6))).encode()) if False else (sum(map(ord,n))*7+int(z//1.7)*13+int(x//1.7)*29)%10 for n,(x,_,z) in zip(nm[K==9],mid[K==9])]) if (K==9).any() else np.zeros(0)
q_=np.where(K==9)[0]; f_=(hs<(0 if HOME else 3 if JUDE else 2 if MAR else 7))&~st('Armory|River|Car|Glass$')[q_]; K[q_[f_]]=11
C[st('Armory_Walls')&near((.38,.42,.40),.05)]=srgb_to((.25,.29,.26)); C[K==12]*=.55; C[K==9]=np.array([.05,.06,.07]); C[st('River')]=np.array([.10,.08,.06])
C[(K==22)|(K==23)]*=np.array([1.0,.97,.90]) if MAR else np.array([1.0,.90,.80]); C[K==4]*=np.array([.90,1.,1.16])*.62 if JUDE else np.array([1.05,1.,.97])*1.15
if MAR: q_=c_&(K==13)&(r>b*1.35); C[q_]=C[q_]*np.array([.42,.30,.30]); C[(K==4)]*=1.35; C[K==20]*=.9
if not JUDE and not MAR: C[st('Bandstand_(Posts|Deck)')]*=np.array([.98,.93,.84]); q_=st('Bandstand_Roof')&(top<.66)&(low_<.5); C[q_]=srgb_to(np.where((g>r*1.1)[q_][:,None],np.array([.40,.47,.41]),np.array([.46,.34,.25]))*(.86+.28*np.random.default_rng(6).random((q_.sum(),1)))); q_=st('Bandstand_(Posts|Deck)'); C[st('Park_Benches')&(K==20)]=C[st('Park_Benches')&(K==20)]*np.array([.50,.58,.46])
if JUDE and not HOME:                                   # boards under the porch roof, dark as he painted them; glass in colours, lit (24); lanterns down the nave, so that one sees into the church from the street
    q_=st('StJude_Porch')&near((.70,.50,.38),.05); K[q_]=20; C[q_]=srgb_to((.40,.25,.15)); q_=st('StJude_(Walls|Tower)')&(K==8)&(top-low_>.20)&~((r>g)&(g>b)&(r-b<.45)); K[q_]=24; C[K==20]*=np.where(st('StJude_Nave')[K==20][:,None],.75,1.)
GREEN=st(GREENS)&~st('_Wood$'); gone|=st('^Nothing$' if MAR else '^(?:%s)'%L_['drop'])
if JUDE: gone|=st('StJude_Small')&(mid[:,0]>-10)&False
keep=np.array([True]*len(N)); keepT=~gone&~GREEN&(ar>1e-9)
CROWN,CNM,CCOL,CN=T[GREEN&~gone],nm[GREEN&~gone],s[GREEN&~gone],nrm[GREEN&~gone]
far_=np.array([-.02,-30.,0]); MORE=[(far_+np.array([[[0,0,0],[.01,0,0],[0,.01,0]]]),np.array([.5,.5,.5]),'Nothing_Lit',k) for k in (11,15)]      # (the reckoning wants one of each: they lie under the ground)
if MAR:                                                 # the cars by the kerb, fine enough to look down on
    from fine_car import car
    for i_,(kind_,x_,z_,d_,col_) in enumerate((('sedan',-4.30,8.52,-1,(.10,.11,.12)),('sedan',11.8,8.5,-1,(.30,.05,.045)),('pickup',15.1,3.85,1,(.20,.27,.26)),('sedan',-16.6,8.5,-1,(.62,.60,.54)),('suv',-22.,3.8,1,(.13,.17,.25)),('sedan',25.,8.5,-1,(.34,.36,.37)))):
        t_,n_,cc_,kk_,L_c=car(kind_,col_,2 if i_<2 else 3); t_=t_.astype(float); p_=np.stack([x_+d_*(t_[...,0]-L_c/2),-3.60+t_[...,2],z_+d_*t_[...,1]],-1); m_=np.stack([d_*n_[...,0],n_[...,2],d_*n_[...,1]],-1); g_=np.cross(p_[:,1]-p_[:,0],p_[:,2]-p_[:,0]); f_=(g_*m_.sum(1)).sum(1)<0; p_[f_]=p_[f_][:,::-1]; MORE.append((p_,cc_.reshape(len(p_),-1,3).mean(1) if np.ndim(cc_)==3 else cc_,'Parked_%d'%i_,np.asarray(kk_).reshape(len(p_),-1)[:,0]))
if JUDE and not HOME:
    for x_,y_,z_,r_ in ((0,3.7,-13.6,.11),(0,3.7,-20.5,.11),(0,3.7,-27.5,.11),(-1.1,1.9,-35.2,.05),(1.1,1.9,-35.2,.05),(-.7,1.95,-35.3,.05),(.7,1.95,-35.3,.05)):
        a_=np.array([[1,0,0],[0,0,1],[-1,0,0],[0,0,-1]])*r_; o_=np.array([x_,y_,z_]); MORE.append((np.array([[o_+a_[i],o_+a_[(i+1)%4],o_+[0,e_*r_*1.5,0]] for i in range(4) for e_ in (1,-1)]),np.array([1.,.8,.5]),'Nothing_Lit',15))
if HOME:                                                # the colours he painted it in, from the porch (v5_roberts_kitchen v019 to v024)
    rr_=np.random.default_rng(8); paint=lambda q,c,v=.06: C.__setitem__(q,srgb_to(np.clip(np.array(c)*(1+v*rr_.normal(size=(int(q.sum()),1))),0,1)))
    w_=st('^Out_W(all|ing)_[NSEW]$')&(K==2); paint(w_,(.86,.77,.61),.02); paint(w_&(mid[:,1]<-.04),(.62,.46,.36))
    q_=st('^Porch$'); deck=q_&(up>.6)&(mid[:,1]<.1)&(mid[:,1]>-.1); tall=q_&(mid[:,1]>1.02); paint(q_,(.42,.28,.18),.10); paint(deck,(.60,.41,.28),.10); paint(tall,(.84,.76,.62),.03); paint(q_&(mid[:,1]<-.02)&~deck,(.66,.58,.47),.06); K[q_]=20; K[tall]=2
    q_=st('^Porch_Roof'); paint(q_,(.80,.71,.56),.03); K[q_]=2; paint(q_&near((.60,.45,.35),.07),(.40,.26,.16),.08); K[q_&near((.60,.45,.35),.07)]=20
    q_=st('^(Out_Roof|Out_Wing_Roof|Porch_Roof)$')&(up>.30)&(top<.66)&(top-low_<.12)&(ar>.02); paint(q_,(.66,.63,.60),.05); K[q_]=2
    q_=st('^Out_(Across|Home|West)_')&np.isin(K,(2,))&(low_>.74); C[q_]*=np.array([.96,.84,.66]); q_=st('^Out_(Across|Home|West)_')&(K==1); C[q_]*=np.array([1.25,1.12,.98])
    q_=K==4; paint(q_,(.66,.61,.54),.03); K[q_]=3; gone|=st('Road_Lines'); q_=st('Gravel'); C[q_]*=np.array([1.12,1.04,.92]); q_=st('Town_(Walks|Kerbs|Drives)'); C[q_]*=np.array([1.02,.95,.84])
    C[K==6]*=np.array([.86,.80,.72])
    q_=st('^Out_Car_1_Body')&(K==13)&(top-low_<.20); paint(q_,(.36,.50,.50),.0)              # the neighbour's sedan is a faded green, or it is the grandmother's wagon over again
    # the kindling by the door: split and round logs with bark and pale ends, eight corners are a stack of pipes
    q_=st('^Porch_Things$')&(mid[:,0]>1.24)&(mid[:,0]<1.92)&(mid[:,1]<.33)&(mid[:,2]>.33)&(mid[:,2]<.79); gone|=q_; bark=int(np.bincount(K[st('^Out_Oak_\\d+_Wood$')]).argmax()); lt,lc,lk=[],[],[]
    for row in range(3):
        for j_ in range(6-row%2):
            o=np.array([1.305+.113*j_+.056*(row%2)+rr_.normal()*.004,.060+.098*row,.56+rr_.normal()*.02]); ln=.205+rr_.normal()*.012; n_=22; a_=np.linspace(0,2*np.pi,n_,endpoint=False); split=rr_.random()<.45; cut=rr_.uniform(0,6.28)
            r_=.053*(1+.05*np.sin(a_*3+rr_.uniform(0,6))+.03*np.sin(a_*7+rr_.uniform(0,6))); c_=np.cos(a_-cut); r_=np.where(split&(c_>.25),r_*.25/np.maximum(c_,.25),r_); flat=split&(c_>.25)
            zz=np.linspace(-ln,ln,5); ring=np.stack([np.stack([o[0]+r_*(1+.02*np.sin(a_*5+z_*30))*np.cos(a_),o[1]+r_*np.sin(a_),np.full(n_,o[2]+z_)],1) for z_ in zz]); wood_=np.array([.66,.47,.29])*rr_.uniform(.88,1.08); skin=np.array([.34,.25,.18])*rr_.uniform(.85,1.15)
            for m_ in range(4):
                for i_ in range(n_):
                    b_=(i_+1)%n_; A_,B__,C_,D__=ring[m_,i_],ring[m_,b_],ring[m_+1,b_],ring[m_+1,i_]; f_=bool(flat[i_]&flat[b_]); lt+=[[A_,B__,C_],[A_,C_,D__]]; lc+=[wood_*.92 if f_ else skin]*2; lk+=[20 if f_ else bark]*2
            for e_,m_ in ((-1,0),(1,4)):
                c0=np.array([o[0],o[1],o[2]+zz[m_]+e_*.001]); h_=c0+(ring[m_]-c0)*.55; h_[:,2]=c0[2]
                for i_ in range(n_):
                    b_=(i_+1)%n_; for_=[[c0,h_[i_],h_[b_]],[h_[i_],ring[m_,i_],ring[m_,b_]],[h_[i_],ring[m_,b_],h_[b_]]]; lt+=[t_[::e_] if e_<0 else t_ for t_ in for_]; lc+=[wood_*1.12,wood_,wood_]; lk+=[20]*3
    lt,lc,lk=np.array(lt,float),srgb_to(np.clip(np.array(lc),0,1)),np.array(lk); MORE.append((lt,lc,'Nothing_Lit',lk))
    def round_(t,I,a=.75):                              # a trunk he can walk up to is round and knotted
        v,j=np.unique(np.round(t.reshape(-1,3),3),axis=0,return_inverse=True); j=j.reshape(-1,3); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); vn=np.zeros_like(v); [np.add.at(vn,j[:,i],n) for i in range(3)]; vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12); vt=vn[j]
        for _ in range(3):
            big_=np.linalg.norm(t-np.roll(t,1,1),axis=2).max(1)>.24; q,qn,qi=t[big_],vt[big_],I[big_]; m=(q+np.roll(q,-1,1))/2; mn=qn+np.roll(qn,-1,1); mn/=np.maximum(np.linalg.norm(mn,axis=2,keepdims=True),1e-9); on=lambda P,V,N_: P-((P-V)*N_).sum(-1,keepdims=True)*N_; b=np.roll(q,-1,1); bn=np.roll(qn,-1,1); m=m*(1-a)+a*(on(m,q,qn)+on(m,b,bn))/2
            A,B_,D=q[:,0],q[:,1],q[:,2]; E,F_,G_=m[:,0],m[:,1],m[:,2]; na,nb,nd=qn[:,0],qn[:,1],qn[:,2]; ne,nf,ng=mn[:,0],mn[:,1],mn[:,2]; z=lambda *x: np.stack(x,1); t=np.concatenate([t[~big_],z(A,E,G_),z(E,B_,F_),z(G_,F_,D),z(E,F_,G_)]); vt=np.concatenate([vt[~big_],z(na,ne,ng),z(ne,nb,nf),z(ng,nf,nd),z(ne,nf,ng)]); I=np.r_[I[~big_],qi,qi,qi,qi]
        f=lambda p,s_: np.sin(p[...,0]*s_+np.sin(p[...,1]*s_*.45)*1.3)*np.sin(p[...,2]*s_*1.1+np.sin(p[...,1]*s_*.35+1.)*1.2); th=np.clip((1.6-t[...,1])/2.2,.25,1); t=t+vt*((.030*f(t,7.)+.014*f(t,17.))*th)[...,None]; return t,I
    q_=np.where(st('^Out_Oak_\\d+_Wood$')&(way(np.array(L_['path'],float))(mid[:,[0,2]])<8)&(mid[:,1]<5.5)&~gone)[0]
    if len(q_): t2,i2=round_(T[q_],q_); gone[q_]=True; T=np.concatenate([T,t2]); W=np.r_[W,W[i2]]; C=np.concatenate([C,C[i2]]); K=np.r_[K,K[i2]]; keepT=np.r_[~gone&~GREEN&(ar>1e-9),np.ones(len(t2),bool)]; print('trunks',len(q_),'to',len(t2),file=sys.stderr)
    else: keepT=~gone&~GREEN&(ar>1e-9)
    def bx(x0,y0,z0,x1,y1,z1,c,k): v=np.array([[x,y,z] for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)],float); q=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; MORE.append((np.array([v[list(t)] for a_,b_,c_,d_ in q for t in ((a_,b_,c_),(a_,c_,d_))]),srgb_to(c),'Nothing_Lit',k))
    cream,green=(.90,.83,.69),(.30,.35,.28)
    for x0,x1,y0,y1 in ((-5.02,-3.52,1.25,2.31),(2.72,4.18,.90,2.03)):      # the two windows on the porch side: casings, a sill, and the green shutters nobody has closed for years
        bx(x0-.10,y0-.02,.14,x0,y1+.02,.225,cream,2); bx(x1,y0-.02,.14,x1+.10,y1+.02,.225,cream,2); bx(x0-.13,y1,.14,x1+.13,y1+.13,.235,cream,2); bx(x0-.14,y0-.07,.14,x1+.14,y0,.27,cream,2)
        for a_,b_ in ((x0-.47,x0-.11),(x1+.11,x1+.47)):
            bx(a_,y0-.02,.18,a_+.05,y1+.02,.225,green,2); bx(b_-.05,y0-.02,.18,b_,y1+.02,.225,green,2); [bx(a_,y_,.18,b_,y_+.06,.225,green,2) for y_ in (y0-.02,(y0+y1)/2-.03,y1-.04)]
            for i in range(int((y1-y0)/.042)): y_=y0+.04+i*.042; bx(a_+.05,y_,.185,b_-.05,y_+.026,.212,np.array(green)*.92,2)
    bx(-.56,0,.14,-.45,2.10,.225,cream,2); bx(.41,0,.14,.52,2.10,.225,cream,2); bx(-.60,2.06,.14,.56,2.13,.235,cream,2); bx(-.60,2.46,.14,.56,2.58,.235,cream,2); [bx(x_-.014,2.13,.14,x_+.014,2.46,.20,cream,2) for x_ in (-.22,.18)]
_t=np.concatenate([a for a,_,_,_ in MORE]); _c=np.concatenate([np.broadcast_to(np.asarray(q),(len(a),3)) for a,q,_,_ in MORE]); N=list(N)+['Nothing_Lit']; keep=np.r_[keep,True]; W=np.r_[W,np.full(len(_t),len(N)-1)]; T=np.concatenate([T,_t]); C=np.concatenate([C,_c]); K=np.r_[K,np.concatenate([np.full(len(a),k) for a,_,_,k in MORE])]; keepT=np.r_[keepT,np.ones(len(_t),bool)]
nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; nrm=nrm/np.maximum(2*ar,1e-12)[:,None]; mid=T.mean(1)
PATH=np.array(L_['path'],float); off=way(PATH); YAW=0; GLASS=None
q_=np.isin(K,(17,))|((K==8)&np.array([bool(re.search('Lines',n)) for n in N])[W]); T[q_,:,1]+=.010                  # painted lines lie on the asphalt, not in it
def solids():
    ix=np.where(keepT&(ar>1e-9))[0]; print(len(ix),'triangles of the set')
    def limit(m,I):
        d=off(m[:,[0,2]]); k=K[I]; ground=np.isin(k,(3,4,12,17,7)); wall=np.isin(k,(0,1,2,5,13,20,22)); front=HOME&wall&(m[:,2]>-.05)&(m[:,2]<3.9)&(np.abs(m[:,0])<5.9)&(m[:,1]<3.)      # the porch is looked at from two steps off: the leaves' shadows on its boards are as fine as on the ground
        d=d*1.9+3. if MAR else d
        return np.where(front,.085,np.where(ground,np.where(d<6,.22,np.where(d<14,.45,np.where(d<30,1.2,np.where(d<60,3.5,30.)))),np.where(wall,np.where(d<8,.34,np.where(d<20,.8,np.where(d<45,3.,30.))),np.where(d<24,1.2,30.))))
    P,I=refine(T[ix],ix,limit,1500000 if not HOME else 2000000); k=K[I]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(n,axis=1); q=a>1e-12; P,I,k,n,a=P[q],I[q],k[q],n[q],a[q]; n/=a[:,None]; u,v=frame(n); UV=np.stack([(P*u[:,None]).sum(-1),(P*v[:,None]).sum(-1)],-1)
    p,nn,uv,kk,col,own,f=weld(P,n,a,k,C[I],UV,W[I]); np.savez('solid.npz',P=p.astype(np.float32),N=nn.astype(np.float32),UV=uv.astype(np.float32),K=kk.astype(np.uint8),C=col.astype(np.float32),F=f.astype(np.int32),I=own,FN=W[I]); print('solid',len(p),'corners',len(f),'triangles',{int(q):int((kk==q).sum()) for q in np.unique(kk)})
if __name__=='__main__': solids()
