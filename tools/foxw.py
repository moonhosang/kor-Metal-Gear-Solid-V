"""fox.py의 짝: FPK, lng, subp, ffnt, QAR 쓰기"""
import struct, zlib, hashlib
import fox
al = lambda b, n: b + b'\0' * (-len(b) % n)
def fpk_replace(d, new):
    """이름이 new에 있는 파일만 갈아 끼운 FPK. 나머지는 바이트 그대로(암호화된 것도 그대로)"""
    n, r = struct.unpack_from('<2I', d, 0x24); E = [list(struct.unpack_from('<8I', d, 0x30 + 48 * i)) for i in range(n)]; first = min([e[0] for e in E if e[2]] or [len(d)])
    o = bytearray(d[:first]); done = set()
    for i in sorted(range(n), key=lambda i: E[i][0]):
        e = E[i]; nm = d[e[4]:e[4] + e[6]].decode('latin1'); x = d[e[0]:e[0] + e[2]]
        if nm in new: x = new[nm]; done.add(nm)
        o += b'\0' * (-len(o) % 16); struct.pack_into('<4I', o, 0x30 + 48 * i, len(o), 0, len(x), 0); o += x
    o += b'\0' * (-len(o) % 16); struct.pack_into('<I', o, 0x0A, len(o)); assert done == set(new); return bytes(o)
def lng_write(src, f):
    """f(key, 글) → 새 글. 항목 순서, 색, 버전은 원본 그대로"""
    ver, e, R = fox.lng_read(src); vo, ko = struct.unpack_from(e + '2I', src, 16); vals = bytearray(); at = {}; K = []
    old = [struct.unpack_from(e + '2I', src, ko + 8 * i) for i in range(len(R))]
    for i in sorted(range(len(R)), key=lambda i: old[i][1]):
        if old[i][1] not in at: at[old[i][1]] = len(vals); k, c, t = R[i]; vals += struct.pack(e + 'H', c) + f(k, t).encode('utf-8') + b'\0'
    vals = al(bytes(vals), 4); return src[:16] + struct.pack(e + '2I', vo, vo + len(vals)) + src[24:vo] + vals + b''.join(struct.pack(e + '2I', k, at[p]) for k, p in old)
def subp_write(src, f, lang=None):
    """f(id, 원문 바이트, 시각) → 새 글(str), (새 글, 새 시각), 또는 None(그대로)"""
    R = fox.subp_read(src); n = len(R); pos = 4 + 8 * n; idx = b''; body = b''
    for r in R:
        t = f(r['id'], r['raw'], r['t']); t, tm = t if isinstance(t, tuple) else (t, r['t']); raw = r['raw'] if t is None else t.encode('utf-8') + b'\0'; idx += struct.pack('<2I', r['id'], pos + len(body))
        body += struct.pack('<HBB4H', 0x4C01, len(tm), r['pr'], len(raw), len(raw) + r['add'], r['ch'], r['fl']) + b''.join(struct.pack('<2H', *x) for x in tm) + raw
    return bytes([src[0], src[1] if lang is None else lang]) + src[2:4] + idx + body
def qar_entry(q, e, data):
    """원래 항목과 같은 방식(압축, 암호)으로 새 내용을 싼다"""
    hd = b''; lo = e['hash'] & 0xFFFFFFFF; q.data(e); comp = e['u'] != e['c']; u = len(data)
    if comp: data = zlib.compress(data, 9)
    if e['enc']:
        k = e['key']; data = fox.crypt2(data, k); hd = struct.pack('<2I', e['enc'], k) + (struct.pack('<2I', u, u) if e['enc'] == 0xE3F8EFE6 else b'')
        if comp: raise ValueError('암호와 압축이 함께 쓰인 항목')
        u += len(hd)
    data = hd + data; c = len(data)
    if not comp: u = c
    elif u == c: raise ValueError('우연히 같은 크기')
    m = hashlib.md5(data).digest(); h = [lo, e['hash'] >> 32, c, u, *struct.unpack('<4I', m)]
    return struct.pack('<8I', *[a ^ b for a, b in zip(h, fox.EM)]) + fox.crypt1(data, q.ver, lo, fox.F64(m, lo % 2 * 8))
def qar_patch(q, new):
    """new {항목 번호: 내용} → (덮어쓸 자리 [(위치, 바이트)], 덧붙일 바이트, 원래 길이)"""
    q.f.seek(0, 2); size = q.f.tell(); q.f.seek(0); head = bytearray(q.f.read(32 + 8 * q.n)); sh = 1 << q.shift; tail = b'\0' * (-size % sh); T = fox.T
    for i, d in sorted(new.items()):
        e = q.head(i); tail = al(tail, 1) + b'\0' * (-(size + len(tail)) % sh); at = size + len(tail); b = (at >> q.shift) << 8 | q.low[i] >> 32; assert q.ver == 1
        struct.pack_into('<I', head, 32 + 8 * i + 4, b ^ T[(i + (8 * i + 4) // 5) % 4]); tail += qar_entry(q, e, d)
    tail += b'\0' * (-(size + len(tail)) % sh); struct.pack_into('<I', head, 16, ((size + len(tail)) >> q.shift) ^ T[3]); return bytes(head), tail, size
def ffnt_write(src, G, tex, lw, lh):
    """G [(문자, x, y, w, h, 겹, 폭, 왼쪽, 위)], tex 1바이트 화소(겹마다 1비트), 크기 2^lw × 2^lh"""
    go, = struct.unpack_from('<I', src, 20); u1, u2, _, _, u3 = struct.unpack_from('<ihhii', src, go); fo, = struct.unpack_from('<I', src, 32); fu = struct.unpack_from('<4i', src, fo); assert len(tex) == 1 << (lw + lh)
    g = al(b''.join(struct.pack('<ihhBBBBBbhi', *x, 0, 0) for x in sorted(G)), 16); gl = struct.pack('<ihhii', u1, u2, len(G), len(g), u3) + g; fo2 = 48 + len(gl)
    return src[:16] + b'GLYP' + struct.pack('<2I', 48, len(gl)) + b'FTDT' + struct.pack('<2I', fo2, len(tex) + 16) + src[40:48] + gl + struct.pack('<4i', 8 << 24 | lh << 16 | lw << 8, len(tex), *fu[2:]) + tex
if __name__ == '__main__':
    import pickle, collections
    c = collections.Counter()
    for f in ('data1.dat', '0_00.dat'):
        for n, h, nm, d in pickle.load(open(f'work/dump_{f}_0.pkl', 'rb')):
            if d[:2] == b'\x01L': continue
            if d[:4] == b'LANG': c['lng', lng_write(d, lambda k, t: t) == d] += 1
            elif d[:4] == b'FXFT': c['ffnt 길이', len(d)] += 1
            elif d[0] in (0x12, 0x13, 0x1b): c['subp', subp_write(d, lambda i, r, t: None) == d] += 1
    print(c); G = 'D:/SteamLibrary/steamapps/common/MGS_TPP/master/'
    for f in ('data1.dat', '0/00.dat'):
        q = fox.Qar(G + f); r = collections.Counter(); q.f.seek(0, 2); print(f, '끝', q.f.tell(), q.end << q.shift)
        for i in range(0, q.n, 7):
            e = q.head(i); d = q.data(e); x = qar_entry(q, e, d); r['같음' if x == q.raw(e) else '압축만 다름' if e['u'] != e['c'] else '다름'] += 1
        print(r)
