"""게임 글꼴에 한글을 더한다. 원본 글자와 그림은 자리까지 그대로 두고(배포본에 원본 글꼴 조각이 들어가지 않게), 1024x1024로 늘린 빈 곳에 Noto Sans KR을 1비트로 그린다."""
import sys, struct; import numpy as np; from PIL import Image, ImageDraw, ImageFont
import fox, foxw
def parse(d):
    go, = struct.unpack_from('<I', d, 20); fo, = struct.unpack_from('<I', d, 32); gc, = struct.unpack_from('<h', d, go + 6); r = struct.unpack_from('<4B', d, fo); sz, = struct.unpack_from('<I', d, fo + 4)
    return [struct.unpack_from('<ihhBBBBBb', d, go + 16 + 20 * i) for i in range(gc)], np.frombuffer(d[fo + 16:fo + 16 + sz], 'u1').reshape(1 << r[2], 1 << r[1])
KS = [bytes([a, b]).decode('euc-kr') for a in range(0xB0, 0xC9) for b in range(0xA1, 0xFF)]
PUN = '~°©®―～：！？·…‘’“”—–※→←↑↓○●◎◇◆□■△▲▽▼★☆℃×÷±「」『』〈〉《》【】'
TTF = 'C:/Windows/Fonts/NotoSansKR-VF.ttf'
def make(src, weight, ratio=1.30, cut=118):
    """ratio: 한글 '한'의 높이 / 영문 'H'의 높이"""
    G, T = parse(src); have = {g[0] for g in G}; H = next(g for g in G if g[0] == ord('H')); hh = H[4]; mid = H[8] + hh / 2
    def font(s): f = ImageFont.truetype(TTF, s); f.set_variation_by_axes([weight]); return f
    size = min(range(16, 80), key=lambda s: abs((lambda b: b[3] - b[1])(font(s).getbbox('한', anchor='ls')) - ratio * hh)); f = font(size)
    p = f.getbbox('한', anchor='ls'); base = mid - (p[1] + p[3]) / 2; cells = []; miss = []
    for c in dict.fromkeys(KS + list(PUN)):
        if ord(c) in have: continue
        b = f.getbbox(c, anchor='ls'); im = Image.new('L', (b[2] - b[0] + 2, b[3] - b[1] + 2)); ImageDraw.Draw(im).text((1 - b[0], 1 - b[1]), c, font=f, fill=255, anchor='ls'); m = np.array(im) > cut
        if not m.any(): miss.append(c); continue
        ys, xs = np.nonzero(m); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; cells.append((ord(c), m.astype('u1'), round(f.getlength(c)), max(0, b[0] - 1 + int(xs.min())), round(base + b[1] - 1 + int(ys.min()))))
    N = 1024; h0, w0 = T.shape; tex = np.zeros((N, N), 'u1'); tex[:h0, :w0] = T; out = [tuple(g) for g in G]
    areas = [(l, x0, y0, x1, y1) for l in range(8) for x0, y0, x1, y1 in ([(w0, 0, N, h0)] if w0 < N else []) + [(0, h0, N, N)]]
    k = 0; l, x0, y0, x1, y1 = areas[0]; x, y, rh = x0 + 1, y0 + 1, 0
    for cp, m, ad, hs, vs in sorted(cells, key=lambda z: (-z[1].shape[0], -z[1].shape[1], z[0])):
        h, w = m.shape
        while True:
            if x + w + 1 > x1: x = x0 + 1; y += rh + 2; rh = 0
            if y + h + 1 <= y1: break
            k += 1; assert k < len(areas), '글꼴 그림이 모자람'; l, x0, y0, x1, y1 = areas[k]; x, y, rh = x0 + 1, y0 + 1, 0
        tex[y:y + h, x:x + w] |= m << l; out.append((cp, x, y, w, h, l, ad, hs, max(-128, min(127, vs)))); x += w + 2; rh = max(rh, h)
    return foxw.ffnt_write(src, out, tex.tobytes(), 10, 10), dict(size=size, H=hh, cells=len(cells), area=f'{k + 1}/{len(areas)}', no=''.join(miss))
