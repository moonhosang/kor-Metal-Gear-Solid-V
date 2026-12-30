"""번역(tr/out)을 게임 파일에 넣을 덧붙임 자료(build/*.pkl)로 만든다. python build.py [dat…]  영어 자리와 일본어 자리 둘 다 한국어로 바꾼다"""
import sys, os, re, pickle, glob, collections, subprocess, time
sys.path.insert(0, 'tools'); import fox, foxw
G = 'D:/SteamLibrary/steamapps/common/MGS_TPP/master/'; BK = 'backup/game/'; DATS = ['data1.dat', '0/00.dat', 'chunk0.dat', 'chunk2.dat', 'chunk3.dat', 'chunk4.dat']
esc = lambda s: s.replace('\r\n', '⏎').replace('\n', '⏎').replace('\t', ' ')
ruby = lambda s: re.sub(r'<I=R=([^|>]*)\|([^>]*)>', r'\1《\2》', s)
S_ = lambda t: t.decode('utf-8') if isinstance(t, bytes) else t
def prepare():
    F = pickle.load(open('work/eng.pkl', 'rb')); J, L = pickle.load(open('work/pairs.pkl', 'rb')); K = pickle.load(open('tr/key.pkl', 'rb')); O = {}
    for p in ['work/ko.tsv']:
        for l in open(p, encoding='utf-8'):
            r = l.rstrip('\n').split('\t')
            if len(r) == 2: O[int(r[0])] = r[1]
    KO = {k: O[n] for n, k in K.items() if n in O}; sub = {}; byen = {}
    for v in F.values():
        for i, e in v.items():
            en = esc(e['raw'].rstrip(b'\0').decode('latin1')); k = KO.get(('S', en, ruby(esc(J.get(i, '')))))
            if k: byen[i, e['raw']] = k; sub.setdefault(i, (k, e['t']))
    menu = {}; any_ = {}
    for nm, V in L.items():
        if not re.search(r'\.eng\.lng2?$', nm): continue
        jd = {}; [jd.update({k: S_(t) for k, _, t in r}) for r in L.get(nm.replace('.eng.', '.jpn.'), {}).values()]
        for r in V.values():
            for k, _, t in r:
                x = KO.get(('M', esc(S_(t)), esc(jd.get(k, '')))); 
                if x: menu[nm, k] = x; menu[nm, k, S_(t)] = x
    pickle.dump((sub, byen, menu), open('build/tr.pkl', 'wb')); print('번역', len(O), '/', len(K), '자막', len(sub), '메뉴', len(menu))
FM = lambda t: re.findall(r'%[-0-9.]*[a-z]', t)
def jpform(k, jp):
    """일본어판은 %s와 %d의 순서나 개수가 다른 문장이 있다. 순서가 틀리면 게임이 멎을 수 있으므로 일본어 순서로 바꾼다"""
    a, b = FM(k), FM(jp)
    if a == b: return k
    if a == ['%s', '%d'] and b == ['%d', '%d']: k = '%d월 %d일'
    elif a == ['%s'] and not b: k = k.replace('%s', '')
    elif not a and b == ['%s'] and k.count('/') == 1: k = k.replace('/', '/%s')
    elif sorted(a) == sorted(b) and '[%s]' in k: k = '[%s]에서 ' + re.sub(r': \[%s\]|\[%s\]에서 ', '', k)
    assert FM(k) == b, (k, jp); return k
def nl(k, src): return k.replace('⏎', '\r\n' if b'\r\n' in src or b'\n' not in src else '\n')
def one(n):
    t0 = time.time(); sub, byen, menu = pickle.load(open('build/tr.pkl', 'rb')); q = fox.Qar((BK if os.path.exists(BK + n) else G) + n); ty = {fox.extid('fpk'), fox.extid('fpkd')}; st = collections.Counter(); new = {}
    JA = {int(a): b for a, b in (l.rstrip('\n').split('\t') for l in open('work/ko_jaonly.tsv', encoding='utf-8'))}      # 영어판은 빈칸이고 일본어판에만 있는 대사
    want = lambda m: re.search(r'\.(eng|jpn)\.lng2?$', m) or ('/EngText/' in m or '/JpnText/' in m) and m.endswith('.subp')
    def dosub(d):
        if d[0] not in (0x12, 0x13, 0x1b) or d[1] > 1: return None
        def f(i, raw, tm):
            k = byen.get((i, raw)) if d[1] else None; e = sub.get(i)
            if not k and e: k = e[0]
            if d[1] == 0 and i in JA and not k: return JA[i], tm
            if not k: st['자막 원문 유지'] += bool(raw.strip(b' \0')); return None
            st['자막'] += 1
            if k.count('$') != raw.count(b'$') and e: st['시각 바꿈'] += 1; tm = e[1]
            return nl(k, raw), tm
        return foxw.subp_write(d, f, int(os.environ['SUBLANG']) if 'SUBLANG' in os.environ and d[1] == 1 else None)   # SUBLANG: 영어 자막 파일의 언어 표시를 바꿔 시험할 때
    def dolng(d, nm):
        e = nm.replace('.jpn.', '.eng.'); isj = '.jpn.' in nm
        def f(k, t):
            x = (None if isj else menu.get((e, k, S_(t)))) or menu.get((e, k)); st['메뉴' if x else '메뉴 원문 유지'] += 1
            if x and isj: x = jpform(x, S_(t))
            return x.replace('⏎', '\r\n' if '\r\n' in S_(t) else '\n') if x else S_(t)
        return foxw.lng_write(d, f)
    if n == 'data1.dat':
        import mkfont; I = {q.head(i)['hash']: i for i in range(q.n)}; P = lambda x: I[fox.filehash('/Assets/tpp/font/' + x + '.ffnt')]; 
        for x, w in (('font_def_ltn', 470), ('font_def_jp', 470), ('LatinFont', 400), ('KanjiFont', 400)): new[P(x)] = mkfont.make(q.data(q.head(P(x))), w)[0]
    names = pickle.load(open('build/where.pkl', 'rb'))
    for i in range(q.n):
        e = q.head(i); x = e['hash'] >> 51
        if (n, e['hash']) not in names: continue
        if x == fox.extid('subp'):
            r = dosub(q.data(e))
            if r: new[i] = r
        elif x in ty:
            d = q.data(e); F = {}
            for nm, y in fox.fpk(d, want)[1]:
                if y and want(nm):
                    r = dolng(y, nm) if y[:4] == b'LANG' else dosub(y)
                    if r: F[nm] = r
            if F: new[i] = foxw.fpk_replace(d, F)
    h, t, s = foxw.qar_patch(q, new); pickle.dump(new, open('build/' + n.replace('/', '_') + '.new.pkl', 'wb')); pickle.dump((h, t, s), open('build/' + n.replace('/', '_') + '.pkl', 'wb')); print(n, '항목', len(new), f'덧붙임 {len(t)/1e6:.1f}MB', dict(st), round(time.time() - t0), '초', flush=True)
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'one': one(sys.argv[2]); sys.exit()
    os.makedirs('build', exist_ok=True); prepare()
    if not os.path.exists('build/where.pkl'):
        W = set()
        for p in glob.glob('work/dump_*.pkl'): W |= {(n, h) for n, h, nm, d in pickle.load(open(p, 'rb')) if d[:4] == b'LANG' and re.search(r'\.(eng|jpn)\.lng', nm or '') or d[0] in (0x12, 0x13, 0x1b) and d[1] < 2}
        pickle.dump(W, open('build/where.pkl', 'wb'))
    ps = [subprocess.Popen([sys.executable, '-X', 'utf8', 'tools/build.py', 'one', n]) for n in (sys.argv[1:] or DATS)]
    sys.exit(max(p.wait() for p in ps))
