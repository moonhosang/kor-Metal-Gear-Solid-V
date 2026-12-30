"""번역 검사: python qa.py <묶음이름…>  빠짐·꼬리표·$ 수·줄바꿈·한글 없음 확인"""
import sys,re,os
TAG=re.compile(r'\[C=\d+\]|<[^>|]*[|>]|%[-0-9.]*[a-z]|\{[^}]*\}')
def rd(p): return [l.rstrip('\n').split('\t') for l in open(p,encoding='utf-8') if l.strip()]
KS=set(bytes([a,b]).decode('euc-kr') for a in range(0xB0,0xC9) for b in range(0xA1,0xFF))
def check(b):
    I={r[0]:r for r in rd(f'tr/in/{b}.tsv')}; O={}; E=[]
    src=os.environ.get('SRC',f'tr/out/{b}.tsv')
    if os.path.exists(src):
        for r in rd(src):
            if src.endswith('ko.tsv') and r[0] not in I: continue
            if len(r)!=2 or r[0] not in I: E.append(('형식',r[:3])); continue
            if r[0] in O and O[r[0]]!=r[1]: E.append(('중복 번호',r))
            O[r[0]]=r[1]
    miss=[n for n in I if n not in O]
    for n,k in O.items():
        en,jp=I[n][3],I[n][4] if len(I[n])>4 else ''
        if en.count('$')!=k.count('$'): E.append(('$ 수',n,en.count('$'),k.count('$')))
        if sorted(TAG.findall(en))!=sorted(TAG.findall(k)) : E.append(('꼬리표',n,TAG.findall(en)[:4],TAG.findall(k)[:4]))
        if not k.strip(): E.append(('빈 번역',n))
        if re.search('[぀-ヿ一-鿿]',k): E.append(('일본어·한자',n,k[:40]))
        x=[c for c in k if '가'<=c<='힣' and c not in KS]
        if x: E.append(('글꼴에 없는 한글',n,''.join(x)))
        if max(map(len,re.split(r'⏎|\$',TAG.sub('',k))),default=0)>46 and max(map(len,re.split(r'⏎|\$',TAG.sub('',en))),default=0)<=60 and b[0]=='s': E.append(('긴 줄',n,k[:50]))
    print(b,'번역',len(O),'/',len(I),'빠짐',len(miss),miss[:5],'문제',len(E)); [print('  ',*e) for e in E[:int(os.environ.get('N','40'))]]
    return not miss and not E
if __name__=='__main__': sys.exit(0 if all([check(b) for b in sys.argv[1:]]) else 1)
