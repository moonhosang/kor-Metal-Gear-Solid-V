"""build/*.new.pkl(새 항목 내용)을 '게임 원본과의 차이'로 바꿔 work/payload.bin에 담는다. 원본 내용은 들어가지 않는다.
차이 = (새 바이트 길이, 복사 위치, 복사 길이)의 나열. 복사 위치가 원본 길이보다 크면 앞서 나온 새 바이트 모음(pool)에서 가져온다."""
import sys, struct, zlib, hashlib, pickle; sys.path.insert(0, 'tools'); import fox, build
B = 16; S = 4; pool = bytearray(); PI = {}
def ext(a, j, b, i):
    n = 0; m = min(len(a) - j, len(b) - i); st = 256
    while n < m:
        k = min(st, m - n)
        if a[j + n:j + n + k] == b[i + n:i + n + k]: n += k; st *= 2
        elif k == 1: break
        else: st = max(1, k // 2)
        if st == 1 and n < m and a[j + n] != b[i + n]: break
    return n
def delta(a, b):
    idx = {}; [idx.setdefault(a[i:i + B], i) for i in range(0, len(a) - B + 1, S)]; ops = []; lit = bytearray(); i = 0; near = 0
    def flush(j, n):
        p = len(pool); pool.extend(lit); [PI.setdefault(bytes(pool[x:x + B]), x) for x in range(max(0, (p - B) // S * S), len(pool) - B + 1, S)]; ops.append((bytes(lit), j, n)); lit.clear()
    while i < len(b):
        k = b[i:i + B]; j = None; src = a; base = 0
        if len(k) == B:
            if 0 <= near + i <= len(a) - B and a[near + i:near + i + B] == k: j = near + i
            else:
                j = idx.get(k)
                if j is None: j = PI.get(k); src = pool; base = len(a)
        if j is None: lit.append(b[i]); i += 1; continue
        n = ext(src, j, b, i); bk = 0
        while lit and j > 0 and src[j - 1] == lit[-1] and bk < S: lit.pop(); j -= 1; i -= 1; n += 1; bk += 1
        if src is a: near = j - i
        flush(j + base, n); i += n
    flush(0, 0); return ops
def apply(a, ops, P):
    o = bytearray()
    for l, j, n in ops: P += l; o += l; o += a[j:j + n] if j < len(a) else P[j - len(a):j - len(a) + n]
    return bytes(o)
if __name__ == '__main__':
    out = []; P = bytearray(); lits = bytearray(); st = 0
    raw = struct.pack('<I', len(build.DATS))
    for n in build.DATS:
        new = pickle.load(open('build/' + n.replace('/', '_') + '.new.pkl', 'rb')); q = fox.Qar(build.G + n); q.f.seek(0, 2); size = q.f.tell(); hl = 32 + 8 * q.n; q.f.seek(0); hd = q.f.read(hl); e = n.encode()
        raw += struct.pack('<I', len(e)) + e + struct.pack('<qI', size, hl) + hashlib.sha1(hd).digest() + struct.pack('<I', len(new)); t = 0
        for i, d in sorted(new.items()):
            h = q.head(i); a = q.data(h); ops = delta(a, d); assert apply(a, ops, P) == d; assert h['enc'] in (0, 0xE3F8EFE6)
            raw += struct.pack('<IQI', i, h['hash'], h['u'] != h['c']) + hashlib.sha1(a).digest() + hashlib.sha1(d).digest() + struct.pack('<I', len(ops)) + b''.join(struct.pack('<3I', len(l), j, c) for l, j, c in ops) + b''.join(l for l, _, _ in ops); t += sum(len(l) for l, _, _ in ops)
        print(n, len(new), '새 바이트', t, flush=True)
    assert P == pool; z = zlib.compressobj(9, zlib.DEFLATED, -15); z = z.compress(raw) + z.flush(); open('work/payload.bin', 'wb').write(z); print('payload', len(z) // 1024, 'KB, 펼치면', len(raw) // 1024, 'KB')
