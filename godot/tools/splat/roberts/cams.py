"""cams.py: shots whose camera has something of the house right before its glass, or is inside something"""
import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import json,sys,numpy as np
G=ROOT; D=json.load(open(G+'/resources/stages/vol5_ch6_lovers.json')); S=G+'/assets/concept/scenes/angles/v5_roberts_kitchen/shape'; J=json.load(open(S+'.json')); P=np.fromfile(S+'.bin','<f4').reshape(-1,3,3); nm=np.repeat([j['name'].split('/')[-1] for j in J],[j['tris'] for j in J])
P=P[:]; no=np.array([n in('Sink_Faucet','Front_Door','Mug_Weaver') or 'Hung_Garment' in n or 'Percolator' in n for n in nm]); P,nm=P[~no],nm[~no]; lo,hi=P.min(1),P.max(1)
for n,L in [('open',D['open']['shots'])]+sorted(D['beats'].items(),key=lambda kv:int(kv[0])):
    for s in L:
        a=np.array(s['from'],float); b=np.array(s.get('to',s['from']),float); la=s['look']; lb=s.get('look_to',la)
        if isinstance(la,str) or isinstance(lb,str): continue
        la,lb=np.array(la,float),np.array(lb,float); f=s['fov'] if isinstance(s['fov'],list) else [s['fov']]*2; worst=(0,)
        for u in np.linspace(0,1,6):
            e=a+(b-a)*u; t=la+(lb-la)*u; h=np.tan(np.radians((f[0]+(f[1]-f[0])*u)/2)); q=np.where(((lo<e+.5)&(hi>e-.5)).all(1))[0]
            if not len(q): continue
            T=P[q]; F=t-e; F/=np.linalg.norm(F); R=np.cross(F,[0,1,0]); R/=np.linalg.norm(R); U=np.cross(R,F); B,C=T[:,1]-T[:,0],T[:,2]-T[:,0]; n_=0; who={}
            for x in np.linspace(-.95,.95,13):
                for y in np.linspace(-.9,.9,5):
                    d=F+R*x*h*3440/1440+U*y*h; dn=np.linalg.norm(d); Q=np.cross(d,C); det=(B*Q).sum(1); det[abs(det)<1e-12]=1e-12; s_=e-T[:,0]; p=(s_*Q).sum(1)/det; r=np.cross(s_,B); v=(r@d)/det; k=(r*C).sum(1)/det*dn; k[(p<0)|(v<0)|(p+v>1)|(k<.01)]=99; i=k.argmin()
                    if k[i]<.34: n_+=1; w=nm[q[i]]; who[w]=who.get(w,0)+1
            if n_/65>worst[0]: worst=(n_/65,round(float(u),1),who)
        if worst[0]>.10: print(n,s['id'],'%.0f%% at %s'%(worst[0]*100,worst[1]),worst[2])
