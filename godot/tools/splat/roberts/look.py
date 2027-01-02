"""look.py POSES.jl: heads cut by the edge of the picture, and elbows that lie inside their own body (a sleeve tears there)"""
import json,sys,collections,numpy as np
H=collections.OrderedDict(); E=collections.OrderedDict(); N=collections.Counter()
for l in open(sys.argv[1]):
    r=json.loads(l); k=(r['node'],r['shot']); N[k]+=1; c=np.array(r['cam'][:3]); F=np.array(r['cam'][3:6]); h=np.tan(np.radians(r['cam'][6]/2)); R=np.cross(F,[0,1,0]); R/=np.linalg.norm(R); U=np.cross(R,F)
    for w,b in r['who'].items():
        M=np.array(b['_at'][:9]).reshape(3,3); o=np.array(b['_at'][9:]); W=lambda p: np.array(p)@M+o
        s=(b['arm_l'][0]-b['arm_r'][0])/2; cx=(b['arm_l'][0]+b['arm_r'][0])/2
        q=[W(np.array(b['head'][:3])+[0,y,.03]) for y in (.0,.21)]; P=[]
        for p in q: d=p-c; z=d@F; P.append((d@R/z/h/2.389,d@U/z/h,z))
        if P[0][2]>.3 and abs(P[0][0])<.97:
            big=(P[1][1]-P[0][1])*.5      # the head's share of the picture's height
            chest=W(b['chest'][:3]); d=chest-c; yc=d@U/(d@F)/h
            if big>.06 and P[1][1]>1.0 and yc>-1: H.setdefault((k,w),[]).append((r['t'],P[1][1],P[0][1],big))
        for a in 'lr':
            sg=1 if a=='l' else -1; e=np.array(b['fore_'+a][:3]); x=(e[0]-cx)*sg/s; z=e[2]-b['spine'][2]
            if x<.75 and -.12<z<.22 : E.setdefault((k,w,a),[]).append((r['t'],round(float(x),2),round(float(z),2)))
            if len(sys.argv)>2 and r['node']==sys.argv[2]: print(r['shot'],r['t'],w,a,'x %.2f z %.2f'%(x,z))
for (k,w),v in H.items():
    n=len(v)/N[k]
    if n>.15: top=max(x[1] for x in v); low=max(x[2] for x in v); print('head',*k,w,'%.0f%% of the shot; top at %.2f, chin at %.2f; %.0f%% high'%(n*100,top,low,max(x[3] for x in v)*100))
for (k,w,a),v in E.items(): print('elbow',*k,w,a,'%.1f to %.1f s'%(v[0][0],v[-1][0]),min(v,key=lambda q:q[1]))
