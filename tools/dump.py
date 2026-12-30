import sys,time,pickle,collections; sys.path.insert(0,'tools'); import fox
G='D:/SteamLibrary/steamapps/common/MGS_TPP/master/'; n=sys.argv[1]; A,Bn=int(sys.argv[2]),int(sys.argv[3]); t=time.time(); q=fox.Qar(G+n); ty={fox.extid('fpk'),fox.extid('fpkd')}; ext=collections.Counter(); out=[]; err=0
W=('.subp','.lng2','.lng','.ffnt','.fnt')
for i in range(A,q.n,Bn):
    e=q.head(i); x=e['hash']>>51
    if x==fox.extid('subp') or x==fox.extid('ffnt'): out.append((n,e['hash'],None,q.data(e))); continue
    if x not in ty: continue
    try: k,F,R=fox.fpk(q.data(e),lambda m:m.lower().endswith(W))
    except Exception as z: err+=1; continue
    for nm,d in F:
        ext[nm.rsplit('.',1)[-1]]+=1
        if d: out.append((n,e['hash'],nm,d))
pickle.dump(out,open(f'work/dump_{n.replace("/","_")}_{A}.pkl','wb')); print(n,A,'건',len(out),'오류',err,round(time.time()-t),'초',ext.most_common(8) if A==0 else '',flush=True)
