import sys,pickle,glob,collections; sys.path.insert(0,'tools'); import fox
F=pickle.load(open('work/eng.pkl','rb'))
J={}; bad=0; lang=collections.Counter(); L=collections.defaultdict(dict); names=collections.Counter()
for f in glob.glob('work/dump_*.pkl'):
    for n,h,nm,d in pickle.load(open(f,'rb')):
        if d[:4]==b'LANG':
            try: v,e,r=fox.lng_read(d)
            except Exception as x: bad+=1; continue
            key=nm or hex(h); names['.'.join(key.rsplit('/')[-1].split('.')[1:])]+=1
            L[key][(n,hash(d))]=r
        elif nm is None or '.subp' in str(nm):
            try:
                if d[1]==0:
                    for x in fox.subp_read(d): J.setdefault(x['id'],x['raw'].rstrip(b'\0').decode('utf-8','replace'))
                lang[d[1]]+=1
            except Exception: bad+=1
E={i:e for v in F.values() for i,e in v.items()}
print('영어',len(E),'일본어',len(J),'짝',len(set(E)&set(J)),'오류',bad,lang); print(names.most_common(30)); print(len(L),list(L)[:12])
diff=collections.defaultdict(set); [diff[i].add(e['raw']) for v in F.values() for i,e in v.items()]; print('같은 id 다른 영어',sum(len(s)>1 for s in diff.values()))
pickle.dump((J,dict(L)),open('work/pairs.pkl','wb'))
u=collections.defaultdict(list); [u[(E[i]['raw'],J.get(i))].append(i) for i in E]; print('고유 짝',len(u),'영어 글자',sum(len(k[0]) for k in u),'일본어 글자',sum(len(k[1] or '') for k in u))
