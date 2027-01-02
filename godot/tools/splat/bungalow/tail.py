def one(i):
    q=R.L[i]
    if q['spec']['kind']=='glass': return i,np.zeros((q['th']//4,q['tw']//4,3),'f')
    return i,R.skin(q,q['tw']//4,q['th']//4)
def small(h):
    from multiprocessing import Pool
    a=np.zeros((h//4,globals().get('WIDE',8192)//4,3),'f')
    with Pool(int(os.environ.get('HANDS',4))) as p:
        for i,k in p.imap_unordered(one,range(len(R.L)),chunksize=40):
            q=R.L[i]; x,y,w,t=q['x']//4,q['y']//4,q['tw']//4,q['th']//4; g=q.get('g',8)//4; a[y-g:y+t+g,x-g:x+w+g]=np.pad(k,((g,g),(g,g),(0,0)),mode='edge')
    np.save('out/albedo_small.npy',a.astype('f2'))
if __name__=='__main__':
    res=RS
    for q in R.L: q['spec']=V(q['spec'],res=q['spec']['res']*RES.get(q['tag'],1.))
    WD=globals().get('WIDE',8192); h=int(np.ceil(R.pack(WD,res)/512)*512); print('patches',len(R.L),'high',h); P,U,F,K=R.mesh(WD,h); print('points',len(P),'tris',len(F)); os.makedirs('out',exist_ok=True)
    kinds=['solid','cloth','leaf','paper','glow','glass','stain']; tags=[q['tag'] for q in R.L]; t={}
    for i,q in enumerate(R.L): t[q['tag']]=t.get(q['tag'],0)+int((K==i).sum())
    print(t); np.savez('out/geo.npz',P=P,U=U,F=F,K=K,kind=np.array([kinds.index(q['spec']['kind']) for q in R.L]),tag=np.array(tags),smooth=np.array([bool(q['smooth']) for q in R.L])); json.dump(dict(lights=R.lights,high=h,suns=getattr(R,'suns',None),sky=getattr(R,'sky',None),world=getattr(R,'world',None)),open('out/room.json','w'),default=float); small(h)
