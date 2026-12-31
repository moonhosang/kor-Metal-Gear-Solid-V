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
RES = '/Assets/tpp/ui/GraphAsset/Common/data/'                                # chunk0.dat의 상주 UI 묶음. 글자 스타일마다 어느 글꼴로 그릴지 적은 표가 들어 있다
def fontstyles(b):
    """영문만 그려 둔 그림 글꼴(Font_KJP_*, Font_RodinProN)에 묶인 글자 스타일을 게임 글꼴(한글 있음)로 돌린다.
    그림 글꼴에는 한글이 없어 게임오버, 미션 실패, 미션 크레딧, 장비 정보처럼 이 스타일을 쓰는 화면에서 글자가 통째로 사라진다.
    게임의 아랍어용 표가 쓰는 방법 그대로 글꼴 파일과 그림 경로를 비운다. 숫자 전용(cmn-num)과 아랍어, 러시아어용 표는 두고, 크기는 바꾸지 않는다"""
    import struct; o = bytearray(b); n, so = struct.unpack_from('<2I', b, 8); st = {}; p = so; E = {}; q = 32; c = 0; none = fox.strcode('') & 0xFFFFFFFFFFFF
    while p + 12 <= len(b):
        h, l = struct.unpack_from('<QI', b, p)
        if not h: break
        st[h] = b[p + 12:p + 12 + l].decode('latin1'); p += 12 + l
    for _ in range(n):
        ad, = struct.unpack_from('<Q', b, q + 10); cl, k = struct.unpack_from('<QH', b, q + 28); P = {}; r = q + 64
        for _ in range(k): nm, ty, ct, cnt, vo, sz = struct.unpack_from('<Q2B3H', b, r); P[st[nm]] = (r + vo, cnt); r += sz
        E[ad] = st[cl], P; q += struct.unpack_from('<I', b, q + 44)[0]
    val = lambda P, k: st.get(struct.unpack_from('<Q', b, P[k][0])[0], '')
    for cl, P in E.values():
        if cl != 'UiFontGroupData' or val(P, 'name').endswith(('_ara', '_rus', '_rus_old')): continue
        for a in struct.unpack_from('<%dQ' % P['fonts'][1], b, P['fonts'][0]):
            F = E[a][1]
            if not val(F, 'fontFile') or val(F, 'fontName').startswith('cmn-num'): continue
            struct.pack_into('<Q', o, F['fontFile'][0], none); struct.pack_into('<Q', o, F['texturePath'][0], none); struct.pack_into('<f', o, F['textSpace'][0], 0.0); c += 1
    return bytes(o), c
# 게임은 자막 바이트를 현재 자막 언어에 따라 해석한다. 영어면 서유럽 문자로 읽어 한글이 깨지므로(자막 파일의 언어 표시를 바꿔도 같음), 게임 언어가 영어일 때 자막만 일본어 자리의 파일을 읽게 한다.
# 시작 스크립트에 넣으면 그 뒤에 저장된 언어 설정이 덮어쓴다. 미션이나 체크포인트를 불러올 때마다 도는 TppMain.OnAllocate에 넣는다. 같은 스크립트가 data1.dat에도 있지만 업데이트인 0/00.dat 것이 쓰인다.
LUA = {'0/00.dat': {0x18e10689e378c3f3: ('function e.OnAllocate(n)', 'function e.OnAllocate(n)if AssetConfiguration.GetDefaultCategory"Language"=="eng"then SubtitlesCommand.SetLanguage"jpn"end ')}}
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
        return foxw.subp_write(d, f)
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
    for h, (a, b) in LUA.get(n, {}).items():
        i, = [i for i in range(q.n) if q.head(i)['hash'] == h]; d = q.data(q.head(i)); assert d.count(a.encode()) == 1; new[i] = d.replace(a.encode(), b.encode()); st['스크립트'] += 1
    if n == 'chunk0.dat':
        i = next(i for i in range(q.n) if q.head(i)['hash'] == 0xed52be0ae4bf5141); assert i not in new; d = q.data(q.head(i)); F = {}
        for nm, y in fox.fpk(d, lambda m: m.startswith(RES) and m.endswith('_art.fox2'))[1]:
            if y and nm.startswith(RES):
                r, c = fontstyles(y)
                if c: F[nm] = r; st['글자 스타일'] += c
        new[i] = foxw.fpk_replace(d, F)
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
