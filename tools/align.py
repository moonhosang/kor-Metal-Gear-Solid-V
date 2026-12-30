"""한 장면을 묶은 자막([C=화자]가 붙은 긴 줄)과 같은 대사의 낱줄이 다르게 번역됐으면 묶은 쪽 문장으로 맞춘다. unify.py가 부른다."""
import re, collections
SP = {'snak': 13, 'miller': 15, 'ocelot': 16, 'paz': 27, 'pilot': 28, 'huey': 29, 'isml': 33, 'skll': 37, 'quiet': 53, 'cdtk': 117, 'mmlp': 125, 'eli': 136}
T = re.compile(r'\[[CL]=\d+\]'); N = lambda s: re.sub(r'[\s⏎]+', ' ', T.sub('', s)).strip().lower()
def align(I, O):
    M = collections.defaultdict(collections.Counter); ch = []
    big = {n for n, r in I.items() if n <= 14295 and r[3].count('[C=') >= 3 and r[3].count('$') == O[n].count('$')}
    for n in big:
        E = [N(x) for x in I[n][3].split('$')]; C = []; [C.append(int(m.group(1)) if (m := re.search(r'\[C=(\d+)\]', x)) else (C[-1] if C else 0)) for x in I[n][3].split('$')]; K = [T.sub('', x).strip(' ⏎') for x in O[n].split('$')]
        for a in range(len(E)):
            for b in range(a + 1, min(len(E), a + 6) + 1): M[C[a], ' $ '.join(E[a:b])]['$'.join(K[a:b])] += 1
    for n, r in I.items():
        if n > 14295 or n in big or r[1].startswith(('ene', 'pow', 'cp', 'hqc')): continue
        e = [N(x) for x in r[3].split('$')]; k = M.get((SP.get(r[1], int(r[1][2:]) if re.fullmatch(r'ch\d+', r[1]) else -1), ' $ '.join(e)))
        if not k or len(k) > 1 or sum(len(x) for x in e) < 24: continue
        g = T.match(r[3]); x = next(iter(k))
        if T.findall(r[3]) and len(T.findall(r[3])) > 1: continue
        if O[n].count('$') != x.count('$'): continue
        x = (g.group(0) if g else '') + x
        if N(x) != N(O[n]): ch.append((n, O[n], x)); O[n] = x
    return ch
