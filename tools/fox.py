"""Fox Engine(MGSV TPP PC) 해시와 자료 형식: QAR(.dat), FPK, lng2, subp."""
import struct, zlib, hashlib
import numpy as np
M = (1 << 64) - 1; KM = 0x9ddfea08eb382d69
K0, K1, K2, K3 = 0xc3a5c85c97cb3127, 0xb492b66fbe98f273, 0x9ae16a3b2f90404f, 0xc949d7c7509e6557
# ---------------- CityHash64 v1.0.3
F64 = lambda s, i: int.from_bytes(s[i:i + 8], 'little')
F32 = lambda s, i: int.from_bytes(s[i:i + 4], 'little')
rot = lambda v, n: ((v >> n) | (v << (64 - n))) & M if n else v
mix = lambda v: v ^ (v >> 47)
def h16(u, v):
    a = ((u ^ v) * KM) & M; a ^= a >> 47; b = ((v ^ a) * KM) & M; b ^= b >> 47; return (b * KM) & M
def weak(s, i, a, b):
    w, x, y, z = (F64(s, i + 8 * k) for k in range(4)); a = (a + w) & M; b = rot((b + a + z) & M, 21); c = a; a = (a + x + y) & M; b = (b + rot(a, 44)) & M
    return (a + z) & M, (b + c) & M
def city(s):
    n = len(s)
    if n <= 16:
        if n > 8: a, b = F64(s, 0), F64(s, n - 8); return h16(a, rot((b + n) & M, n)) ^ b
        if n >= 4: return h16(n + (F32(s, 0) << 3), F32(s, n - 4))
        if n: y = s[0] + (s[n >> 1] << 8); z = n + (s[n - 1] << 2); return (mix(((y * K2) & M) ^ ((z * K3) & M)) * K2) & M
        return K2
    if n <= 32:
        a = F64(s, 0) * K1 & M; b = F64(s, 8); c = F64(s, n - 8) * K2 & M; d = F64(s, n - 16) * K0 & M
        return h16((rot((a - b) & M, 43) + rot(c, 30) + d) & M, (a + rot(b ^ K3, 20) - c + n) & M)
    if n <= 64:
        z = F64(s, 24); a = (F64(s, 0) + (n + F64(s, n - 16)) * K0) & M; b = rot((a + z) & M, 52); c = rot(a, 37); a = (a + F64(s, 8)) & M; c += rot(a, 7); a = (a + F64(s, 16)) & M
        vf = a + z; vs = b + rot(a, 31) + c
        a = (F64(s, 16) + F64(s, n - 32)) & M; z = F64(s, n - 8); b = rot((a + z) & M, 52); c = rot(a, 37); a = (a + F64(s, n - 24)) & M; c += rot(a, 7); a = (a + F64(s, n - 16)) & M
        wf = a + z; ws = b + rot(a, 31) + c; r = mix(((vf + ws) * K2 + (wf + vs) * K0) & M); return (mix((r * K0 + vs) & M) * K2) & M
    x = F64(s, n - 40); y = (F64(s, n - 16) + F64(s, n - 56)) & M; z = h16((F64(s, n - 48) + n) & M, F64(s, n - 24))
    v = weak(s, n - 64, n, z); w = weak(s, n - 32, (y + K1) & M, x); x = (x * K1 + F64(s, 0)) & M
    for i in range(0, (n - 1) & ~63, 64):
        x = rot((x + y + v[0] + F64(s, i + 8)) & M, 37) * K1 & M; y = rot((y + v[1] + F64(s, i + 48)) & M, 42) * K1 & M
        x ^= w[1]; y = (y + v[0] + F64(s, i + 40)) & M; z = rot((z + w[0]) & M, 33) * K1 & M
        v = weak(s, i, v[1] * K1 & M, (x + w[0]) & M); w = weak(s, i + 32, (z + w[1]) & M, (y + F64(s, i + 16)) & M); z, x = x, z
    return h16((h16(v[0], w[0]) + mix(y) * K1 + z) & M, (h16(v[1], w[1]) + x) & M)
seeds = lambda s, a, b: h16((city(s) - a) & M, b)
def strcode(t):
    s = t.encode('utf-8'); return seeds(s + b'\0', K2, ((s[0] << 16) + len(s)) & 0xFFFFFFFF if s else 0)
strcode32 = lambda t: strcode(t) & 0xFFFFFFFF
def pathhash(t, cut=True):
    if cut: t = t.split('.')[0]
    meta = True
    if t.startswith('/Assets/'): t = t[8:]; meta = t.startswith('tpptest')
    s = t.lstrip('/').encode(); return (seeds(s, K2, int.from_bytes(s[::-1][:8], 'little')) & ((1 << 50) - 1)) | (meta << 50)
extid = lambda e: pathhash(e, False) & 0x1FFF
def filehash(p):
    p = p.replace('\\', '/'); b, _, e = p.partition('.'); return (extid(e) << 51 if e else 0) | pathhash(b)
# ---------------- QAR
T = (0x41441043, 0x11C22050, 0xD05608C3, 0x532C7319); T1 = (0xBB8ADEDB, 0x65229958, 0x08453206, 0x88121302, 0x4C344955, 0x2C02F10C, 0x4887F823, 0xF3818583)
EM = (T[0], T[0], T[1], T[2], T[3], T[0], T[0], T[1])
def crypt1(d, ver, lo, seed):
    """8바이트 칸마다 열쇠가 바뀌고 88바이트마다 되풀이된다."""
    base = lo + (seed if ver == 2 else 0); sm = seed if ver == 2 else 0; ks = b''
    for b in range(11): k = 2 * ((base + 8 * b // 11) % 4); ks += struct.pack('<Q', (T1[k] | T1[k + 1] << 32) ^ sm)
    n = len(d); return (np.frombuffer(d, 'u1') ^ np.frombuffer((ks * (n // 88 + 1))[:n], 'u1')).tobytes()
def crypt2(d, key):
    n = len(d) // 4; k = (key | ((key ^ 25974) & 0xFFFF) << 16) & 0xFFFFFFFF; add = 278 * key & 0xFFFFFFFF
    if not n: return d
    p = np.full(n, 48828125, 'u4'); p[0] = 1; p = np.cumprod(p, dtype='u4'); g = np.zeros(n, 'u4'); g[1:] = np.cumsum(p[:-1], dtype='u4')
    with np.errstate(over='ignore'): ks = p * np.uint32(k) + g * np.uint32(add)
    return (np.frombuffer(d, '<u4', n) ^ ks).tobytes() + d[n * 4:]
class Qar:
    def __init__(s, path):
        s.path = path; s.f = open(path, 'rb'); h = struct.unpack('<8I', s.f.read(32)); assert h[0] == 0x52415153, 'SQAR 아님'
        s.flags = h[1] ^ T[0]; s.n = h[2] ^ T[1]; s.un = h[3] ^ T[2]; s.end = h[4] ^ T[3]; s.first = h[5] ^ T[0]; s.ver = h[6] ^ T[0]; s.shift = 12 if s.flags & 0x800 else 10
        r = struct.unpack(f'<{2 * s.n}I', s.f.read(8 * s.n)); s.unk = s.f.read(16 * s.un); s.off = []; s.low = []; x = 0xA2C18EC3 if s.ver == 2 else 0
        for i in range(s.n):
            a = r[2 * i] ^ T[(x + 8 * i // 5) % 4 if s.ver == 2 else (i + 8 * i // 5) % 4]; b = r[2 * i + 1] ^ T[(x + (8 * i + 4) // 5) % 4 if s.ver == 2 else (i + (8 * i + 4) // 5) % 4]
            if s.ver == 2: q = b // 256 % 19; x ^= ((a >> q) | (a << (32 - q))) & 0xFFFFFFFF
            s.off.append((b >> 8) << s.shift); s.low.append((b & 255) << 32 | a)
    def head(s, i):
        s.f.seek(s.off[i]); h = [a ^ b for a, b in zip(struct.unpack('<8I', s.f.read(32)), EM)]; u, c = h[3], h[2]          # 실제 파일로 확인: 앞이 저장 크기, 뒤가 푼 크기
        return dict(i=i, hash=h[1] << 32 | h[0], u=u, c=c, md5=struct.pack('<4I', *h[4:]), off=s.off[i])
    def data(s, e):
        s.f.seek(e['off'] + 32); lo = e['hash'] & 0xFFFFFFFF; d = crypt1(s.f.read(e['c']), s.ver, lo, F64(e['md5'], lo % 2 * 8)); m = F32(d, 0) if len(d) >= 8 else 0; e['enc'] = 0
        if m in (0xA0F8EFE6, 0xE3F8EFE6): e['enc'] = m; e['key'] = F32(d, 4); d = crypt2(d[8 if m == 0xA0F8EFE6 else 16:], e['key'])
        return zlib.decompress(d) if e['u'] != e['c'] else d
    def raw(s, e): s.f.seek(e['off']); return s.f.read(32 + e['c'])
# ---------------- FPK
def fpkcrypt(name, d):
    b = name.replace('\\', '/').split('/')[-1].lower().encode(); h = seeds(b + b'\0', K2, ((b[0] << 16) + len(b)) & 0xFFFFFFFF) & 0xFFFFFFFFFFFF
    k = bytearray((~h & M).to_bytes(8, 'little')); o = bytearray(len(d) - 1)
    for i in range(len(d) - 1): k[i & 7] ^= d[i + 1]; o[i] = k[i & 7]
    return bytes(o[:-1]) if o and o[-1] == 0 else d
def fpk(d, want=None):
    """→ (종류, [이름, 내용], [참조 이름])"""
    assert d[:4] == b'foxf' and d[4:6] == b'pk'; n, r = struct.unpack_from('<2I', d, 0x24); F = []; R = []
    for i in range(n):
        o, _, z, _, no, _, nl = struct.unpack_from('<7I', d, 0x30 + 48 * i); nm = d[no:no + nl].decode('latin1'); x = d[o:o + z] if want is None or want(nm) else b''
        F.append((nm, fpkcrypt(nm, x) if x and x[0] in (0x1B, 0x1C) else x))
    for i in range(r): no, _, nl, _ = struct.unpack_from('<4I', d, 0x30 + 48 * n + 16 * i); R.append(d[no:no + nl].decode('latin1'))
    return d[6], F, R
# ---------------- 글과 자막
def lng_read(d):
    assert d[:4] == b'LANG'; e = '<' if d[8:10] == b'LE' else '>'; ver, _, n, vo, ko = struct.unpack_from(e + 'I4sIII', d, 4); o = []
    for i in range(n): k, p = struct.unpack_from(e + '2I', d, ko + 8 * i); q = vo + p; o.append((k, struct.unpack_from(e + 'H', d, q)[0], d[q + 2:d.index(b'\0', q + 2)].decode('utf-8')))
    return ver, e, o
def subp_read(d):
    m, n = struct.unpack_from('<2H', d); O = []                       # 둘째 바이트는 언어: 0 일, 1 영, 2 불, 3 이, 4 독, 5 서, 6 포, 7 러
    assert m & 255 in (0x12, 0x13, 0x1b)
    for i in range(n):
        k, p = struct.unpack_from('<2I', d, 4 + 8 * i); mg, tc, pr, l1, l2, ch, fl = struct.unpack_from('<HBB4H', d, p); assert mg == 0x4C01
        O.append(dict(id=k, pr=pr, add=l2 - l1, ch=ch, fl=fl, t=[struct.unpack_from('<2H', d, p + 12 + 4 * j) for j in range(tc)], raw=d[p + 12 + 4 * tc:p + 12 + 4 * tc + l1]))
    return O
if __name__ == '__main__':
    for t, v in (('key_poster_3500', 4191827342), ('cassette_001', 1424049156), ('mb_sortie_mode_fob', 1702400502), ('announce_find_plant', 532403241)): print(t, strcode32(t) == v)
    x = bytes(range(256)) * 3; assert crypt1(crypt1(x, 2, 7, 12345678901), 2, 7, 12345678901) == x and crypt2(crypt2(x, 99), 99) == x
    ks = (99 | ((99 ^ 25974) & 0xFFFF) << 16) & 0xFFFFFFFF; z = b''
    for i in range(50): z += struct.pack('<I', ks); ks = (278 * 99 + 48828125 * ks) & 0xFFFFFFFF
    print('crypt2', crypt2(bytes(200), 99) == z)
