"""build.py (lots): the three places of Volume 6 where one pulls in off the street, by day: LOT=gas_go|kwik_stop|cosmic_comics|pit_stop|bindery. Each is its own set (assets/3d/locales), every piece told
what it is made of; trees, hedges and weeds become splats (grow.py). The shop's own room is left out: the room built for the story stands in it, and its windows are panes one sees through both ways.
Run in its own folder with PLACE_DIR set to it (place.sh). Out: solid.npz"""
import sys,os,re,numpy as np,math
H_=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(os.path.join(H_,'..','..','..','..'))+'/'; sys.path.insert(0,G+'tools/splat'); import set_mesh as S
from common import *
import plan as PL,yards as YD
LOT=os.environ['LOT']; L_=dict(
 gas_go=dict(glb='nexcorp_gas_go',room=(-5.98,5.98,-9.0,-.02,3.3),drop='Pickup|NexVan|NexMan|Skip_|Window_S|Window_Ledge|Door_Glass|Lot_Thermometer|Wear',glass=[(-5.6,-1.95,.55,2.55,.02),(1.95,5.6,.55,2.55,.02),(-1.5,1.5,.1,2.15,.01)],path=[[-26,27],[-14,14],[-8,12],[-2,5.5],[2,3],[5,11],[9,10],[14,9],[24,8],[25,0],[22,-3],[14,-3],[9,-1],[7,-6]]),
 kwik_stop=dict(glb='kwik_stop_outside',room=(-5.97,5.97,-9.0,-.02,3.05),drop='Reporter_White|Shop_Indoors|Window_S_[+-]1_Glass|Door_Glass|Door_Transom|StockRoom|Floor|Ceiling|Crown|QtrRound|Quarter|CorkBoard|Convex|Conduit|Pipe_EW|Decal|Front_Window',glass=[(-4.75,-2.0,.9,2.2,-.01),(2.0,4.75,.9,2.2,-.01),(-1.45,1.45,.1,2.4,-.01)],path=[[-14,22],[-10,8],[-8,4],[-3,2.5],[0,4],[4,3],[9,6],[10,14],[0,20],[-12,27]]),
 cosmic_comics=dict(glb='cosmic_comics_outside',room=(-4.97,4.97,-15.95,-.02,2.85),drop='Shop_Indoors|BO_|Keys|WinRiser|WinE|Open_Sign|Floor|Ceil|Crown|Tile_|Wear_Push|Switch|Bell|Win_S_Glass|Win_SE_Glass|Front_Door_Glass|Front_Sidelight_Glass|Galactus',glass=[(-4.35,-1.65,.8,2.3,-.1),(1.65,4.35,.8,2.3,-.1),(-.95,.95,.25,2.1,-.02)],path=[[-20,10],[-10,11],[-4,8],[0,5],[0,2],[5,1.8],[9,9],[2,14],[-2,24]]),
 # the back of the Pit Stop (the dumpsters, the alley behind it) and the front of The Bindery: both stand round a room that is its own set, so only what is out of doors is taken ("only")
 pit_stop=dict(glb='pit_stop_interior',room=(-5.5,5.5,-11.0,-.02,3.02),drop='Lot_Enclosure|Lot_Car_|Lot_LA_|Pickup_|Lot_Print|Powerade|Lot_Fence|Milk_Crate|Strip_Across$|Strip_Across_Sign$|Lot_Dumpster|Lot_Recycl|Lot_Pallet|Bread_Rack|Grease_Bin$|Grease_Bin_Lid|Back_Door|Screen_Door|Lot_Treeline',only='Lot_|Country|Far_|Front_|Behind|Back_Ground|Grease_Bin_Stain|Roof_|Strip_|Tree_Line|Across|Highway|Butt_Can',glass=[],path=[[9,-11.6],[4.5,-12],[3,-13],[0,-12.6],[-4,-13],[-3,-16],[2,-17],[6,-17],[9,-15],[10,-20],[-4,-20],[-9,-14],[-9,-4],[-9,2]]),
 bindery=dict(glb='bindery',room=(-2.,2.,-11.1,-.02,3.58),drop='Maya_Bike|Front_Glass|Door|Front_Transom|Front_Bars|Front_Post|Front_Sill|Front_Knee|Front_Header',only='Lot_|Row|Far_|Front_|Facade|Across|Back_(Ced|Dump|Fence|Strip|Trees)|Bike|Storefront|Side_Blocks|Sidewalk|Verge|Street|Curb|Ground|Interst|Live',glass=[(-2.06,-.1,.44,2.6,0.),(1.09,2.06,.44,2.6,0.),(-2.05,2.05,2.66,3.22,0.)],path=[[-14,1.6],[-6,1.5],[0,1.2],[6,1.5],[14,1.6],[7,5],[0,8],[-7,6],[-3,12],[0,20],[4,27],[30,27]]))[LOT]
T,C,W,N=S.glb(G+'assets/3d/locales/%s.glb'%L_['glb']); C=C[:,:3].copy(); T=T.astype(float).copy(); FINE=()
SUN=dict(way=[-.42,.74,.52],light=[1.,.93,.80],strength=2.9); TOWER=[0.,0.,0.,0.]
AIR=dict(haze=[.52,.64,.80,.0011],wet=0.,along_z=False,bright=[-.25,.55,.35],calmer=.05,dawn=1.15,lamps=.0,exposure=.62)
LAWN=np.array([2.3,2.0,1.5]) if LOT!='pit_stop' else np.array([3.1,2.4,1.5])
def lawn_tones(n): r=np.random.default_rng(3); a=np.array([[.30,.34,.13],[.36,.37,.17],[.26,.31,.11],[.44,.41,.21],[.33,.36,.14]]) if LOT!='pit_stop' else np.array([[.62,.53,.30],[.55,.46,.25],[.47,.43,.22],[.70,.60,.36],[.40,.39,.19]]); return a[r.integers(0,5,n)]*r.uniform(.75,1.2,(n,1))
GREENS='Live_Oak|Street_Oak|Crepe_Myrtle|Woods|Far_Trees|Treeline|Trees_Beyond|Lot_Trees|Hedge|Shrub|Weeds|Gallatin_Median_'
P0=np.array(N,object); nm=P0[W]; st=lambda rx: np.array([bool(re.search(rx,n)) for n in N])[W]; s=srgb(C); r,g,b=s.T; top=s.max(1); low_=s.min(1)
nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; nrm=nrm/np.maximum(2*ar,1e-12)[:,None]; mid=T.mean(1)
near=lambda c,t: np.abs(s-np.array(c)).max(1)<t
# 0 brick 1 slate 2 painted 3 concrete 4 asphalt 5 fence 6 bark 7 earth 8 plain 9 glass 12 lawn 13 car paint 14 metal 17 yellow line 20 a wooden pole
K=np.full(len(T),2); warm=(r>b*1.22)&(top<.72); up=nrm[:,1]
HOUSE='^House_\\d|Houses_|Far_House|Next_Streets|South_Office|Across_Bodies|East_Shop|^Unit_|Strip_Body|^Wing|Shops_Beyond|^Across_\\d'; h_=st(HOUSE); K[h_&warm&(np.abs(up)<.5)&(r<.72)&(r-b>.10)&st('House|Office|Next_Streets|Across')]=0; K[h_&(up>.22)&(up<.97)&(top<.62)]=1
K[st('Lot_Asphalt|^Roads|GasGo_Lot|Fifth_Road|Gallatin_Road|East_Lot|Lot_Apron|Lot_Side$|Lot_Side_|Lot_Behind|Alley_Apron|Lot_Wear|Road_Wear')]=4; q_=st('Lot_Wear|Road_Wear'); C[q_]=np.maximum(C[q_]*np.array([.92,.92,.95]),srgb_to((.315,.31,.305)))      # tyre marks and mended places are asphalt too, and worn
K[st('Walk|Kerb|Curb|Sidewalk|Wheel_Stops|Backlot_Pad|^Island_\\d$|^Island_[^S]|House_Drives|CarWash_Floor|Front_Threshold|Lots_Joined|Storm_Drains|Tank_Lids')&~st('Walk_Things')]=3
K[st('Pump_Islands')&near((.68,.655,.61),.05)]=3; K[st('Road_Paint|Lot_Paint|Street_Marks|Lot_Marks')]=8; K[st('Road_Paint|Street_Marks')&(r>b*1.5)&(top>.6)]=17
K[st('Ground_|Lawns|Gallatin_Median$')]=12; K[st('Planted_Edges|Corner_Bed|Lot_Edge|Gallatin_Median')&(r>g*1.05)&(top<.55)]=7; K[st('Planted_Edges|Corner_Bed|Lot_Edge')&(np.abs(r-b)<.12)&(top>.6)]=3; K[st('Lot_Edge|Gallatin_Median$')&(g>r*1.04)]=12
K[st('Fence|Dumpster_Enclosure')&(r>b*1.12)]=5; K[st('Power_Poles')&(r>b*1.2)]=20; K[st('Power_Poles')&(r<=b*1.2)]=14; K[st('Front_Brick|Store_Side')&near((.52,.30,.24),.06)]=0
K[st('Street_Lamp|Signals|Lot_Lights|Lot_Lamps|Pole|Roof_Unit|Roof_Vents|Dumpster$|Bollard|Mullion|Window_Mull|Frame|Win_S.*(Frame|Mull)|Downspout|Brush|Bike|Rack')&(np.abs(r-b)<.08)]=14
CAR='Sedan|Wagon|_Car_|^Car_|Customer_|Corolla|House_Car|Office_Car|Across_Car|GasGo_Car_\\d'; c_=st(CAR)&~st('Car_Wash'); K[c_]=13; K[c_&(top<.22)]=8; K[c_&near((.46,.47,.49),.05)]=14; K[c_&near((.64,.66,.68),.05)]=14
K[st('Glass')|(h_&near((.40,.50,.55),.035))|near((.22,.31,.35),.03)|near((.24,.31,.35),.03)|near((.24,.33,.34),.04)|(st('House|Shops|Office|KwikStop_Front|GasGo_Shop|Next_Streets|Houses')&(b>r*1.12)&(top<.56)&(top>.24)&(np.abs(up)<.3))]=9
K[st('GasGo_Shop|KwikStop_Front')&(b>r*2)]=2
if LOT in ('pit_stop','bindery'):
    K[:]=2; BODY='^Across_(East|West|Far|Shop)|^Country_(Strip|Home)|^Behind_Houses|^Strip_Across|^Across_Houses|^Side_Blocks|^Row_'; h_=st(BODY); brick=(r-b>.12)&(r-g>.08)&(r<.72)&(np.abs(up)<.5); K[h_&brick]=0; K[h_&(up>.22)&(up<.97)&(top<.5)]=1
    K[st('Lot_Asphalt|^Highway$|Country_(Alley|Passage|Side_Road|Lot_NW)|^Far_Lot$|^Front_Drive|^Street_Asphalt|^Across_Apron|^Back_Strip|Grease_Bin_Stain')]=4
    K[st('_Walk|Curb|Apron_\\d|Wheel_Stop|Lot_Enclosure|Front_Bed_Edge|^Sidewalk|^Lot_Drive|CurbRamp|Front_Footing|^Interstate|Walk_Stock')&~st('Highway_Stock')]=3; K[st('Ground|Verge_[EW]|Front_Verge|Lot_Field|Country_(Dry|Ditch)')]=12; K[st('Front_Bed_\\d')]=7
    K[st('Fence')&(r>b*1.12)]=5; K[st('Country_Pole|Far_Pole|Lot_Pole_N')]=20; K[st('Pole')&(r<=b*1.15)]=14; K[st('Lot_Pole_\\d|Lot_Pole$|Lot_Pole_Head|Street_Lamp|Roof_|Dumpster|Back_Fence|Bike_Rack|Parapet_N_Cap|Transformer')]=14; K[st('Lot_Stripe|Lot_Marks|Highway_Stock|Street_Center|Far_Lot_Stock')]=8; K[st('Highway_Stock|Street_Center')&(r>b*1.8)]=17
    c_=st('_Car_'); K[c_]=13; K[c_&(top<.22)]=8; K[c_&near((.74,.76,.78),.05)]=14; K[near((.24,.29,.32),.03)|near((.26,.30,.36),.03)|near((.20,.25,.28),.03)|near((.50,.58,.62),.02)]=9; GREENS='Oak|Trees|Tree_Line|Cedars|Woods|Scrub|Shrub'
    if LOT=='pit_stop':                                    # Andy's paint: warm stucco on the building, blocks of concrete round the dumpster, a lot more worn than black
        C[st('^Wall_|^Parapet_N$')]=srgb_to((.74,.65,.53)); C[st('Lot_Enclosure')]=srgb_to((.66,.60,.52)); C[st('Lot_Asphalt|Country_Alley|Country_Passage')]=srgb_to((.285,.272,.258)); C[st('Country_Pole|Lot_Pole_N|Far_Pole')&(K==20)]=srgb_to((.30,.245,.20)); C[st('Parapet_N_Cap')]=srgb_to((.36,.35,.34)); C[st('Country_Dry|Lot_Field')]=srgb_to((.62,.55,.36))
C[K==12]*=.5; C[K==4]*=np.array([1.02,1.,.97])*(1.7 if LOT=='gas_go' else 1.); C[K==9]=np.array([.05,.065,.075])
x0,x1,z0,z1,y1=L_['room']; m_=mid; GREEN=st(GREENS)
inside=(m_[:,0]>x0)&(m_[:,0]<x1)&(m_[:,2]>z0)&(m_[:,2]<z1)&(m_[:,1]<y1)&(m_[:,1]>-.2); edge_=(m_[:,0]>x0-.14)&(m_[:,0]<x1+.14)&(m_[:,2]>z0-.14)&(m_[:,2]<z1+.14)&(m_[:,1]<y1+.05)&(m_[:,1]>-.2); cen=np.array([(x0+x1)/2,0,(z0+z1)/2]); inward=((nrm*(cen-m_)*np.array([1,0,1])).sum(1)>0)|(up<-.5)|(up>.9)&(m_[:,1]<.3)
gone=st('^(?:%s)'%L_['drop'])|inside|(edge_&inward&(m_[:,2]<-.005))
if 'only' in L_: gone|=~st('^(?:%s)'%L_['only'])
if LOT=='gas_go': gone|=st('^(Stockroom|Office|Locker|Counter|Aisle|Coffee|Cig|Beer|ATM|Drink|Desk|File|Monitor|Stool|Soda|Snack|Novelty|Nook|Lottery|Impulse|Pump(Controller|_LED)|Register|Roller|Pending|Spare|Restroom|Hiring|Tube|Ceiling|Floor|Tip_|Back_Cab|Brand_|Wall_Trim|Wall_N)')
keep=np.array([True]*len(N)); keepT=~gone&~GREEN
# the shop's panes: one sees through them, from both sides
gt=[];gn=[]
for a,b_,c0,c1,z in L_['glass']: q=np.array([[a,c0,z],[b_,c0,z],[b_,c1,z],[a,c1,z]],float); gt+=[q[[0,1,2]],q[[0,2,3]]]; gn+=[np.tile([0,0,1.],(3,1))]*2
GLASS=(np.array(gt),np.array(gn)); MORE=[]
if LOT=='gas_go':
    i_=np.where(st('Window_S|Door_Glass|Door_Frame')&(top<2)&~st('Window_S_[+-]1$|Glass'))[0]; keepT[i_[~(mid[i_,2]<-.06)]]=True
LT=np.load(os.path.join(os.getcwd(),'letters.npz')) if os.path.exists('letters.npz') else {}
def write(what,o,right,out,h,col,mid_=True):            # letters standing a little off a wall: o the middle of their foot
    if what not in LT: return
    t=LT[what]; w=np.ptp(t[...,0]); t=(t-np.array([t[...,0].min()+w/2 if mid_ else t[...,0].min(),0]))*h; right,out=np.array(right,float),np.array(out,float); t=np.array(o,float)+t[...,:1]*right+t[...,1:]*np.array([0,1.,0]); MORE.append((facing(t,out),srgb_to(col),'Letters_More',2))
if LOT=='gas_go':
    NV=(.11,.20,.42); write('gasgo',(-6.5,4.20,10.53),(1,0,0),(0,0,1),.42,(.95,.95,.92)); write('gasgo',(-17.13,4.20,6.),(0,0,1),(-1,0,0),.42,(.95,.95,.92)); write('gasgo',(4.13,4.20,6.),(0,0,-1),(1,0,0),.42,(.95,.95,.92)); write('carwash',(9.42,3.50,4.3),(0,0,1),(-1,0,0),.34,(.95,.95,.92))
if LOT=='bindery': CR=(.86,.80,.64); write('bindery',(0,3.965,.245),(1,0,0),(0,0,1),.24,CR); write('books',(0,3.845,.245),(1,0,0),(0,0,1),.062,CR)
if LOT=='pit_stop':                                        # the building's other parapets and its roof, and the wire fence along the alley with the dry field behind it
    def box_(x0,y0,z0,x1,y1,z1,col,k,n='Roof_More'):
        v=np.array([[x,y,z] for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)],float); c=np.array([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); q=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; f=np.array([v[list(j)] for a in q for j in ((a[0],a[1],a[2]),(a[0],a[2],a[3]))]); MORE.append((facing(f,f.mean(1)-c),srgb_to(col),n,k))
    ST=(.74,.65,.53); CAP=(.36,.35,.34)                      # (the back wall itself, with its door, is a thing one walks up to: things/pk.py; the walls stand just outside the room's own)
    def wall_(ax,at,s0,s1,y1,holes):                         # a wall across x (ax 0) or z (ax 2), 8 cm thick, with its openings
        cut=[s0]+[q for h in holes for q in h[:2]]+[s1]
        def b(a,c,y0,y2):
            if c-a>.01 and y2-y0>.01: box_(*((a,y0,at,c,y2,at+.08) if ax==0 else (at,y0,a,at+.08,y2,c)),ST,2,'Shell')
        for a,c in zip(cut[::2],cut[1::2]): b(a,c,0,y1)
        for a,c,y0,y2 in holes: b(a,c,0,y0); b(a,c,y2,y1)
    wall_(2,-5.70,-11.11,.20,3.7,[(-4.32,-2.78,.9,2.3),(-2.32,-.78,.9,2.3)]); wall_(2,5.62,-11.11,.20,3.7,[]); wall_(0,.12,-5.7,5.7,3.9,[(-4.16,-2.2,.85,2.35),(-1.,1.,0.,2.4),(2.2,4.16,.85,2.35)])
    for a in ((-5.75,3.7,-11.16,-5.5,3.74,.22),(5.5,3.7,-11.16,5.75,3.74,.22),(-5.75,3.9,.10,5.75,3.94,.24),(-5.75,3.7,-11.16,5.75,3.74,-10.9)): box_(*a,CAP,14)
    box_(-5.62,3.02,-10.95,5.62,3.10,.12,(.55,.53,.50),3); box_(-5.5,3.1,-11.0,5.5,3.7,-10.95,ST,2)
    box_(5.7,-.06,-11.4,8.02,.004,1.2,(.60,.57,.52),3,'Walk_More'); box_(-5.9,-.06,-12.25,5.72,.006,-11.10,(.60,.57,.52),3,'Walk_More')
    for x in np.arange(-6.,7.01,2.17): box_(x-.03,-.1,-21.73,x+.03,1.95,-21.67,(.55,.56,.57),14,'Wire_Posts')
    for y in (1.9,.06): box_(-6.,y-.02,-21.72,7.02,y+.02,-21.68,(.55,.56,.57),14,'Wire_Posts')
    w_=.075; t_=.0045; a_=np.arange(-6.-1.85,7.,w_); P_=[]
    for sg in (1,-1):
        for x in a_:
            x0_,x1_=(x,x+1.85) if sg>0 else (x+1.85,x); u0,u1=max(0,(-6.-x)/1.85),min(1,(7.-x)/1.85)
            if u1<=u0: continue
            f=lambda u: np.array([x+1.85*u,.06+1.84*(u if sg>0 else 1-u),-21.70]); A_,B_=f(u0),f(u1); d=(B_-A_)/np.linalg.norm(B_-A_); s_=np.array([-d[1],d[0],0])*t_/2; P_+=[[A_-s_,B_-s_,B_+s_],[A_-s_,B_+s_,A_+s_],[A_-s_,B_+s_,B_-s_],[A_-s_,A_+s_,B_+s_]]
    MORE.append((np.array(P_),srgb_to((.58,.59,.60)),'Wire_Mesh',8))
far_=np.array([-.02,-30.,0]); MORE+=[(far_+np.array([[[0,0,0],[.01,0,0],[0,.01,0]]]),np.array([.5,.5,.5]),'Nothing_Lit',k) for k in (11,15)]      # (the reckoning wants one lamp: it lies under the ground)
_t=np.concatenate([a for a,_,_,_ in MORE]); _c=np.concatenate([np.broadcast_to(np.asarray(q)[...,:3],(len(a),3)) for a,q,_,_ in MORE]); _n=np.concatenate([np.full(len(a),c,object) for a,_,c,_ in MORE]); _k=np.concatenate([np.full(len(a),k) for a,_,_,k in MORE])
CROWN,CNM,CCOL,CN=T[GREEN&~gone],nm[GREEN&~gone],s[GREEN&~gone],nrm[GREEN&~gone]
N=list(N)+sorted(set(_n)-set(N)); keep=np.r_[keep,np.ones(len(N)-len(keep),bool)]; W=np.r_[W,[N.index(x) for x in _n]]; T=np.concatenate([T,_t]); C=np.concatenate([C,_c]); nm=np.r_[nm,_n]; K=np.r_[K,_k]; keepT=np.r_[keepT,np.ones(len(_t),bool)]; nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; nrm=nrm/np.maximum(2*ar,1e-12)[:,None]; mid=T.mean(1)
PATH=np.array(L_['path'],float); off=way(PATH); YAW=0
LIFT=np.zeros(len(T)); q_=np.isin(K,(17,8))&np.array([bool(re.search('Paint|Marks|Wear',n)) for n in N])[W]; T[q_,:,1]+=.012                  # painted lines lie on the asphalt, not in it
def solids():
    ix=np.where(keepT&(ar>1e-9)&(np.abs(mid[:,0])<260)&(np.abs(mid[:,2])<260))[0]; big=np.where(keepT&(ar>1e-9)&~((np.abs(mid[:,0])<260)&(np.abs(mid[:,2])<260)))[0]; ix=np.r_[ix,big]; print(len(ix),'triangles of the set')
    def limit(m,I):
        d=off(m[:,[0,2]]); k=K[I]; ground=np.isin(k,(3,4,12,17,7))|(k==8)&(np.abs(nrm[I][:,1])>.9)&(m[:,1]<.3); wall=np.isin(k,(0,1,2,5,13,20)); return np.where(ground,np.where(d<7,.24,np.where(d<14,.42,np.where(d<30,1.,np.where(d<60,3.,20.)))),np.where(wall,np.where(d<8,.42,np.where(d<20,.9,np.where(d<45,3.,20.))),np.where(d<24,1.2,20.)))
    P,I=refine(T[ix],ix,limit,1900000); k=K[I]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(n,axis=1); n/=np.maximum(a,1e-12)[:,None]; u,v=frame(n); UV=np.stack([(P*u[:,None]).sum(-1),(P*v[:,None]).sum(-1)],-1)
    p,nn,uv,kk,col,own,f=weld(P,n,a,k,C[I],UV,W[I]); np.savez('solid.npz',P=p.astype(np.float32),N=nn.astype(np.float32),UV=uv.astype(np.float32),K=kk.astype(np.uint8),C=col.astype(np.float32),F=f.astype(np.int32),I=own,FN=W[I]); print('solid',len(p),'corners',len(f),'triangles',{int(q):int((kk==q).sum()) for q in np.unique(kk)})
if __name__=='__main__': solids()
