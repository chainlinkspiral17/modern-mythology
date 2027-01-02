"""python put_on.py NAME [--spec JSON] --out FILE"""
from where import *
import sys,json,argparse,tidy; from fit import *
MORE={'sex':1.,'age':.5,'muscle':.55,'weight':.5,'thick':.25,'long':0.,'length':.1055,'shirt':False,'watch':None}
def who(hem,pit,cloth,skin,bare=None,puff=None,joint=.070,pad=1,close=0.,folds=0.,bias=-10,tip=None,tipfrom=.085,**more): return dict(joint=joint,pad=pad,sleeve=dict(pit=pit,style=dict(hem=hem,tip=tip,tipfrom=tipfrom,cloth=cloth,skin=skin,close=close,folds=folds,bias=bias,puff=puff,**(dict(bare=True,wrist=bare) if bare else {}))),**more)
WOMAN=dict(sex=0,age=.35,muscle=.4,weight=.4,thick=0.,long=.35,length=.098); WHITE=(93,0,2)
WHO={'elicia':who(.236,(.155,1.396),(36,-1,-9),(65,14,17),stain=[(lambda c:(np.abs(c[:,0])>.085)&(c[:,1]>1.40)&(c[:,1]<1.56),None,0)],recloth=[(lambda c:(np.abs(c[:,0])>.085)&(c[:,1]>1.34)&(c[:,1]<1.60)&(np.abs(c[:,0])<.30),(36,-3,-11))],**WOMAN),
'nicola':who(.212,(.138,1.392),(19,37,3),(76,15,15),fore=.1240,tip=(93,1,1),hole={'_l':(0,.040,.198),'_r':(0,.02,.19)},joint=.055,pad=0,**WOMAN),
'dante_dambrosio':who(.050,(.188,1.385),WHITE,(53,14,11),bare=.243,side=(8,0,2),vest=.018,joint=.060,pad=0,age=.85,muscle=.55,weight=.45,thick=.2),
'sammy':who(-.028,(.166,1.374),(96,0,0),(61,18,16),bare=.243,side=(8,0,0),vest=.018,joint=.060,pad=0,age=.9,muscle=.45,weight=.45,thick=.15),
'gloria_reyes':who(.018,(.150,1.392),(90,-1,5),(64,15,20),bare=.232,joint=.058,pad=0,hole={'_l':(.185,.01,.268),'_r':(.0,0,.238)},knit=((.0,1.09,-.30),(.24,1.42,.02)),swap=('_l','_r',(.169,1.392),(0,0,-.026)),fresh=.034,strap=[dict(path=[(.118,1.425,.020),(.136,1.397,.004),(.158,1.370,-.001),(.168,1.345,-.002),(.169,1.320,-.001),(.165,1.295,.000),(.162,1.270,.001),(.160,1.245,.001),(.159,1.220,.001),(.161,1.195,.001),(.160,1.165,.001),(.161,1.135,.001),(.163,1.112,.002)],wide=.038,colour=(166,184,192),off=.0050,grain=.05,stitch=.86,drop=[((.150,1.148,-.016),(.195,1.192,.017)),((.110,1.092,-.170),(.21,1.145,.03),30),((-.21,1.092,-.170),(-.110,1.145,.03),30)]),dict(path=[(.163,1.137,.006),(0.175, 1.137, -0.021), (0.183, 1.138, -0.059), (0.18, 1.138, -0.104), (0.14, 1.14, -0.167), (0.077, 1.146, -0.191), (0.014, 1.151, -0.205)],wide=.040,colour=(212,221,223),off=.0025,grain=.03,stitch=.88),dict(path=[(-0.171, 1.137, -0.021), (-0.177, 1.138, -0.057), (-0.169, 1.138, -0.097), (-0.125, 1.14, -0.149), (-0.073, 1.146, -0.199), (-0.015, 1.151, -0.217)],wide=.040,colour=(212,221,223),off=.0025,grain=.03,stitch=.88)],**{**WOMAN,'muscle':.5}),
'van_man_b':who(-.055,(.150,1.440),(18,2,-11),(63,16,19),patch=[(lambda c:(np.abs(c[:,0])>.11)&(c[:,1]>1.19)&(c[:,1]<1.29)&(c[:,2]<-.07),(0,.085,0))],glue=lambda p:(np.abs(p[:,0])>.09)&(np.abs(p[:,0])<.23)&(p[:,1]>1.10)&(p[:,1]<1.29)&(p[:,2]<-.07),bare=.262,bias=-28,collar=dict(front=(.024,1.547),back=(-.136,1.603),half=.070,open=.20,colour=(18,2,-11),skincolour=(63,18,24)),odd=True,joint=.058,pad=0,muscle=.6,weight=.55,thick=.25),
'hector':who(.121,(.188,1.375),[(88,0,4),(74,3,9),(62,4,11)],(50,20,15),side=[(88,0,4),(76,2,8)],bare=.250,joint=.060,pad=0,muscle=.6,weight=.55,thick=.2),
'antonio':who(.246,(.185,1.360),(91,0,5),(49,16,15),side=(88,0,5),elbow=.290,joint=.062,pad=0,muscle=.55,weight=.6,thick=.25,age=.7),
'jimmy_daigle':who(-.025,(.215,1.385),(85,1,-15),(70,24,22),swap=('_r','_l',(.215,1.385)),bare=.250,joint=.058,pad=0,muscle=.6,weight=.6,thick=.25),
'aunt_terry':who(.212,(.17,1.385),(39,0,0),(71,16,18),fore=.1235,swap=('_r','_l',(.17,1.385)),joint=.055,pad=0,**{**WOMAN,'age':.7}),
'guest_karras':who(.245,(.200,1.400),(59,26,-25),(54,15,13),front=[dict(at=(.135,1.42),r=.12),dict(at=(.150,.050),r=.085,top=True,arm=.45,like=(59,26,-25))],swapside=('_l',.13,.55,1.36),hole={'_l':(0,0,.19,1),'_r':(0,0,.19,1)},stain=[(lambda c:(c[:,0]>.085)&(c[:,1]>1.12)&(c[:,1]<1.50)&(c[:,2]>-.03),(59,26,-25),-17),(lambda c:(c[:,0]>.07)&(c[:,1]>1.45)&(c[:,1]<1.62),(59,26,-25),-17)],recloth=[(lambda c:(c[:,0]>.072)&(c[:,1]>1.10)&(c[:,1]<1.60)&(c[:,0]<.30),(57,26,-25))],swap=('_l','_r',(.200,1.400)),joint=.060,pad=0,**{**WOMAN,'age':.6}),
'guest_phone':who(.262,(.185,1.400),(13,2,-14),(68,14,15),strap=dict(loose=[((-.26,1.05,-.27),(-.15,1.14,.02))],drop=[((-.24,1.12,-.25),(-.150,1.290,-.196))],path=[(-.178,1.300,-.212),(-.190,1.22,-.19),(-.212,1.14,-.13),(-.222,1.075,-.10)],wide=.036,colour=(34,22,20)),unbend=('_l','_r'),joint=.066,close=.6,folds=.7,shirt=True,linen=(222,190,160),age=.65,muscle=.5,weight=.5,thick=.25),
'guest_suit':who(.262,(.148,1.402),(40,0,0),(71,14,18),close=.6,folds=.7,**{**WOMAN,'age':.6}),
'john_frank':who(.212,(.165,1.388),(95,0,1),(62,18,15),bias=-40,recloth=[(lambda c:(c[:,1]>.80)&(c[:,1]<1.103)&(c[:,2]<-.02)&(np.abs(c[:,0])<.19),(7,0,0))],deepen=[(lambda c:(c[:,1]>1.10)&(c[:,1]<1.50),0.)],creases=[(lambda c:(c[:,1]>1.06)&(c[:,1]<1.56),26.)],shirt='own',linen=(238,241,243),close=.7,folds=.8,joint=.062,pad=0,age=.4,muscle=.5,weight=.4,thick=.2),
'maya_daigle_age7':who(-.118,(.120,1.360),(93,0,2),(55,20,24),bare=.240,joint=.055,pad=0,puff=(.024,.12),bias=-40,**{**WOMAN,'age':.1}),
'dickens_dean':who(.232,(.182,1.398),(15,0,0),(62,16,18),front=[dict(at=(.036,1.195),r=.135,edge=[(-.018,1.275),(-.017,1.20),(-.015,1.09)],button=(-.030,1.215))],close=.85,folds=1.,shirt=True,age=.8,muscle=.5,weight=.6,thick=.3),
'philip':who(.055,(.215,1.385),(42,-3,3),(29,12,16),hole={'_l':(.01,0,.255),'_r':(.01,0,.255)},bare=.245,joint=.062,pad=0,age=.5,muscle=.65,weight=.5,thick=.3),
'mackenzie':who(.222,(.165,1.392),(30,5,-10),(77,17,21),fore=.1230,tip=(46,-15,7),tipfrom=.125,bracelet='l',joint=.056,pad=0,**{**WOMAN,'muscle':.45}),
'claire_moyer':who(.196,(.166,1.385),(46,-12,18),(70,18,24),fore=.1230,joint=.056,unbend=('_l','_r'),pad=0,folds=.5,**{**WOMAN,'muscle':.45}),
'bianca_miller':who(.226,(.184,1.358),(26,-15,13),(68,15,19),tone=(70,16,20),fore=.1230,joint=.056,pad=0,folds=.5,**{**WOMAN,'age':.5}),
'thomas_ackerly':who(.262,(.185,1.420),(19,1,-11),(63,20,20),legs=(.74,.86,.078,.080),joint=.060,close=.6,folds=.7,age=.5,muscle=.55,weight=.5,thick=.2),
'jim_henderson':who(-.085,(.172,1.398),(95,1,1),(65,20,19),press=(1,.78,.965,.085,-.005),patchz=(-.035,.045),patchy=(.862,.962),crumbs=True,trim=lambda c:((c[:,0]>.2005)&(c[:,1]>.945)&(c[:,1]<1.045)&(np.abs(c[:,2])<.065))|((c[:,0]>.193)&(c[:,1]>.822)&(c[:,1]<.862)&(c[:,2]>.035)),bare=.245,joint=.058,pad=0,age=.7,muscle=.5,weight=.45,thick=.2),
'kwik_customer':who(-.055,(.150,1.445),(75,-7,-16),(63,16,19),patch=[(lambda c:(np.abs(c[:,0])>.11)&(c[:,1]>1.19)&(c[:,1]<1.29)&(c[:,2]<-.07),(0,.085,0))],bare=.262,bias=-28,odd=True,joint=.058,pad=0,age=.9,muscle=.5,weight=.55,thick=.2),
'van_man_a':who(-.055,(.150,1.445),(18,2,-11),(63,16,19),nape=1.650,patch=[(lambda c:(np.abs(c[:,0])>.11)&(c[:,1]>1.19)&(c[:,1]<1.29)&(c[:,2]<-.07),(0,.085,0))],glue=lambda p:(np.abs(p[:,0])>.09)&(np.abs(p[:,0])<.23)&(p[:,1]>1.10)&(p[:,1]<1.29)&(p[:,2]<-.07),bare=.262,bias=-28,collar=dict(front=(.024,1.547),back=(-.136,1.603),half=.070,open=.20,colour=(18,2,-11),skincolour=(63,18,24)),odd=True,joint=.058,pad=0,muscle=.6,weight=.55,thick=.25),
'rick_comics':who(.236,(.190,1.392),(34,-5,-6),(62,20,20),joint=.060,close=.5,folds=.6,age=.8,muscle=.55,weight=.5,thick=.25),
'ben_kowalski':who(.263,(.196,1.415),(26,0,4),(67,18,21),joint=.060,close=.5,folds=.6,age=.3,muscle=.6,weight=.5,thick=.25),
'chief_miller':who(-.060,(.222,1.400),[(35,3,-3),(22,2,-18),(52,0,-14),(74,3,3),(56,8,14)],(60,20,20),side=[(35,3,-3),(22,2,-18),(52,0,-14),(74,3,3),(56,8,14)],plaid=True,hole={'_l':(0,0,.190,1),'_r':(0,0,.190,1)},tone=(62,19,20),bare=.245,bias=-35,joint=.060,pad=0,age=.7,muscle=.65,weight=.65,thick=.4),
'skip_donnelly':who(-.080,(.165,1.400),(36,49,20),(78,16,23),side=(61,-3,1),half=(.075,1.065,1.66,lambda c:(c[:,0]<-.01)&(c[:,0]>-.14)&(c[:,1]>1.440)&(c[:,1]<1.545)&(c[:,2]>0),lambda q:np.c_[-.045+(q[:,0]+.07)*.3,q[:,1]-.16,q[:,2]]),hole={'_l':(0,0,.20,1),'_r':(0,0,.20,1)},even=(lambda p:np.clip((p[:,1]-1.15)/.06,0,1)*np.clip((.135-np.abs(p[:,0]))/.03,0,1)*np.clip((-.03-p[:,2])/.03,0,1),.045),bare=.240,swap=('_r','_l',(.165,1.400)),joint=.058,pad=0,age=.4,muscle=.5,weight=.45,thick=.2),
'jen_kwik':who(-.155,(.190,1.380),(41,63,37),(77,17,23),bare=.235,fresh=.060,joint=.055,pad=0,**{**WOMAN,'muscle':.45,'weight':.5}),
'linda_caldwell':who(.245,(.190,1.368),(28,23,9),(68,24,21),fore=.1230,joint=.055,close=.4,folds=.6,**{**WOMAN,'age':.85}),
'jesse_henderson':who(-.118,(.165,1.362),(42,49,15),(64,16,13),bare=.240,joint=.056,pad=0,age=.1,muscle=.4,weight=.35,thick=.1),
'maya_daigle':who(.108,(.152,1.376),(6,0,0),(72,18,22),swap=('_l','_r',(.152,1.376)),soft=(.90,1.16,.05),stump=(1.09,1.22,.13),bare=.235,fresh=.060,odd=True,joint=.055,pad=0,**{**WOMAN,'age':.15}),
'sam_miller_work':who(-.170,(.150,1.376),[(62,19,-12),(64,25,-12),(55,-6,-27),(56,-8,-33),(50,-4,-28)],(73,19,25),bare=.235,fresh=.060,joint=.055,pad=0,**{**WOMAN,'age':.15}),
'sam_miller_night':who(-.150,(.145,1.366),(74,0,5),(73,19,25),bare=.235,joint=.055,pad=0,**{**WOMAN,'age':.15}),
'hal_bindery':who(-.105,(.235,1.385),[(33,-2,-22),(48,-10,10),(80,4,26),(58,40,36),(25,0,-16),(62,8,20)],(62,19,22),recloth=[(lambda c:(c[:,2]>.10)&(((np.abs(np.abs(c[:,0])-.097)<.032)&(np.abs(c[:,1]-.987)<.009))|((np.abs(np.abs(c[:,0])-.058)<.007)&(c[:,1]>.880)&(c[:,1]<1.035))),(8,0,-2))],plaid=13,patch=[(lambda c:(c[:,0]>.17)&(c[:,1]>.892)&(c[:,1]<1.085)&(c[:,2]>-.20)&(c[:,2]<.065),(lambda Q:np.c_[np.sign(Q[:,0])*np.clip(.055+(Q[:,2]+.20)*.85,.02,.30),Q[:,1],np.full(len(Q),-.36)])),(lambda c:(c[:,0]<-.17)&(c[:,1]>.892)&(c[:,1]<1.115)&(c[:,2]>-.235)&(c[:,2]<.065),(lambda Q:np.c_[np.sign(Q[:,0])*np.clip(.055+(Q[:,2]+.20)*.85,.02,.30),Q[:,1],np.full(len(Q),-.36)]))],side=[(33,-2,-22),(48,-10,10),(80,4,26),(58,40,36),(25,0,-16)],hole={'_l':(0,0,.190,1),'_r':(0,0,.190,1)},bare=.236,joint=.060,pad=0,age=.85,muscle=.5,weight=.8,thick=.5),
'floral_woman':who(.216,(.165,1.420),(33,-4,8),(79,13,20),fore=.1300,tip=(86,3,12),tipfrom=.046,watch='l',hole={'_l':(0,0,.27),'_r':(0,0,.19)},joint=.055,pad=0,close=.3,folds=.5,**{**WOMAN,'age':.95},trim=lambda c:(c[:,0]<-.178)&(c[:,0]>-.27)&(c[:,1]>1.160)&(c[:,1]<1.248)&(c[:,2]<.04)),
'graciela_ramos':dict(flank=False,arms=dict(hem=.0,skin=(66,13,20)),stain=[(lambda c:(np.abs(c[:,0])>.17)&(c[:,1]>1.06)&(c[:,1]<1.19)&(c[:,2]>.045),(84,2,14),-13)],arm=.262,bracelet='r',joint=.055,pad=0,**{**WOMAN,'age':.9,'weight':.55}),
'quentin_paul':dict(joint=.068,neck=(.115,1.47,1.69),sleeve=dict(pit=(.174,1.386)),sex=1,age=.55,muscle=.55,weight=.55,thick=.3,shirt=True,watch='l')}
def ring(ph,r,n=48):
    """a smooth outline from scattered points: the outermost in each direction, then only its slow part"""
    a=np.linspace(-np.pi,np.pi,n,endpoint=False); o=np.array([np.percentile(r[np.abs(np.angle(np.exp(1j*(ph-x))))<.35],85) if (np.abs(np.angle(np.exp(1j*(ph-x))))<.35).sum()>3 else np.nan for x in a]); o[np.isnan(o)]=np.nanmedian(o); f=np.fft.rfft(o); f[4:]=0; o=np.fft.irfft(f,n); return lambda p:np.interp(np.mod(p+np.pi,2*np.pi)-np.pi,np.r_[a,np.pi],np.r_[o,o[0]])
def tube(rows,uv,wt,flip):
    """rings of points to a surface"""
    n=len(rows[0]); V=np.concatenate(rows); F=[]
    for i in range(len(rows)-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n; c,d=a+n,b+n; F+=[[a,b,d],[a,d,c]]
    F=np.array(F); return V,F[:,::-1] if flip else F
def smooth_normals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
K_=lambda b:b.tall/1.9
def nearer(c,s_,bias=0):
    """is a colour (Lab) this cloth's rather than that skin's"""
    c=np.atleast_2d(np.array(c,float)); s_=np.array(s_,float); return lambda L:np.min([np.linalg.norm(L-x,axis=1) for x in c],0)<np.linalg.norm(L-s_,axis=1)+bias
def go(path,spec,out,say=print):
    b=Body(path); g=b.g
    if spec.get('unbend'): import sleeve; sleeve.unbend(b,spec['unbend'],say=say)
    if spec.get('elbow'): import sleeve; sleeve.elbows(b,spec['elbow'],say=say)
    if spec.get('swapside'): import sleeve; sleeve.swap_side(b,*spec['swapside'],say=say)
    if spec.get('swap'): import sleeve; sleeve.swap_arm(b,*spec['swap'],half=spec.get('half'),say=say)
    from scipy.spatial import cKDTree
    if spec.get('glue'):      # cloth on the hip that a hanging hand had taken for its own: it stays with the hip
        ar_=sb.arm_bones(b.g,'_l')+sb.arm_bones(b.g,'_r'); w_=b.W[:,ar_].sum(1); r_=spec['glue'](b.P/K_(b))&(b.kind!=sb.HAIR); m_=np.where(r_&(w_>.001)&(w_<.6))[0]; o_=np.where(r_&(w_<=.001))[0]
        if len(m_) and len(o_): q_=cKDTree(b.P[o_]).query(b.P[m_],k=12); v_=1/(q_[0]+.002); b.W[m_]=(b.W[o_][q_[1]]*v_[...,None]).sum(1)/v_.sum(1)[:,None]
        say('glued to the hip:',len(m_),'points')
    if spec.get('legs'):      # below the crotch a trouser leg is the leg's alone: what still hangs on the hips stays behind as a strand when it bends
        y_=b.P[:,1]/K_(b); lg=[i for n_,i in b.g.id.items() if i<b.W.shape[1] and (n_.startswith(('thigh','shin','kne')))]; h_=[b.g.id[n_] for n_ in('hips','spine','root') if n_ in b.g.id]; on=b.W[:,lg].sum(1)>.5; keep_=np.clip((y_-spec['legs'][0])/(spec['legs'][1]-spec['legs'][0]),0,1); keep_=np.where(on,keep_*keep_*(3-2*keep_),1.)
        if len(spec['legs'])>2:      # one foot before the other: where the legs part is not the middle of the body (so far out at the floor, so much less a metre up)
            md=spec['legs'][2]-spec['legs'][3]*y_; x_=b.P[:,0]/K_(b); nx=0
            for s1,s2,z_ in(('_r','_l',x_>md),('_l','_r',x_<md)):
                for n_,i in list(b.g.id.items()):
                    if i<b.W.shape[1] and n_.startswith(('thigh','shin','kne','foot','toe','ball')) and n_.endswith(s1) and n_[:-2]+s2 in b.g.id: j=b.g.id[n_[:-2]+s2]; t_=np.where(z_&(on|(y_<.3))&(y_<.84),b.W[:,i],0.)*np.clip((.84-y_)/.10,0,1); nx+=int((t_>.5).sum()); b.W[:,j]+=t_; b.W[:,i]-=t_
            say('given back to the other leg:',nx)
        b.W[:,h_]*=keep_[:,None]; L_s=[i for i in lg if [n_ for n_,j_ in b.g.id.items() if j_==i][0].endswith('_l')]; R_s=[i for i in lg if i not in L_s]; l_,rr=b.W[:,L_s].sum(1),b.W[:,R_s].sum(1)
        for S_,o__ in((L_s,l_<rr),(R_s,rr<=l_)): z_=on&o__; b.W[np.ix_(z_,S_)]*=keep_[z_][:,None]
        b.W/=np.maximum(b.W.sum(1,keepdims=True),1e-9); say('legs of their own:',int((on&(keep_<1)).sum()),'points')
    if spec.get('soft'):      # where the hips hand over to the thigh within a finger's breadth, a loose hem springs out as a scrap when the leg bends: the hand-over is spread (from, to, how wide)
        y_=b.P[:,1]/K_(b); y0,y1,r_=spec['soft']; tb=[i for n_,i in b.g.id.items() if i<b.W.shape[1] and n_.startswith(('thigh','hips','spine'))]; z_=np.where((y_>y0-.08)&(y_<y1+.08)&(b.W[:,tb].sum(1)>.98))[0]; Q_=b.P[z_]/K_(b); W_=b.W[np.ix_(z_,tb)]
        u_,iv=np.unique(np.round(Q_,2),axis=0,return_inverse=True); iv=np.ravel(iv); ct=np.bincount(iv)[:,None]; C_=np.stack([np.bincount(iv,Q_[:,j]) for j in range(3)],1)/ct; M_=np.stack([np.bincount(iv,W_[:,j]) for j in range(W_.shape[1])],1)/ct
        q_=cKDTree(C_).query(Q_,k=60); v_=np.exp(-(q_[0]/r_)**2); new=(M_[q_[1]]*v_[...,None]).sum(1)/v_.sum(1)[:,None]; f_=np.clip(np.minimum(y_[z_]-y0,y1-y_[z_])/.04,0,1)[:,None]; b.W[np.ix_(z_,tb)]=W_*(1-f_)+new*f_; b.W/=np.maximum(b.W.sum(1,keepdims=True),1e-9); say('thigh and hips spread:',len(z_),'points')
    if spec.get('even'):      # the two halves of a back share one set of pulls: where, how wide, how far the edge of it fades
        fn_,r_=spec['even']; Q_=b.P/K_(b); f_=np.asarray(fn_(Q_),float); z_=np.where((f_>0)&(b.kind!=sb.HAIR)&(b.kind!=sb.SKIN))[0]; u_,iv=np.unique(np.round(Q_[z_],2),axis=0,return_inverse=True); iv=np.ravel(iv); ct=np.bincount(iv)[:,None]; C_=np.stack([np.bincount(iv,Q_[z_][:,j]) for j in range(3)],1)/ct; M_=np.stack([np.bincount(iv,b.W[z_,j]) for j in range(b.W.shape[1])],1)/ct
        q_=cKDTree(C_).query(Q_[z_],k=min(80,len(C_))); v_=np.exp(-(q_[0]/r_)**2); new=(M_[q_[1]]*v_[...,None]).sum(1)/v_.sum(1)[:,None]; b.W[z_]=b.W[z_]*(1-f_[z_][:,None])+new*f_[z_][:,None]; b.W/=np.maximum(b.W.sum(1,keepdims=True),1e-9); say('back pulled evenly:',len(z_),'points')
    nb=[]; parts=[]; rep={}
    sides=spec.get('sides',['_l','_r']); skins=[]
    # ── where the arm turns: a real shoulder joint is some 5 cm under the bone on top, 7 with a coat's padding. Lower than that, an arm that goes out to the side hangs from the armpit ──
    if spec.get('joint'):
        N_=g.J['nodes']; par={N_[c]['name']:n_['name'] for n_ in N_ for c in n_.get('children',[])}
        for side in sides:
            S_=g.at[g.id['arm'+side]].copy(); q_=next((z for z in((np.abs(b.P[:,0]-S_[0])<r_)&(np.abs(b.P[:,2]-S_[2])<4*r_)&(b.P[:,1]>S_[1])&(b.kind!=sb.HAIR)&(b.P[:,1]<S_[1]+.16*b.tall/1.9) for r_ in(.008,.015,.03,.06)) if z.sum()>3),None) ; low_=q_ is None; q_=(np.abs(b.P[:,0]-S_[0])<.015)&(np.abs(b.P[:,2]-S_[2])<.05)&(b.kind!=sb.HAIR)&(b.P[:,1]>S_[1]-.10)&(b.P[:,1]<S_[1]+.01) if low_ else q_; up_=b.P[q_][:,1].max()-S_[1]-spec['joint']*b.tall/1.9; up_=up_ if low_ else max(up_,0); at_=S_+[0,up_,0]; mv=[n_+side for n_ in('arm','delt','deltb','arma','armb') if n_+side in g.id]
            old={k_:g.at[g.id[k_]].copy() for k_ in par if par[k_] in mv and k_ not in mv}; g.bones({**{k_:(par[k_],at_) for k_ in mv},**{k_:(par[k_],v_) for k_,v_ in old.items()}}); say(side,'shoulder joint %.0f mm higher'%(up_*1e3))
    joints={}
    # ── the top of the shoulder gives evenly from the neck to the sleeve, the same left and right: a pad that hinges at one line makes a ledge ──
    if spec.get('joint'):
        k_=b.tall/1.9; sm_=lambda a_,b_,x_:(lambda t_:t_*t_*(3-2*t_))(np.clip((x_-a_)/(b_-a_),0,1))
        for side in sides:
            x_=b.P[:,0]*(1 if side=='_l' else -1)/k_; y_=b.P[:,1]/k_; I=[g.id['chest'],g.id['clav'+side],g.id['delt'+side],g.id['deltb'+side]]; has=b.W[:,I].sum(1); by=sm_(1.44,1.53,y_)*sm_(.07,.10,x_)*(has>.5)
            dl=.80*sm_(.135,.222,x_); db=.22*dl; c=np.maximum(sm_(.075,.20,x_)-dl,0); T=np.c_[1-c-dl,c,dl-db,db]*has[:,None]; b.W[:,I]=b.W[:,I]*(1-by[:,None])+T*by[:,None]
            # and the pad's end is rounded off: what is a square corner on a hanging arm is a hard step on a raised one
            t_=np.clip((x_-.145)/.085,0,1.15); on_=sm_(1.47,1.565,y_)*(has>.3); pd=.021*spec.get('pad',1); b.P[:,1]-=pd*k_*t_**2*on_; b.N[:,0]+=(1 if side=='_l' else -1)*(pd/.085*2*t_*on_)*b.N[:,1]; b.N/=np.maximum(np.linalg.norm(b.N,axis=1,keepdims=True),1e-9)
    if spec.get('stain'):                      # blotches another thing's paint left on a coat: (what of it, its colour, how far off counts)
        for f_,col_,far_ in spec['stain']: c_=b.P[b.F].mean(1)/K_(b); tidy.specks(b,f_(c_),np.array(col_),say,far_)
    for f_,v_ in spec.get('patch',[]):      # what a hand that lay on the clothes left in their paint: the same cloth from a little way off
        c_=b.P[b.F].mean(1)/K_(b); a_=b.W[:,sb.arm_bones(b.g,'_l')+sb.arm_bones(b.g,'_r')].sum(1)[b.F].max(1)<.5; f1=f_(c_)&a_; tidy.over(b,f1,a_&~f1&(c_[:,1]>.6),lambda Q,v_=v_:v_(Q/K_(b))*K_(b) if callable(v_) else Q+np.array(v_)*K_(b),say,fine=40)
    for f_,col_ in spec.get('recloth',[]): tidy.recloth(b,f_(b.P[b.F].mean(1)/K_(b)),col_,say)
    for f_,g_ in spec.get('deepen',[]): tidy.deepen(b,f_(b.P[b.F].mean(1)/K_(b)),g_,say=say)
    for f_,g_ in spec.get('creases',[]): tidy.creases(b,f_(b.P[b.F].mean(1)/K_(b)),g_,say=say)
    if spec.get('neck'): import crisp; crisp.neck(b,spec['neck'],say)
    L_=lab(b.col)
    for side in sides:
        m=measure(b,side); s=rep[side]=dict(m=m); t=m['t']; A=basis(m['d'],side); rel=b.P-m['e']; x,z=rel@A[:,0],rel@A[:,2]; r=np.hypot(x,z); ph=np.arctan2(z,x); s.update(A=A,r=r,ph=ph)
        far=m['on']&(t>m['L']+.05)&(r<.1); ref=np.median(L_[far],0); s['skinlab']=ref; k=far&(np.linalg.norm(L_-ref,axis=1)<22); skins.append(b.col[k])
        cl=np.median(L_[m['on']&(t>.5*m['L'])&(t<.72*m['L'])],0); s['cloth']=cl
        like=np.linalg.norm(L_-cl,axis=1)<20; out_=m['on']&like&(t>.6*m['L'])&(t<1.3*m['L']); R0=np.percentile(r[out_],80); hemk=out_&(r>.7*R0)
        te=np.array([np.percentile(t[hemk&(np.abs(np.angle(np.exp(1j*(ph-a))))<.4)],97) for a in np.linspace(-np.pi,np.pi,12,endpoint=False) if (hemk&(np.abs(np.angle(np.exp(1j*(ph-a))))<.4)).sum()>3]); s['hem']=float(np.percentile(te,30)); say(side,'sleeve ends at %.3f'%s['hem'],te.round(3),'skin',ref.round(0),'cloth',cl.round(0))
    tone=np.percentile(np.concatenate(skins),62,axis=0)
    if spec.get('tone'): tone=sb.lab2bgr(spec['tone']) if hasattr(sb,'lab2bgr') else cv2.cvtColor(np.array([[spec['tone']]],'f'),cv2.COLOR_LAB2BGR)[0,0]*255.
    say('skin',tone[::-1].round(0))
    hl=spec['length']*b.tall; names=list(g.names)
    # ── what the old hands left on the clothes ──
    st=(spec.get('sleeve') or {}).get('style'); K=b.tall/1.9
    if spec.get('arm'):      # a bare arm under a shawl or a wide short sleeve: it keeps its own elbow, and the new hand begins above the wrist. arm: how far from elbow to wrist
        for s_ in sides: rep[s_]['hem']=(spec['arm']-.066)*K
    if st and not st.get('asis'): import sleeve; q_=spec['sleeve']['pit']; spec['sleeve']['pit']=sleeve.pits(b,{s_:v_[1] for s_,v_ in q_.items()} if isinstance(q_,dict) else q_[1],say)
    def pit_(side): q=spec['sleeve']['pit']; q=q if not isinstance(q,dict) else q[side]; return q[0]*K*(1 if side=='_l' else -1),q[1]*K
    bad=np.zeros(len(b.P),bool); armall=np.zeros(len(b.P),bool); ax_=np.zeros((len(b.P),3)); ax_[:]=(0,-1,0)
    for side in sides:
        s=rep[side]; m=s['m']; t=m['t']; armall|=m['on']; near=m['on']&(t>s['hem']-.09)&(t<s['hem']+.01)&(not st); bad|=near&(np.linalg.norm(L_-s['cloth'],axis=1)>14); ax_[m['on']]=m['d']
        o=m['e']+m['d']*(s['hem']+.07); close=~m['on']&(np.linalg.norm(b.P-o,axis=1)<.20)&(b.P[:,1]<1.25); bad|=close&(np.linalg.norm(L_-s['skinlab'],axis=1)<np.linalg.norm(L_-s['cloth'],axis=1)+6)&(np.linalg.norm(L_-s['cloth'],axis=1)>16)
    if st or spec.get('arm'): bad[:]=False
    nb_=bad[b.F].any(1); g1=np.zeros(len(b.P),bool); g1[b.F[nb_]]=True; bt=g1[b.F].sum(1)>=2; clo=np.zeros(len(b.P),bool)
    for side in sides: clo|=np.linalg.norm(L_-rep[side]['cloth'],axis=1)<16
    sr=clo[b.F].all(1)&~bt&(b.P[b.F[:,0],1]>.45)&(b.P[b.F[:,0],1]<1.4); say('spots of old hand on the clothes:',int(bad.sum()))
    if bt.any():
        arm_c=b.P[armall]; from scipy.spatial import cKDTree; ta=cKDTree(b.P); tidy.over(b,bt,sr,lambda Q:Q-ax_[ta.query(Q)[1]]*.05,say)
    if spec.get('sleeve') and not st:
        c_=b.P[b.F].mean(1)/(b.tall/1.9); dark=np.median(b.col[(np.abs(b.P[:,0])>.13)&(b.P[:,1]>1.05)&(b.P[:,1]<1.35)],0); tidy.specks(b,(np.abs(c_[:,0])>np.where(c_[:,1]>1.29,.142,.11))&(c_[:,1]>.88)&(c_[:,1]<1.50),dark,say)
    # ── where the wrists are: both arms as long as each other ──
    hem=np.array([rep[s_]['hem'] for s_ in sides]); w=hem.max()+(.022 if spec['shirt'] else .004); w=max(w,spec.get('fore',0)*b.tall) if not(st and st.get('bare')) else st['wrist']*b.tall/1.9; w=spec['arm']*K if spec.get('arm') else w
    for side in sides: rep[side]['wrist']=w
    say('forearm %.3f, hand %.3f'%(w,hl))
    mix=hm.person(*[spec[k] for k in('sex','age','muscle','weight','thick','long')]); H0,G0=hm.hand(mix,hl); S=hm.S1; HV=S@H0; HW=rig.halves(rig.weights(S)); HN=paint.normals(HV,hm.F1); T=(hm.ST1@paint.TX)/[1280,1024]; T=np.c_[T[:,0],1-T[:,1]]
    new={}; 
    for side in sides:
        s=rep[side]; A=s['A']; m=s['m']; o=m['e']+m['d']*s['wrist']; s['o']=o; W_=lambda p:o+np.asarray(p)@A.T; r_=rig.Rig(G0); J=r_.P; fo='fore'+side
        new['hand'+side]=('fore'+side,o); new['twist'+side]=('fore'+side,m['e']+m['d']*.5*w)
        for n_,u in(('forea',.25),('twista',.78)): 
            if n_+side in g.id: new[n_+side]=('fore'+side,m['e']+m['d']*u*w)
        new['wri'+side]=('hand'+side,o)
        mid=J['middle']; new['fing1'+side]=('hand'+side,W_([0,mid[0][1],0])); new['fing2'+side]=('fing1'+side,W_([0,mid[1][1]*1.02,0])); new['thumb'+side]=('hand'+side,W_(J['thumb'][0]))
        for k_,p in r_.me.items(): new['me_'+k_+side]=('hand'+side,W_(p))
        for f in ALL:
            up=('me_'+f if f in r_.me else 'hand')+side
            for i in range(4): new['fi_%s%d%s'%(f,i+1,side)]=(up,W_(J[f][i])); up='fi_%s%d%s'%(f,i+1,side)
            for i in range(3): new['kn_%s%d%s'%(f,i+1,side)]=(('fi_%s%d'%(f,i) if i else ('me_'+f if f in r_.me else 'hand'))+side,W_(J[f][i]))
    N_=g.J['nodes']; par={N_[c]['name']:n_['name'] for n_ in N_ for c in n_.get('children',[])}
    if spec.get('sleeve') or spec.get('joint'):      # BodyPlay.gd knows by this bone that the shoulder is right
        for side in sides: new['elbp'+side]=('arm'+side,g.at[g.id['fore'+side]].copy())
    order=[]; todo={k:(par.get(k,v[0]),v[1]) for k,v in new.items()}
    while todo:
        k=next(k for k,v in todo.items() if v[0] not in todo); order.append((k,todo.pop(k)))
    for k,v in order: g.bones({k:v})
    n_bones=len(g.names); W=np.zeros((len(b.P),n_bones)); W[:,:b.W.shape[1]]=b.W; V=np.hstack([b.P,b.N,b.U,W]); F=b.F; nv0=len(V)
    dead=np.zeros(len(V),bool); pad=lambda a,n,v=0:np.r_[a,np.full(n-len(a),v,a.dtype)]
    hb=[g.id[n+sd] for sd in sides for n in('hand','fing1','fing2','thumb')]; stray=0
    if spec.get('arms'):        # bare arms under a shawl: made new from `hem` (past the elbow, under the cloth) down, as below a short sleeve
        for side in sides:
            s=rep[side]; m=s['m']; e,d=m['e'],m['d']; h_=spec['arms']['hem']*K; sk=np.array(spec['arms']['skin'],float); fl_=lambda:(lambda t,o:(t,o,np.linalg.norm(V[:,:3]-e-np.outer(t,d),axis=1)))((V[:,:3]-e)@d,V[:,8:][:,m['own']].sum(1)>.3); t,on,rr=fl_(); hue=np.linalg.norm(pad(L_[:,1],len(V),sk[1])[:,None]-sk[1],axis=1)<12; is_=on&(rr<.075*K)&hue&(pad(L_[:,2],len(V),sk[2])>11); V,F,_=cut_plane(V,F,is_[F].all(1),t-h_)
            t,on,rr=fl_(); red=pad(np.hypot(L_[:,1]-sk[1],L_[:,2]-sk[2]),len(V),0.)<14; gone=(t>h_+.0008)&on&((red&(rr<.075*K))|(rr<.06*K)&(t>.10*K)); edge=(t>h_-.0008)&on&(rr<.075*K); n0_=len(F); F=F[~((gone|edge)[F].all(1)&gone[F].any(1))]; say(side,'old arm taken off below its hem:',n0_-len(F))
    for side in ([] if spec.get('sleeve') or spec.get('arms') else sides):
        s=rep[side]; m=s['m']; e,d,A=m['e'],m['d'],s['A']; rel=V[:,:3]-e; t=rel@d; x,z=rel@A[:,0],rel@A[:,2]; r=np.hypot(x,z); ph=np.arctan2(z,x); on=V[:,8:][:,m['own']].sum(1)>.5; cut=s['hem']-.0025; nearhem=on&(t>s['hem']-.03)&(t<s['hem'])&(np.linalg.norm(pad(np.linalg.norm(L_-s['cloth'],axis=1),len(V),0.)[:,None],axis=1)<25); R=ring(ph[nearhem],r[nearhem]); s['R']=R
        arm=on[F].any(1); V,F,_=cut_plane(V,F,arm,t-cut)
        rel=V[:,:3]-e; t=rel@d; x,z=rel@A[:,0],rel@A[:,2]; r=np.hypot(x,z); ph=np.arctan2(z,x); on=V[:,8:][:,m['own']].sum(1)>.5
        inner=on&(t>s['hem']-.085)&(r<.70*R(ph)); F=F if spec.get('arm') else F[~inner[F].any(1)]
        if spec.get('arm'):      # the arm narrows over its last stretch to the new wrist's own outline
            q_=HV[np.abs(HV[:,1]-(s['hem']-s['wrist']))<.007]; hx,hz=(q_[:,0].min()+q_[:,0].max())/2,(q_[:,2].min()+q_[:,2].max())/2; wr=ring(np.arctan2(q_[:,2]-hz,q_[:,0]-hx),np.hypot(q_[:,0]-hx,q_[:,2]-hz)); u_=np.clip((t-cut+.13*K)/(.13*K),0,1); u_=u_*u_*(3-2*u_)*on
            at=on&(np.abs(t-cut)<.004*K); cx,cz=(x[at].min()+x[at].max())/2,(z[at].min()+z[at].max())/2; f_=np.arctan2(z-cz,x-cx); nx_,nz_=hx+(wr(f_)+.0007)*np.cos(f_),hz+(wr(f_)+.0007)*np.sin(f_); V[:,:3]+=np.outer(u_*(nx_-x),A[:,0])+np.outer(u_*(nz_-z),A[:,2]); say(side,'the arm narrows to the new wrist, moved %.0f mm'%(1e3*np.hypot(cx,cz)))
        # what is still tied to this hand and is no sleeve: it never was this hand's
        far=on&(t>cut+.002); F=F[~far[F].any(1)]
    # the sleeve turns with the forearm, never with the hand; nothing else knows the hand at all
    WW=V[:,8:]; h=WW[:,hb]; used=np.zeros(len(V),bool); used[F.ravel()]=True; stray=int((used&(h.sum(1)>1e-3)).sum())
    for side in sides:
        s=rep[side]; m=s['m']; t=(V[:,:3]-m['e'])@m['d']/s['wrist']; own=[g.id[n+side] for n in('hand','fing1','fing2','thumb')]; mine=WW[:,own].sum(1); armw=WW[:,m['own']].sum(1); sl=armw>.5; to=g.id['twista'+side] if 'twista'+side in g.id else g.id['twist'+side]
        WW[sl,to]+=mine[sl]; lone=~sl&(mine>0); rest=WW[lone].sum(1)-mine[lone]; WW[:,own]=0; z=np.where(lone)[0]; WW[z[rest<.2],g.id['hips']]+=1.
    import scipy.sparse as sp,scipy.sparse.csgraph as cg
    ky=np.unique(np.round(V[:,:3]/2e-4).astype(int),axis=0,return_inverse=True)[1].ravel(); G_=ky[F]; nk=ky.max()+1; lb=cg.connected_components(sp.coo_matrix((np.ones(G_.size),(G_.ravel(),G_[:,[1,2,0]].ravel())),shape=(nk,nk)),False)[1][G_[:,0]]; big=np.bincount(lb); F=F[big[lb]>60]; say('loose crumbs taken away:',int(((big>0)&(big<=60)).sum()))
    if st:                                      # bits of the old hands that stuck to the clothes
        sk_=np.zeros(len(V),bool); sk_[:len(b.kind)]=b.kind==sb.SKIN; lb=cg.connected_components(sp.coo_matrix((np.ones(ky[F].size),(ky[F].ravel(),ky[F][:,[1,2,0]].ravel())),shape=(nk,nk)),False)[1][ky[F][:,0]]; n_=np.bincount(lb); s_n=np.bincount(lb,weights=sk_[F].mean(1)); cy_=np.bincount(lb,weights=V[F][:,:,1].mean(1))/np.maximum(n_,1); bit=(n_<2500)&(s_n>.5*n_)&(cy_<1.42*K)&(cy_>.5*K); say('bits of old hand on the clothes:',int((bit&(n_>0)).sum())); F=F[~bit[lb]]
    fl=[]
    if spec.get('flank',True):
        import flank
        for side in sides:
            V,F,x_=flank.go(b,V,F,side,rep[side]['m']['own'],say,**(dict(pit=pit_(side),only=spec.get('side') or (st['cloth'] if st else None),**({'hole':spec['hole'][side]} if side in spec.get('hole',{}) else {}),**({'shirt':np.median(b.col[np.linalg.norm(L_-np.array(st['cloth'],float).reshape(-1,3)[0],axis=1)<12],0),'rise':spec['vest'] if spec['vest'] is not True else .055} if spec.get('vest') else {})) if spec.get('sleeve') else {}))
            if x_: fl.append(x_)
    def wristring(y):
        """the new wrist's own outline at a height of its own space"""
        k=np.abs(HV[:,1]-y)<.007; q=HV[k]; return ring(np.arctan2(q[:,2],q[:,0]),np.hypot(q[:,0],q[:,2]))
    if spec.get('knit'):
        import knit; V,F=knit.go(K,V,F,fl,V[:,8:][:,[i for i,n_ in enumerate(b.g.names) if n_.startswith(('arm_','fore','hand','twist','wri','fi'))]].sum(1),say,box=spec['knit'])
    if spec.get('front'):
        import front
        for q_ in spec['front']: V,F,x_=front.go(b,V,F,q_,L_,say); fl+=[x_] if x_ else []
    if spec.get('strap'):
        import front
        for q_ in(spec['strap'] if isinstance(spec['strap'],list) else [spec['strap']]): V,F,x_=front.ribbon(b,V,F,q_,say,L_); fl.append(x_)
    if st: V,F=flank.plug(V,F,lambda P:(P[:,1]>.80*K)&(P[:,1]<1.46*K)&(np.abs(P[:,0])<.26*K),say=say)
    if spec.get('lined'):        # behind a rag in the cloth there is cloth, never the room: this stretch gets an inner side
        lo_,hi_=[np.array(q_)*K for q_ in spec['lined']]; c_=V[F][:,:,:3].mean(1); q_=((c_>lo_)&(c_<hi_)).all(1); u_,g_=np.unique(F[q_],return_inverse=True); n_=V[u_].copy(); n_[:,:3]-=n_[:,3:6]*.004; F=np.r_[F,g_.reshape(-1,3)[:,::-1]+len(V)]; V=np.vstack([V,n_]); say('lined:',int(q_.sum()),'pieces')
    sleeves=[]; bares=[]
    if spec.get('arms'):
        import sleeve; b0=b.W; b.W=np.pad(b.W,((0,0),(0,n_bones-b.W.shape[1])))
        for side in sides: s=rep[side]; m=s['m']; m.update(A=s['A'],w=w,lab=L_); sk=np.array(spec['arms']['skin'],float); bares.append(sleeve.bare(b,side,m,spec['arms']['hem']*K,lambda y:wristring(y),lambda L,X=None,sk=sk:np.hypot(L[...,1]-sk[1],L[...,2]-sk[2])<spec['arms'].get('reach',13),tone*np.array([.97,.985,1.]),say,roof=None,fresh=spec.get('fresh'))); s.pop('R',None)
        b.W=b0
    if spec.get('sleeve'):
        import sleeve; b0=b.W; b.W=np.pad(b.W,((0,0),(0,n_bones-b.W.shape[1]))); hemt=min(s_['hem'] for s_ in rep.values()) if not st else st['hem']*b.tall/1.9; ya=np.abs(HV[:,1]+.012)<.007; wr_=ring(np.arctan2(HV[ya,2],HV[ya,0]),np.hypot(HV[ya,0],HV[ya,2]))
        for side in sides:
            s=rep[side]; m=s['m']; m.update(A=s['A'],w=w); x_=1 if side=='_l' else -1; s['hem']=hemt; z=sleeve.go(b,side,m,hemt,wr_,pit_(side),say,st=dict(st,plaid=spec.get('plaid'),good=(lambda L,X,sk_=np.array(st['skin'],float) if st else 0,f_=0 if spec.get('plaid') is True else spec.get('plaid') or 0:np.linalg.norm(L-sk_,axis=1)>f_) if spec.get('plaid') else (lambda L,X,f=nearer(st['cloth'],st['skin'],st.get('bias',0)),f2=nearer(st['tip'],st['skin'],8) if st.get('tip') else None,e_=m['e'],d_=m['d']:f(L)|(f2(L)&((X-e_)@d_>hemt-st['tipfrom']*K)) if f2 else f(L))) if st else None); sleeves.append(z)
            if st and st.get('bare'): m['lab']=L_; bares.append(sleeve.bare(b,side,m,hemt,lambda y:wristring(y),lambda L,X=None:(~nearer(st['cloth'],st['skin'])(L))&(np.linalg.norm(L-np.array(st['skin'],float),axis=1)<spec.get('reach',30)),tone*np.array([.97,.985,1.]),say,roof=z['rings'][min(25,len(z['rings'])-8):],fresh=spec.get('fresh')))
            a_=V[:,8:][:,m['own']].sum(1); P_=V[:,:3]; py=pit_(side)[1]; low_=(a_>.5)&(P_[:,1]<py+.03*b.tall/1.9); F=F[~low_[F].any(1)]; d_=(V[:,:3]-z['o0'])@z['n0']; cap=(V[:,0]*x_>.10)&(V[:,1]>py-.005); V,F,_=cut_plane(V,F,cap[F].all(1),d_)
            d_=(V[:,:3]-z['o0'])@z['n0']; a_=V[:,8:][:,m['own']].sum(1); left=(d_>.0005)&(V[:,0]*x_>.10)&(a_>.05)&(V[:,1]>.9); F=F[~left[F].all(1)]; V,F=flank.skirt(V,F,(np.abs(d_)<3e-4)&(V[:,0]*x_>.10)&(V[:,1]>py-.005),.006); rl=z['hemring']-m['e']; rl-=np.outer(rl@m['d'],m['d']); s['R']=ring(np.arctan2(rl@s['A'][:,2],rl@s['A'][:,0]),np.linalg.norm(rl,axis=1))
        b.W=b0; WW=V[:,8:]
        ky=np.unique(np.round(V[:,:3]/2e-4).astype(int),axis=0,return_inverse=True)[1].ravel(); G_=ky[F]; nk=ky.max()+1; lb=cg.connected_components(sp.coo_matrix((np.ones(G_.size),(G_.ravel(),G_[:,[1,2,0]].ravel())),shape=(nk,nk)),False)[1][G_[:,0]]; big=np.bincount(lb); F=F[big[lb]>60]
    WW/=np.maximum(WW.sum(1,keepdims=True),1e-9); say('points that were tied to a hand:',stray)
    # ── the open end of each sleeve: its own edge, turned in ──
    add=[]; n=len(V)
    for side in ([] if spec.get('sleeve') or spec.get('arms') else sides):
        s=rep[side]; m=s['m']; e,d,A=m['e'],m['d'],s['A']; rel=V[:,:3]-e; t=rel@d; E={}
        for f in F:
            for a in range(3):
                i,j=f[a],f[(a+1)%3]; E[(i,j)]=E.get((i,j),0)+1
        bd={}
        for (i,j) in E:
            if (j,i) not in E and abs(t[i]-(s['hem']-.0025))<2e-4 and abs(t[j]-(s['hem']-.0025))<2e-4: bd[i]=j
        loops=[]; seen=set()
        # points that lie on one another are one here
        rep_={}; ids=np.array(sorted(set(bd)|set(bd.values()))); from scipy.spatial import cKDTree; tt=cKDTree(V[ids,:3])
        for a_,i in enumerate(ids):
            if i in rep_: continue
            for z_ in tt.query_ball_point(V[i,:3],2.5e-4): rep_.setdefault(ids[z_],i)
        nx={rep_[i]:rep_[j] for i,j in bd.items() if rep_[i]!=rep_[j]}
        for st_ in nx:
            if st_ in seen: continue
            lp=[st_]; seen.add(st_); c=nx[st_]
            while c!=st_ and c in nx and c not in seen: lp.append(c); seen.add(c); c=nx[c]
            loops.append((lp,c==st_))
        # an edge in several lengths is tied end to end, in the order they lie round the wrist
        if loops and not max(loops,key=lambda l:len(l[0]))[1]:
            q_=[l[0] for l in loops if not l[1]]; lp=q_.pop(int(np.argmax([len(x_) for x_ in q_])))
            while q_:
                dd=[np.linalg.norm(V[x_[0],:3]-V[lp[-1],:3]) for x_ in q_]; z_=int(np.argmin(dd))
                if dd[z_]>.03: break
                lp=lp+q_.pop(z_)
            gap=np.linalg.norm(V[lp[0],:3]-V[lp[-1],:3]); say('tied into one of',len(lp),'gap %.4f'%gap); loops=[(lp,gap<.03)]
        loops.sort(key=lambda l:-len(l[0])); say(side,'sleeve edge: loops',[(len(l),c) for l,c in loops][:6]); s['loops']=loops
        for lp,closed in loops:
            if len(lp)<8: continue
            P=V[lp,:3]; rl=P-e; rad=rl-np.outer(rl@d,d); R_=np.linalg.norm(rad,axis=1,keepdims=True); u=rad/R_; rows=[P]; 
            for dr,dt in((-.0010,.0012),(-.0026,.0010),(-.0036,-.001),(-.0048,-.018),(-.0060,-.040)): rows.append(P+u*dr+d*dt)
            mid_=P.mean(0); rows[-1]=rows[-1]; rows.append(mid_+(P-mid_)*.02+d*(-.046))      # and shut behind, so nobody looks through a sleeve
            nn=len(lp); pts=np.concatenate(rows[1:]); idx=[np.array(lp)]+[n+i*nn+np.arange(nn) for i in range(6)]; fs=[]
            for i in range(6):
                a,c=idx[i],idx[i+1]; rng=range(nn if closed else nn-1)
                for j in rng: jj=(j+1)%nn; fs+=[[a[jj],a[j],c[j]],[a[jj],c[j],c[jj]]]
            fs=np.array(fs); att=np.tile(V[lp],(6,1)); att[:,:3]=pts; lay=np.vstack([V,att]) ; nr=smooth_normals(lay[:,:3],fs); att[:,3:6]=nr[n:]; V=np.vstack([V,att]); F=np.vstack([F,fs]); n=len(V)
    # ── shirt cuffs ──
    ex=dict(P=[],N=[],U=[],W=[],F=[],o=0)      # cuffs and watch: a picture of their own
    def extra(P_,F_,U_,W_):
        ex['P'].append(P_); ex['N'].append(smooth_normals(P_,F_)); ex['U'].append(U_); ex['W'].append(W_); ex['F'].append(F_+ex['o']); ex['o']+=len(P_)
    am=np.linspace(-np.pi,np.pi,64,endpoint=False)
    if spec['shirt']:
        for side in sides:
            s=rep[side]; A=s['A']; e,d=s['m']['e'],s['m']['d']; R=s['R'](am); w_=s['wrist']; own=spec['shirt']=='own'; end=w_-.019 if own else min(s['hem']+.0135,w_-.006); wr=wristring(-.012)(am)*1.0; out_=np.minimum(R-.0035,wr+.0075); P_=lambda rr,t_: e+d*t_+np.outer(rr*np.cos(am),A[:,0])+np.outer(rr*np.sin(am),A[:,2]); inn=np.maximum(R-.0055,out_)
            h_=s['hem']; rows=[P_(out_-.0005,h_-.024),P_(out_+.0004,h_-.016),P_(out_+.0002,h_+.004),P_(out_,end-.0012),P_(out_-.0006,end),P_(out_-.0016,end),P_(out_-.0022,end-.0014),P_(out_-.0026,h_-.016),P_(out_-.0045,h_-.024)]
            if own:      # the shirt's own cuff: long, a stitched edge, a button
                o2=np.maximum(out_,wr+.0088); rows=[P_(out_-.0005,h_-.024),P_(out_+.0006,h_-.014),P_(out_+.0008,h_+.004),P_(o2+.0006,end-.0068),P_(o2-.0003,end-.0062),P_(o2+.0006,end-.0056),P_(o2+.0005,end-.0010),P_(o2-.0001,end),P_(o2-.0014,end)]
                inn_=[P_(o2-.0014,end),P_(o2-.0026,end-.0016),P_(out_-.0030,h_+.020),P_(out_-.0030,h_-.010),P_(out_-.0045,h_-.024)]
            X,f_=tube(rows,None,None,side=='_l'); n_=smooth_normals(X,f_); rr=X-e; rr-=np.outer(rr@d,d); 
            if (n_[:192]*rr[:192]).sum()<0: f_=f_[:,::-1]
            ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=1; extra(X,f_,np.tile([[.05,.05]],(len(X),1))+np.c_[.1*(np.tile(am,len(rows))/np.pi*.5+.5),.1*np.repeat(np.linspace(0,1,len(rows)),64)],ww); s['cuff_end']=end
            if own:      # its inside lies in shadow
                X,f_=tube(inn_,None,None,side=='_l'); n_=smooth_normals(X,f_); rr=X-e; rr-=np.outer(rr@d,d)
                if (n_*rr).sum()>0: f_=f_[:,::-1]
                ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=1; extra(X,f_,np.repeat([[.77,.80],[.77,.95],[.77,.95],[.77,.95],[.77,.95]],64,0),ww)
                i_=int(np.abs(am-(-2.55)).argmin()); c=rows[3][i_]-d*.014; nz=c-(e+d*((c-e)@d)); nz/=np.linalg.norm(nz); ax_v=np.cross(nz,d); q=np.linspace(0,2*np.pi,20,endpoint=False); ci=lambda r_,up:c+nz*up+r_*(np.outer(np.cos(q),d)+np.outer(np.sin(q),ax_v)); X,f_=tube([ci(.0050,-.0010),ci(.0054,.0008),ci(.0050,.0018),ci(.0041,.0020),ci(.0035,.0013),ci(.0001,.0012)],None,None,False); n_=smooth_normals(X,f_)
                if (n_[20:40]*(X[20:40]-c)).sum()<0: f_=f_[:,::-1]
                ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=1; extra(X,f_,np.tile([[.12,.12]],(len(X),1)),ww)
    for side,z in zip(sides,sleeves if not st else []):            # three buttons at the back of each sleeve's end
        Y=z['rings']; s=rep[side]; d=s['m']['d']; j_=int(round(.80*sleeve.NP))
        for up_ in (.016,.032,.048):
            tt_=(Y[:,j_]-Y[-1,j_])@d; i_=int(np.abs(tt_+up_).argmin()); c=Y[i_,j_]; nz=np.cross(Y[i_,j_+1]-Y[i_,j_-1],Y[i_+1,j_]-Y[i_-1,j_]); nz/=np.linalg.norm(nz); nz=nz if nz@(c-Y[i_].mean(0))>0 else -nz; ax_u=d-nz*(nz@d); ax_u/=np.linalg.norm(ax_u); ax_v=np.cross(nz,ax_u); q=np.linspace(0,2*np.pi,20,endpoint=False); ci=lambda rr,up:c+nz*up+rr*(np.outer(np.cos(q),ax_u)+np.outer(np.sin(q),ax_v))
            X,f_=tube([ci(.0062,-.0006),ci(.0066,.0012),ci(.0062,.0024),ci(.0052,.0026),ci(.0045,.0019),ci(.0001,.0018)],None,None,False); n_=smooth_normals(X,f_)
            if (n_[20:40]*(X[20:40]-c)).sum()<0: f_=f_[:,::-1]
            ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=1; extra(X,f_,np.tile([[.75,.523]],(len(X),1)),ww)
    if spec.get('watch'):
        side='_'+spec['watch']; s=rep[side]; A=s['A']; e,d=s['m']['e'],s['m']['d']; y=s.get('cuff_end',s['hem'])-s['wrist']+.0075; y=max(y,-.021); wr=wristring(y)(am); pos=lambda rr,yy: s['o']+d*yy+np.outer(rr*np.cos(am),A[:,0])+np.outer(rr*np.sin(am),A[:,2]); rows=[pos(wr+.0004,y-.0085),pos(wr+.0024,y-.0085),pos(wr+.0028,y),pos(wr+.0024,y+.0085),pos(wr+.0004,y+.0085)]
        X,f_=tube(rows,None,None,False); n_=smooth_normals(X,f_); rr=X-s['o']; rr-=np.outer(rr@d,d)
        if (n_[64:128]*rr[64:128]).sum()<0: f_=f_[:,::-1]
        ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=.55; ww[:,g.id['wri'+side]]=.45; extra(X,f_,np.c_[np.tile(.55+.4*(am/np.pi*.5+.5),5),np.repeat([.06,.1,.25,.4,.44],64)],ww)
        # the case lies on the back of the wrist
        hi=float(wristring(y)(np.array([-np.pi/2]))[0]); c=s['o']+d*y-A[:,2]*(hi+.0015); nz=-A[:,2]; q=np.linspace(0,2*np.pi,40,endpoint=False); ci=lambda rr,up: c+nz*up+rr*(np.outer(np.cos(q),A[:,0])+np.outer(np.sin(q),d)); rows=[ci(.0165,-.001),ci(.0188,.0005),ci(.0190,.0045),ci(.0180,.0066),ci(.0160,.0070),ci(.0157,.0062),ci(.0001,.0062)]
        X,f_=tube(rows,None,None,False); n_=smooth_normals(X,f_)
        if (n_[80:120]*(X[80:120]-c)).sum()<0: f_=f_[:,::-1]
        uv=np.vstack([np.tile([[.62,.8]],(200,1)),np.c_[.25+.235*np.cos(-q),.72-.235*np.sin(q)],np.tile([[.25,.72]],(40,1))]); ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=.55; ww[:,g.id['wri'+side]]=.45; extra(X,f_,uv,ww)
    if spec.get('bracelet'):                    # two thin silver rings, one a little askew
        side='_'+spec['bracelet']; s=rep[side]; A=s['A']; d=s['m']['d']
        for y,tl,gap in((-.010,.0030,.0022),(-.003,-.0036,.0030)):
            wr=wristring(y)(am)+gap; q=np.linspace(0,2*np.pi,8,endpoint=True); pos=lambda a_:s['o']+np.outer(y+tl*np.cos(am)+.0011*np.sin(a_),d)+np.outer((wr+.0011*np.cos(a_))*np.cos(am),A[:,0])+np.outer((wr+.0011*np.cos(a_))*np.sin(am),A[:,2]); X,f_=tube([pos(a_) for a_ in q],None,None,False); n_=smooth_normals(X,f_); rr=X[:64]-s['o']; rr-=np.outer(rr@d,d)
            if (n_[:64]*rr).sum()<0: f_=f_[:,::-1]
            ww=np.zeros((len(X),n_bones)); ww[:,g.id['twista'+side]]=.5; ww[:,g.id['wri'+side]]=.5; extra(X,f_,np.tile([[.05,.05]],(len(X),1)),ww)
    # ── the hands ──
    hp=dict(P=[],N=[],U=[],W=[],F=[]); o_=0; lo=-.032 if spec['shirt'] else -.064 if st and st.get('bare') else -.064 if spec.get('arms') else -.072 if spec.get('arm') else -.085; tri=lambda q:np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]])
    for side in sides:
        s=rep[side]; A=s['A']; lo_=max(lo,s['hem']-s['wrist']-.026) if st and not st.get('bare') and 'hem' in s and 'wrist' in s else lo; say(side,'the hand goes up %.3f, hem %.3f'%(lo_,s.get('hem',0)-s.get('wrist',0))); keep=HV[:,1]>lo_; fq=keep[hm.F1].all(1); Fq,Ft=hm.F1[fq],hm.FT1[fq]; pairs=np.stack([Fq.ravel(),Ft.ravel()],1); u_,inv=np.unique(pairs,axis=0,return_inverse=True); fi=inv.reshape(-1,4); X=HV[u_[:,0]]; w_=HW[u_[:,0]]; P_=s['o']+X@A.T
        if 'R' in s and not (st and st.get('bare')):      # what the sleeve hides keeps clear of its wall, or a turned wrist comes through it
            e_,d_=s['m']['e'],s['m']['d']; q_=P_-e_; t_=q_@d_; q_=q_-np.outer(t_,d_); rr_=np.linalg.norm(q_,axis=1); ph_=np.arctan2(q_@A[:,2],q_@A[:,0]); en_=s.get('cuff_end',s['hem']); wall=s['R'](ph_)-(.0035 if 'cuff_end' in s else 0)-np.interp(en_-t_,[0,.010,.030],[.0015,.0060,.0085]); in_=np.clip(1+(en_-t_)/.006,0,1)*np.clip(1-wall/np.maximum(rr_,1e-6),0,.6); P_=P_-q_*in_[:,None]; say(side,'hidden wrist drawn in: %d points, most %.1f mm'%((in_>0).sum(),1e3*(in_*rr_).max()))
        N_=HN[u_[:,0]]@A.T; f_=tri(fi)
        if np.linalg.det(A)<0: f_=f_[:,::-1]
        if (np.cross(P_[f_[:,1]]-P_[f_[:,0]],P_[f_[:,2]]-P_[f_[:,0]])*N_[f_[:,0]]).sum()<0: f_=f_[:,::-1]
        ww=np.zeros((len(X),n_bones)); y=X[:,1]; a=w_[:,rig.I['arm']]; hnd=w_[:,rig.I['hand']]; tot=a+hnd+w_[:,rig.I['me_ring']]+w_[:,rig.I['me_pinky']]
        # the wrist: over four centimetres from forearm to hand, half of it through a bone that turns half as far
        u=np.clip((y+.024)/.040,0,1); u=u*u*(3-2*u); am_=np.where(u<.5,1-2*u,0); wm=np.where(u<.5,2*u,2-2*u); hm_=np.where(u<.5,0,2*u-1); near=y<.03; other=1-tot
        L1=np.clip((-.024-y)/(.28*w),0,1)      # further up the turn is shared with the twist bones
        for n_,v in((('twista'),am_*(1-L1)),(('twist'),am_*L1)): ww[:,g.id[n_+side]]+=v*tot*near
        ww[:,g.id['wri'+side]]+=wm*tot*near; sc=np.where(near,hm_,1.)
        t_=np.maximum(hnd+w_[:,rig.I['me_ring']]+w_[:,rig.I['me_pinky']],1e-9); 
        for n_ in('hand','me_ring','me_pinky'): ww[:,g.id[n_+side]]+=sc*(tot*w_[:,rig.I[n_]]/t_)
        for bn in rig.BONES[4:]: ww[:,g.id[bn+side]]+=w_[:,rig.I[bn]]
        hp['P'].append(P_); hp['N'].append(N_); hp['U'].append(T[u_[:,1]]); hp['W'].append(ww); hp['F'].append(f_+o_); o_+=len(X)
    if spec.get('collar'): import collar; V,F,nk_,z_=collar.go(b,V,F,dict(spec['collar'],skin=sb.SKIN,hair=sb.HAIR),n_bones,say); sleeves=sleeves+[z_]; bares=bares+[nk_]
    save(b,V,F,hp,ex if ex['P'] else None,tone,spec,out,say,fl,sleeves,bares); return rep
def four(W):
    j=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,j,1); lost=1-w.sum(1)/np.maximum(W.sum(1),1e-9); w/=w.sum(1,keepdims=True); j[w<1e-4]=0; return j.astype('B' if W.shape[1]<256 else 'H'),w.astype('f'),lost
def save(b,V,F,hp,ex,tone,spec,out,say,fl=(),sleeves=(),bares=()):
    if spec.get('odd'):      # points on the trunk that follow other bones than the cloth round them spring out as a scrap when somebody sits: they do as their neighbours do
        from scipy.spatial import cKDTree; k_=float(b.tall)/1.9; P_=V[:,:3]/k_; ar_=[i for n_,i in b.g.id.items() if i<V.shape[1]-8 and n_.startswith(('fore','hand','fing','thumb','twist','elb'))]; hair_=np.zeros(len(V),bool); hair_[:len(b.kind)]=b.kind==sb.HAIR; z_=np.where((P_[:,1]>1.02)&(P_[:,1]<1.40)&(np.abs(P_[:,0])<.26)&~hair_&(V[:,8:][:,ar_].sum(1)<.3))[0]; no=0
        for _ in range(2):
            if len(z_)<100: break
            w_=V[z_,8:]; i_=cKDTree(P_[z_]).query(P_[z_],k=40)[1]; m_=np.median(w_[i_],1); m_/=np.maximum(m_.sum(1,keepdims=True),1e-9); o_=np.abs(w_-m_).sum(1)>.25; no=max(no,int(o_.sum())); V[z_[o_],8:]=m_[o_]
        say('odd points on the trunk led back:',no)
        al_=[i for n_,i in b.g.id.items() if i<V.shape[1]-8 and n_.startswith(('arm','fore','hand','fing','thumb','twist','elb','delt'))]; c_=P_[F].mean(1); rag=(V[:,8:][:,al_].sum(1)[F].max(1)>.3)&(c_[:,1]<(lambda q:min(z[1] for z in q.values()) if isinstance(q,dict) else q[1])(spec['sleeve']['pit'])-.06)&(c_[:,1]>.5); F=F[~rag]; say('rags of the old arm below the armpit taken off:',int(rag.sum()))
        # and what is left there follows no arm at all, not even a little: a tenth of an arm's way is four centimetres
        lo=(P_[:,1]<(lambda q:min(z[1] for z in q.values()) if isinstance(q,dict) else q[1])(spec['sleeve']['pit'])-.05)&(P_[:,1]>.5); aw_=V[:,8:][:,al_].sum(1); z_=np.where(lo&(aw_>.002))[0]; ok_=np.where(lo&(aw_<=.002))[0]
        if len(z_) and len(ok_): q_=cKDTree(P_[ok_]).query(P_[z_],k=8); v_=1/(q_[0]+.002); V[z_,8:]=(V[ok_,8:][q_[1]]*v_[...,None]).sum(1)/v_.sum(1)[:,None]
        say('points below the armpit freed of the arm:',len(z_))
        # the stump of the old rolled sleeve: a loose ring of cloth at the waist, or a lump that stands out from it
        from lump import comps,out as out_; l_=comps(P_,F); off_=np.zeros(len(F),bool)
        for i_ in np.unique(l_):
            q_=P_[l_==i_]
            if 20<len(q_)<1500 and q_[:,1].min()>1.12 and q_[:,1].max()<1.34 and np.abs(q_[:,0]).min()>.11 and np.ptp(q_,0).max()<.12: off_|=l_[F[:,0]]==i_
        if spec.get('stump'):
            y0_,y1_,x_=spec['stump']; e_=out_(P_,(V[:,8:][:,al_].sum(1)<.02)&(np.abs(P_[:,0])<.3))[0]; c_=P_[F].mean(1); off_|=(e_[F].max(1)>.010)&(c_[:,1]>y0_)&(c_[:,1]<y1_)&(c_[:,0]*np.sign(x_)>abs(x_))
        F=F[~off_]; say('stump of the old sleeve taken off:',int(off_.sum()))
    if spec.get('trim'):      # a lump of the old elbow or hand that stayed on the side: the cloth goes on under it
        ar_=[i for n_,i in b.g.id.items() if i<V.shape[1]-8 and n_.startswith(('arm','fore','hand','fing','thumb','twist','elb','delt','me_','clav'))]; aw_=V[:,8:][:,ar_].sum(1); k_=float(b.tall)/1.9; cut_=spec['trim'](V[:,:3][F].mean(1)/k_)&(aw_[F].max(1)<.05); F=F[~cut_]; say('trimmed off the side:',int(cut_.sum()))
    if spec.get('nape'):      # a head whose old neck hangs in shards over the new one: what lies on the new neck goes, and where the new neck glints through the hair it takes the hair's colour
        from scipy.spatial import cKDTree; from lump import comps; k_=float(b.tall)/1.9; P_=V[:,:3]/k_; n0_=len(b.kind); h_=np.zeros(len(V),bool); h_[:n0_]=b.kind==sb.HAIR; c_=P_[F].mean(1); hf_=h_[F].sum(1)>=2; y_=spec['nape']; l_=comps(P_,F); u_=[q_ for q_ in np.unique(l_) if (l_==q_).sum()>200 and P_[l_==q_,1].min()>1.50 and P_[l_==q_,1].max()<1.72 and np.abs(P_[l_==q_,0]).max()<.09]; say('new neck',len(u_)); nk_=l_[F[:,0]]==u_[0]; Q_=P_[l_==u_[0]]
        ys_=np.linspace(Q_[:,1].min(),Q_[:,1].max(),8); ax_=np.array([Q_[np.argsort(np.abs(Q_[:,1]-g_))[:60]].mean(0) for g_ in ys_]); cx_=np.interp(c_[:,1],ys_,ax_[:,0]); cz_=np.interp(c_[:,1],ys_,ax_[:,2])
        def rad(X,cx,cz): return np.arctan2(X[:,0]-cx,X[:,2]-cz),np.hypot(X[:,0]-cx,X[:,2]-cz)
        aq_,rq_=rad(Q_,np.interp(Q_[:,1],ys_,ax_[:,0]),np.interp(Q_[:,1],ys_,ax_[:,2])); a_,r_=rad(c_,cx_,cz_); T_=cKDTree(np.c_[np.sin(aq_)*.05,np.cos(aq_)*.05,Q_[:,1]]); R_=rq_[T_.query(np.c_[np.sin(a_)*.05,np.cos(a_)*.05,c_[:,1]])[1]]
        hd_=l_[F[:,0]]==np.bincount(l_[h_]).argmax(); e_=np.linalg.norm(P_[F]-P_[np.roll(F,1,1)],axis=2).max(1); go_=~nk_&~hf_&(c_[:,1]>Q_[:,1].min()-.01)&(c_[:,1]<y_+.03)&(r_<R_+np.where(c_[:,2]>cz_+.02,.006,np.where(hd_&(c_[:,2]<cz_),.05,.016))); go_|=~nk_&(c_[:,2]<cz_)&(c_[:,1]>1.57)&(c_[:,1]<y_+.02)&(r_<R_+.06)&(e_>.022); F=F[~go_]; c_=c_[~go_]; nk_=nk_[~go_]; t_=np.where(nk_&(c_[:,1]>y_)&(c_[:,2]<-.035))[0]
        i_=np.where(h_)[0]; j_=i_[cKDTree(P_[i_]).query(c_[t_])[1]]; N_=V[F[t_]].reshape(-1,V.shape[1]).copy(); N_[:,6:8]=np.repeat(V[j_,6:8],3,0); F=F.copy(); F[t_]=len(V)+np.arange(3*len(t_)).reshape(-1,3); V=np.r_[V,N_]; say('shards of the old neck off:',int(go_.sum()),'of the new neck painted like hair:',len(t_))
    if spec.get('press'):      # cloth on the side of a leg that faces inwards but lies outside of it (the trouser wrapped round the old hand) goes, and the hole that was under the hand is shut
        sg_,y0_,y1_,x0_,z0_=spec['press']; k_=float(b.tall)/1.9; P_=V[:,:3]/k_; c_=P_[F].mean(1); n_=np.cross(P_[F[:,1]]-P_[F[:,0]],P_[F[:,2]]-P_[F[:,0]]); n_/=np.maximum(np.linalg.norm(n_,axis=1,keepdims=True),1e-12); o_=np.c_[c_[:,0]-sg_*x0_,c_[:,1]*0,c_[:,2]-z0_]; o_/=np.maximum(np.linalg.norm(o_,axis=1,keepdims=True),1e-9)
        in_=(c_[:,0]*sg_>.13)&(c_[:,1]>y0_)&(c_[:,1]<y1_); go_=in_&((n_*o_).sum(1)<-.05); F=F[~go_]; say('cloth inside out on the leg taken off:',int(go_.sum()))
        # a piece of cloth goes under it, two millimetres in, bent like the leg round it
        from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree; gz_,gy_=np.meshgrid(np.linspace(*spec['patchz'],16),np.linspace(*spec['patchy'],20)); m_=np.array([gz_.mean(),gy_.mean()]); us_=np.unique(F); nx_=V[us_,3]*sg_/np.maximum(np.linalg.norm(V[us_,3:6],axis=1),1e-9); t_=us_[(P_[us_,0]*sg_>.13)&(nx_>.55)&(np.hypot(P_[us_,2]-m_[0],(P_[us_,1]-m_[1])*.8)<.085)]
        for _ in range(3): f_=RBFInterpolator(P_[t_][:,[2,1]],P_[t_,0]*sg_,smoothing=2e-3,kernel='thin_plate_spline',neighbors=min(len(t_),120)); d_=P_[t_,0]*sg_-f_(P_[t_][:,[2,1]]); t_=t_[np.abs(d_)<.006]
        q_=np.c_[gz_.ravel(),gy_.ravel()]; x_=f_(q_)-.002; e_=.002; n_=np.c_[np.ones(len(q_)),-(f_(q_+[0,e_])-f_(q_))/e_,-(f_(q_+[e_,0])-f_(q_))/e_]; n_/=np.linalg.norm(n_,axis=1,keepdims=True); N_=V[t_[cKDTree(P_[t_]).query(np.c_[x_*sg_,q_[:,1],q_[:,0]])[1]]].copy(); N_[:,:3]=np.c_[x_*sg_,q_[:,1],q_[:,0]]*k_; N_[:,3:6]=n_*[sg_,1,1]; N_[:,6:8]=V[t_[np.argmin(np.hypot(P_[t_,2]-m_[0],P_[t_,1]-m_[1]))],6:8]
        h_,v_=gz_.shape[1],gz_.shape[0]; a_=(np.arange(v_-1)[:,None]*h_+np.arange(h_-1)).ravel(); T_=np.r_[np.c_[a_,a_+h_,a_+1],np.c_[a_+1,a_+h_,a_+h_+1]]; T_=T_ if sg_>0 else T_[:,::-1]; F=np.r_[F,len(V)+T_]; V=np.r_[V,N_]; say('cloth put under the hole on the leg: bent from',len(t_),'points')
    if spec.get('crumbs'):      # coins of cloth loose in the air beside the legs
        from crumbs import crumbs; z_,l_=crumbs(V[:,:3]/(float(b.tall)/1.9),F); z_&=V[:,1][F].mean(1)/(float(b.tall)/1.9)<.98; F=F[~z_]; say('crumbs beside the legs taken off:',int(z_.sum()))
    g=b.g; J=g.J; q=b.q; use,inv=np.unique(F,return_inverse=True); F=inv.reshape(-1,3); V=V[use]
    def prim(P,N,U,W,F,mat):
        j,w,lost=four(W); say('points',len(P),'triangles',len(F),'lost to four bones: most %.3f'%lost.max()); a=dict(POSITION=g.put(P.astype('f'),'VEC3',34962),NORMAL=g.put((N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)).astype('f'),'VEC3',34962),TEXCOORD_0=g.put(U.astype('f'),'VEC2',34962),JOINTS_0=g.put(j,'VEC4',34962),WEIGHTS_0=g.put(w,'VEC4',34962)); J['accessors'][a['POSITION']].update(min=P.min(0).tolist(),max=P.max(0).tolist())
        return dict(attributes=a,indices=g.put(F.ravel().astype('I').reshape(-1,1),'SCALAR',34963),material=mat)
    def picture(name,data,mime='image/jpeg'):
        g.B.extend(b'\0'*(-len(g.B)%4)); J['bufferViews'].append(dict(buffer=0,byteOffset=len(g.B),byteLength=len(data))); g.B.extend(data); J['images'].append(dict(name=name,mimeType=mime,bufferView=len(J['bufferViews'])-1)); J['textures'].append(dict(source=len(J['images'])-1,**({'sampler':0} if J.get('samplers') else {}))); return len(J['textures'])-1
    jpg=lambda im,q=93:cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,q])[1].tobytes()
    M=np.load(WORK+'/M.npz')['M'].astype(float)[::-1]; g_=M.mean(2,keepdims=True); M=(g_+(M-g_)*.45)*np.array([.985,1.02,.99]); M=1+(M-1)*1.25 if False else M; im=np.clip(M[:,:,::-1]*tone,0,255).astype('u1')
    mesh=[m for m in J['meshes'] if m.get('name')=='Body'][0]; old_=[z for z in mesh['primitives'] if J['materials'][z['material']].get('name')=='hero_hands']; mesh['primitives']=[z for z in mesh['primitives'] if z not in old_]; say('a second pair of old hands taken off:',len(old_)) if old_ else None; old=dict(q); body=prim(V[:,:3],V[:,3:6],V[:,6:8],V[:,8:],F,q['material']); q.clear(); q.update({k:v for k,v in old.items() if k not in('attributes','indices')}); q.update(body)
    J['materials'].append(dict(name='hand',pbrMetallicRoughness=dict(baseColorTexture=dict(index=picture('hand',jpg(im))),metallicFactor=0,roughnessFactor=.8),normalTexture=dict(index=picture('hand_normal',open(WORK+'/hand_normal.jpg','rb').read()))))
    mesh['primitives'].append(prim(*[np.concatenate(hp[k]) for k in('P','N','U','W','F')],len(J['materials'])-1))
    if ex:
        im=small(spec); J['materials'].append(dict(name='cuff',pbrMetallicRoughness=dict(baseColorTexture=dict(index=picture('cuff',jpg(im))),metallicFactor=0,roughnessFactor=.8))); mesh['primitives'].append(prim(*[np.concatenate(ex[k]) for k in('P','N','U','W','F')],len(J['materials'])-1))
    for nm,zs in(('sleeve',sleeves if sleeves and sleeves[0].get('px') is None else []),('arm',bares)):      # each with a picture of its own
        if not zs: continue
        H=max(z['im'].shape[0] for z in zs); wd=sum(z['im'].shape[1]+8 for z in zs); im=np.zeros((H,wd,3),'u1'); o=0; n=0; q_=dict(P=[],N=[],U=[],W=[],F=[])
        for z in zs: h_,w_=z['im'].shape[:2]; im[:h_,o+4:o+4+w_]=z['im']; im[:h_,o:o+4]=z['im'][:,:1]; im[:h_,o+4+w_:o+8+w_]=z['im'][:,-1:]; im[h_:,o:o+8+w_]=im[h_-1:h_,o:o+8+w_]; q_['P'].append(z['P']); q_['N'].append(z['N']); q_['U'].append(np.c_[(o+4.5+z['uv'][:,0]*(w_-1))/wd,(.5+z['uv'][:,1]*(h_-1))/H]); q_['W'].append(z['W']); q_['F'].append(z['F']+n); n+=len(z['P']); o+=w_+8
        m=json.loads(json.dumps(J['materials'][old['material']])); m['name']=nm; m.pop('normalTexture',None); m['pbrMetallicRoughness']['baseColorTexture']=dict(index=picture(nm,jpg(im,94))); J['materials'].append(m); mesh['primitives'].append(prim(*[np.concatenate(q_[k]) for k in('P','N','U','W','F')],len(J['materials'])-1))
    if sleeves and sleeves[0].get('px') is not None:
        px=sleeves[0]['px']; H_,W_=sleeves[0]['im'].shape[:2]
        for x in fl: sleeves=sleeves+[dict(P=x['P'],N=x['N'],W=x['W'],F=x['F'],uv=np.c_[x['P'][:,2]/(W_*px),-x['P'][:,1]/(H_*px)])]
        fl=[]; m=json.loads(json.dumps(J['materials'][old['material']])); m['name']='sleeve'; m.pop('normalTexture',None); m['pbrMetallicRoughness']['baseColorTexture']=dict(index=picture('sleeve',jpg(sleeves[0]['im'],95))); m.pop('doubleSided',None); J['materials'].append(m); o=0; Fs=[]
        for z in sleeves: Fs.append(z['F']+o); o+=len(z['P'])
        mesh['primitives'].append(prim(*[np.concatenate([z[k] for z in sleeves]) for k in('P','N','uv','W')],np.concatenate(Fs),len(J['materials'])-1))
    if fl:                                     # the coat's new sides, on one picture
        H=max(x['im'].shape[0] for x in fl); wd=sum(x['im'].shape[1] for x in fl); im=np.zeros((H,wd,3),'u1'); o=0; q_=dict(P=[],N=[],U=[],W=[],F=[]); n=0
        for x in fl: h_,w_=x['im'].shape[:2]; im[:h_,o:o+w_]=x['im']; im[h_:,o:o+w_]=x['im'][-1]; q_['P'].append(x['P']); q_['N'].append(x['N']); q_['U'].append(np.c_[(x['uv'][:,1]+.5+o)/wd,(x['uv'][:,0]+.5)/H]); q_['W'].append(x['W']); q_['F'].append(x['F']+n); n+=len(x['P']); o+=w_
        m=json.loads(json.dumps(J['materials'][old['material']])); m['name']='coat'; m.pop('normalTexture',None); m['pbrMetallicRoughness']['baseColorTexture']=dict(index=picture('coat',jpg(im,95))); J['materials'].append(m); mesh['primitives'].append(prim(*[np.concatenate(q_[k]) for k in('P','N','U','W','F')],len(J['materials'])-1))
    for m_ in J['materials']:
        if m_.get('name') in('sleeve','arm','coat','hand'): m_['doubleSided']=True
    J['materials'][old['material']]['doubleSided']=True      # whoever looks in past an edge sees cloth, not the room behind him
    g.write(out); say('written',out)
def small(spec):
    """the little picture for cuffs and a watch: linen, strap, metal, dial"""
    r=np.random.default_rng(2); im=np.zeros((256,256,3),'f'); im[:]=spec.get('linen',(226,230,232)); im+=cv2.GaussianBlur(r.normal(0,14,(256,256,1)).astype('f'),(0,0),2)[...,None]*1.; im[0:128,136:]=(28,40,62); im[:128,136:]+=cv2.GaussianBlur(r.normal(0,30,(128,120)).astype('f'),(0,0),1.5)[...,None]; im[128:140,136:]=(38,34,34); im[140:,136:]=(92,150,196); c=(64,int(.72*256)); cv2.circle(im,c,64,(92,150,196),-1); cv2.circle(im,c,58,(196,214,224),-1,cv2.LINE_AA)
    if spec.get('shirt')=='own': im[140:,136:]=np.array(spec['linen'],'f')*np.interp(np.arange(140,256),[200,246],[.90,.52])[:,None,None]
    for i in range(12): a=i*np.pi/6; cv2.line(im,(int(c[0]+50*np.cos(a)),int(c[1]+50*np.sin(a))),(int(c[0]+56*np.cos(a)),int(c[1]+56*np.sin(a))),(40,50,60),2,cv2.LINE_AA)
    cv2.line(im,c,(c[0]-24,c[1]-18),(30,34,40),4,cv2.LINE_AA); cv2.line(im,c,(c[0]+8,c[1]-46),(30,34,40),3,cv2.LINE_AA); return np.clip(im,0,255).astype('u1')
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('name'); ap.add_argument('--out'); a=ap.parse_args(); sp={**MORE,**WHO.get(a.name,{})}; go(WORK+'/src/%s_live.glb'%a.name,sp,a.out or WORK+'/out/%s_live.glb'%a.name)
