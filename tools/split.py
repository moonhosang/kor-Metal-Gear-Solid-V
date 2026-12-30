import sys,pickle,collections,re; sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__))); import fox
F=pickle.load(open('work/eng.pkl','rb')); H={fox.strcode(x)&0xffffffff:x for x in open('work/names.txt',encoding='utf-8').read().split()}; J,L=pickle.load(open('work/pairs.pkl','rb'))
SP={}; c=collections.defaultdict(collections.Counter)
for v in F.values():
    for i,e in v.items():
        if i in H and '_0_' in H[i]: c[e['ch']][H[i].split('_0_')[1]]+=1
SP={k:x.most_common(1)[0][0] for k,x in c.items()}; SP.update({53:'quiet',172:'c172'})
esc=lambda s:s.replace('\r\n','⏎').replace('\n','⏎').replace('\t',' ')
fsz={f:len(v) for f,v in F.items()}; U=collections.OrderedDict()
for f in sorted(F,key=lambda f:fsz[f]):
    for i,e in F[f].items():
        en=esc(e['raw'].rstrip(b'\0').decode('latin1'))
        if not en.strip(): continue
        jp=re.sub(r'<I=R=([^|>]*)\|([^>]*)>',r'\1《\2》',esc(J.get(i,''))); k=(en,jp); lb=H.get(i,'')
        s=((0,lb) if lb else (1,f'{fsz[f]:05d}{f[-6:]}_{e["ch"]:03d}'))
        if k not in U or s<U[k][0]: U[k]=(s,SP.get(e['ch'],f'ch{e["ch"]}'),lb.split('_0_')[0])
sub=sorted(((v[0],k,v[1],v[2]) for k,v in U.items()),key=lambda z:(z[0],z[1]))
M=collections.OrderedDict()
for nm in sorted(L):
    m=re.search(r'\.eng\.lng2?$',nm)
    if not m: continue
    jn=nm.replace('.eng.','.jpn.'); jd={}
    for r in L.get(jn,{}).values(): jd.update({k:t for k,_,t in r})
    for r in L[nm].values():
        for k,_,t in r:
            t=t.decode('utf-8') if isinstance(t,bytes) else t; j=jd.get(k,''); j=j.decode('utf-8') if isinstance(j,bytes) else j
            if re.search(r'[A-Za-z]',t): M.setdefault((esc(t),esc(j)),nm.split('/')[-1].split('.')[0])
print('자막',len(sub),sum(len(k[1][0]) for k in sub),'메뉴',len(M),sum(len(k[0]) for k in M)); print(collections.Counter(M.values()).most_common(40)); print(SP)
rows=[('S',k,s,l) for _,k,s,l in sub]; key={}; idx=0
def out(pre,rows,lim):
    global idx; b=[]; z=0; n=0
    def fl():
        nonlocal b,z,n
        if b: n+=1; open(f'tr/in/{pre}{n:02d}.tsv','w',encoding='utf-8',newline='\n').write('\n'.join(b)+'\n'); print(pre,n,len(b),z)
        b=[]; z=0
    for t,k,s,l in rows:
        idx+=1; key[idx]=(t,)+k; b.append(f'{idx}\t{s}\t{l}\t{k[0]}\t{k[1]}'); z+=len(k[0])
        if z>lim: fl()
    fl()
out('s',rows,100000); out('m',[('M',k,v,'') for k,v in M.items()],100000)
pickle.dump(key,open('tr/key.pkl','wb'))
