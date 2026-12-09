"""docs/hdr-brightness.svg を作る（README 用の静止画）。python3 docs/make_hdr_svg.py"""
import math, os
W, H = 800, 2400
FONT = 'system-ui, -apple-system, "Hiragino Sans", "Noto Sans JP", sans-serif'
INK, SUB, MUTED, LINE = '#1f1f1f', '#555', '#888', '#e3e3e3'
PUR, PUR_BG, TEAL, TEAL2, TEAL_BG, CORAL = '#534AB7', '#EEEDFE', '#0F6E56', '#5DCAA5', '#E1F5EE', '#D85A30'
o = []
def t(x, y, s, size=13, fill=INK, anchor='start', weight=400):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>')
def r(x, y, w, h, fill, stroke='none', rx=8, extra=''):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1" {extra}/>')
def l(x1, y1, x2, y2, stroke=MUTED, w=1, extra=''):
    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{w}" {extra}/>')

r(0, 0, W, H, '#ffffff', rx=12)
# 1. 通り道
t(24, 36, '1. このソフトの光がディスプレイに届くまで', 16, weight=600)
stages = [('アプリ', '倍率 ×1〜100', 1), ('ブラウザ', 'WebGPU', 1), ('OS', 'SDRの白 × 倍率', 1),
          ('OS', '余力で頭打ち', 1), ('信号', 'PQ・HLG', 0), ('ディスプレイ', 'パネルの上限', 0)]
bw, gap, x = 112, 18, 19
for i, (a, b, soft) in enumerate(stages):
    bx = x + i * (bw + gap)
    r(bx, 56, bw, 58, PUR_BG if soft else TEAL_BG, PUR if soft else TEAL)
    t(bx + bw / 2, 80, a, 14, PUR if soft else TEAL, 'middle', 600)
    t(bx + bw / 2, 100, b, 12, SUB, 'middle')
    if i: l(bx - gap + 3, 85, bx - 3, 85, MUTED, 1.2, 'marker-end="url(#ar)"')
r(24, 128, 12, 12, PUR_BG, PUR, 3); t(42, 139, 'ソフトウェア（設定で変わる）', 12, SUB)
r(230, 128, 12, 12, TEAL_BG, TEAL, 3); t(248, 139, '物理（機器と環境）', 12, SUB)
t(24, 176, '出る明るさ ＝ 小さいほう（ 倍率 × OSのSDRの白 、 ディスプレイの上限 ）', 15, INK, weight=600)
t(24, 198, '色のついた光は、そのぶん暗くなる（同じ倍率で、青の輝度は白の約7%）', 12, SUB)

# 例：物差し
L0, L1 = 1, 4
X = lambda n: 150 + (math.log10(n) - L0) / (L1 - L0) * 620
t(24, 232, '例：倍率 4 × SDRの白 200ニト ＝ 800ニトを求めたとき', 13, INK, weight=600)
for k, (peak, lab) in enumerate([(1000, '上限 1000ニト'), (600, '上限 600ニト')]):
    y = 250 + k * 46
    out = min(800, peak)
    t(24, y + 16, lab, 12, SUB)
    r(X(10), y, X(10000) - X(10), 22, '#f1f1ef', rx=4)
    r(X(10), y, X(out) - X(10), 22, TEAL2, rx=4)
    if peak < 800:
        r(X(peak), y, X(800) - X(peak), 22, 'none', CORAL, 2, 'stroke-dasharray="4 3"')
        t(X(800) + 6, y + 16, '頭打ち（800 → 600ニト）', 12, CORAL)
    else:
        t(X(peak) + 8, y + 16, 'そのまま 800ニト', 12, TEAL)
    l(X(peak), y - 4, X(peak), y + 26, CORAL, 2)
    l(X(200), y - 2, X(200), y + 24, '#444', 1.5)
for n in (10, 100, 1000, 10000):
    l(X(n), 344, X(n), 350, MUTED); t(X(n), 364, f'{n:,}', 11, MUTED, 'middle')
t(X(200), 380, '▲ SDRの白', 11, SUB, 'middle')

# 2. PQ と HLG
t(24, 422, '2. PQ（絶対値）と HLG（相対値）', 16, weight=600)
t(24, 446, 'PQ：信号の値ごとにニトが決まる（最大1万ニト）', 12, SUB)
t(24, 464, 'HLG：ディスプレイの上限に合わせて、全体が伸び縮みする', 12, SUB)
x0, x1, y0, y1 = 90, 600, 740, 500
XS = lambda s: x0 + s * (x1 - x0)
Y = lambda n: y0 - math.log10(max(n, 1)) / 4 * (y0 - y1)
for n in (1, 10, 100, 1000, 10000):
    l(x0, Y(n), x1, Y(n), LINE); t(x0 - 8, Y(n) + 4, f'{n:,}', 11, MUTED, 'end')
for s in (0, .25, .5, .75, 1):
    t(XS(s), y0 + 18, f'{int(s*100)}%', 11, MUTED, 'middle')
t((x0 + x1) / 2, y0 + 38, '信号の値', 12, SUB, 'middle')
t(x0 - 8, y1 - 12, 'ニト（対数）', 11, SUB, 'end')
def pq(N):
    m1, m2, c1, c2, c3 = 0.1593017578125, 78.84375, 0.8359375, 18.8515625, 18.6875
    p = N ** (1 / m2); return 10000 * (max(p - c1, 0) / (c2 - c3 * p)) ** (1 / m1)
def hlg_inv(x):
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    return x * x / 3 if x <= .5 else (math.exp((x - c) / a) + b) / 12
def path(f): return 'M' + ' L'.join(f'{XS(i/200):.1f} {Y(f(i/200)):.1f}' for i in range(201))
for pk in (1000, 400):
    l(x0, Y(pk), x1, Y(pk), CORAL, 1.2, 'stroke-dasharray="5 4"')
def hlg(pk): g = 1.2 + 0.42 * math.log10(pk / 1000); return lambda s: pk * hlg_inv(s) ** g
o.append(f'<path d="{path(pq)}" fill="none" stroke="{PUR}" stroke-width="2.5"/>')
o.append(f'<path d="{path(hlg(1000))}" fill="none" stroke="{TEAL}" stroke-width="2.5"/>')
o.append(f'<path d="{path(hlg(400))}" fill="none" stroke="{TEAL2}" stroke-width="2.5"/>')
lx = 618
for i, (c, s, d) in enumerate([(PUR, 'PQ', 'どの表示でも同じ値'), (TEAL, 'HLG', '上限1000ニトの表示'),
                               (TEAL2, 'HLG', '上限400ニトの表示'), (CORAL, '上限', '1000・400ニト')]):
    y = 530 + i * 44
    l(lx, y, lx + 22, y, c, 2.5, 'stroke-dasharray="5 4"' if c == CORAL else '')
    t(lx + 30, y + 4, s, 13, INK, weight=600); t(lx + 30, y + 22, d, 11, SUB)
t(lx, 716, 'PQ は上限を超えた分を', 11, SUB); t(lx, 732, '表示側が切るか圧縮する', 11, SUB)

# 3. 16ビット浮動小数の段の並び
Y3 = 830
t(24, Y3, '3. 16ビット浮動小数は「均等な65536段」ではない', 16, weight=600)
t(24, Y3 + 22, '値が2倍になる区間ごとに、同じ数の段（1024段）を割り当てる。暗いほど細かく、明るいほど粗い', 12, SUB)
t(24, Y3 + 40, '下の図は見やすいように、1区間を8段に減らして描いている', 12, MUTED)
XA = lambda v: 150 + v / 4 * 620
def axis(y, label, sub, ticks, color):
    t(24, y + 4, label, 13, INK, weight=600); t(24, y + 22, sub, 11, SUB)
    l(XA(0), y + 10, XA(4), y + 10, MUTED)
    for v in ticks: l(XA(v), y - 4, XA(v), y + 10, color, 1.2)
axis(Y3 + 90, '整数', '均等に並ぶ', [k * 4 / 32 for k in range(33)], MUTED)
fl = [0.0] + [2 ** e * (1 + k / 8) for e in range(-6, 2) for k in range(8)] + [4.0]
axis(Y3 + 150, '浮動小数', '区間ごとに同じ段数', fl, PUR)
for v, lab in [(0, '0'), (0.25, '0.25'), (0.5, '0.5'), (1, '1'), (2, '2'), (4, '4')]:
    t(XA(v), Y3 + 182, lab, 11, MUTED, 'middle')
for a, b in [(0.5, 1), (1, 2), (2, 4)]:
    o.append(f'<path d="M{XA(a)+2:.1f} {Y3+192} L{XA(a)+2:.1f} {Y3+198} L{XA(b)-2:.1f} {Y3+198} L{XA(b)-2:.1f} {Y3+192}" fill="none" stroke="{PUR}" stroke-width="1"/>')
    t((XA(a) + XA(b)) / 2, Y3 + 214, '8段（実際は1024段）', 11, PUR, 'middle')
l(XA(1), Y3 + 60, XA(1), Y3 + 168, CORAL, 1.5, 'stroke-dasharray="4 3"'); t(XA(1) + 6, Y3 + 66, '1.0 ＝ SDRの白', 12, CORAL)
rows = [('区間', '段の数', '1段の幅'), ('0.5 〜 1', '1024', '約 0.0005'), ('1 〜 2', '1024', '約 0.001'),
        ('2 〜 4', '1024', '約 0.002'), ('64 〜 128', '1024', '約 0.06'), ('参考：8ビット 0 〜 1', '255', '約 0.004')]
ty = Y3 + 244
for i, (a, b, c) in enumerate(rows):
    y = ty + i * 24
    if i == 0: r(150, y - 16, 620, 24, '#f1f1ef', rx=4)
    w8 = 600 if i == 0 else 400
    t(160, y, a, 12, INK if i else SUB, weight=w8); t(420, y, b, 12, INK if i else SUB, 'end', w8); t(560, y, c, 12, INK if i else SUB, 'end', w8)
t(150, ty + 6 * 24 + 4, '最大値は 65504。0 のすぐ上は約 0.00006 まで細かく刻める', 12, SUB)

# 4. 倍率は係数、16ビットは入れ物
Y4 = 1280
t(24, Y4, '4. 倍率は「掛け算の係数」、16ビット浮動小数は「入れ物」', 16, weight=600)
t(24, Y4 + 22, '倍率で 1.0 より上へ持ち上げ、その値を入れ物に書く。入れ物は 65504 まで書けるが、光るのはディスプレイの余力まで', 12, SUB)
lo, hi = -2, math.log10(65504)
bx, bt, bb = 150, Y4 + 60, Y4 + 400
YL = lambda v: bb - (math.log10(v) - lo) / (hi - lo) * (bb - bt)
r(bx, YL(1), 50, bb - YL(1), PUR_BG, PUR, 0)
r(bx, YL(5), 50, YL(1) - YL(5), TEAL_BG, TEAL, 0)
r(bx, bt, 50, YL(5) - bt, '#FAECE7', CORAL, 0, 'stroke-dasharray="4 3"')
for v, lab, c in [(65504, '65504（入れ物の上限）', CORAL), (5, '×5（余力の例）', TEAL), (1, '1.0（SDRの白）', PUR), (0.01, '0.01', MUTED)]:
    l(bx + 50, YL(v), bx + 60, YL(v), c, 1.5); t(bx + 66, YL(v) + 4, lab, 12, c)
t(bx - 10, (bt + YL(5)) / 2 - 4, '書けるが', 12, SUB, 'end'); t(bx - 10, (bt + YL(5)) / 2 + 12, '光らない', 12, SUB, 'end')
t(bx - 10, (YL(5) + YL(1)) / 2 + 4, 'HDRで光る', 12, TEAL, 'end')
t(bx - 10, (YL(1) + bb) / 2 + 4, 'SDRの範囲', 12, PUR, 'end')
t(bx + 25, bb + 20, '縦は対数', 11, MUTED, 'middle')
steps = [('色点の色', 'RGB 0〜255', 1), ('線形の光にする', '0〜1（SDRの範囲）', 1), ('× 倍率（係数）', '例 ×4 → 0〜4', 1),
         ('sRGBのガンマで符号化', '0〜4 → 0〜1.83', 1), ('16ビット浮動小数に書く', '入れ物は 65504 まで', 1), ('OS・ディスプレイ', '余力まで光り、超えた分は頭打ち', 0)]
sx, sw_, sh = 440, 336, 46
for i, (a, b, soft) in enumerate(steps):
    y = Y4 + 52 + i * 60
    r(sx, y, sw_, sh, PUR_BG if soft else TEAL_BG, PUR if soft else TEAL)
    t(sx + 14, y + 20, a, 13, PUR if soft else TEAL, weight=600); t(sx + 14, y + 37, b, 12, SUB)
    if i: l(sx + sw_ / 2, y - 13, sx + sw_ / 2, y - 3, MUTED, 1.2, 'marker-end="url(#ar)"')

# 5. なぜ使わない領域を持つのか
Y5 = 1780
t(24, Y5, '5. なぜ使わない領域を持つのか：作る形式と送る形式の役割分担', 16, weight=600)
t(24, Y5 + 22, '16ビット浮動小数は「計算の途中の入れ物」。送るときは、無駄のない PQ に詰め直す', 12, SUB)
# 5a. 1段の幅（値に対する割合）
t(24, Y5 + 58, '1段の幅は、その値の何%か（小さいほど細かい）', 13, INK, weight=600)
cx0, cx1, cy0, cy1 = 110, 560, Y5 + 320, Y5 + 80
XL = lambda v: cx0 + (math.log10(v) + 3) / 5 * (cx1 - cx0)
YP = lambda pct: cy0 - (math.log10(pct) + 3) / 5 * (cy0 - cy1)
for pct, lab in [(0.001, '0.001%'), (0.01, '0.01%'), (0.1, '0.1%'), (1, '1%'), (10, '10%'), (100, '100%')]:
    l(cx0, YP(pct), cx1, YP(pct), LINE); t(cx0 - 8, YP(pct) + 4, lab, 11, MUTED, 'end')
for v, lab in [(0.001, '0.001'), (0.01, '0.01'), (0.1, '0.1'), (1, '1'), (10, '10'), (100, '100')]:
    t(XL(v), cy0 + 18, lab, 11, MUTED, 'middle')
t((cx0 + cx1) / 2, cy0 + 36, '値（線形の光、1.0 ＝ SDRの白）', 12, SUB, 'middle')
r(XL(1), cy1, XL(16) - XL(1), cy0 - cy1, TEAL_BG, rx=0, extra='opacity="0.7"')
t((XL(1) + XL(16)) / 2, cy1 + 14, '光る範囲（余力×16の例）', 11, TEAL, 'middle')
l(cx0, YP(1), cx1, YP(1), CORAL, 1.5, 'stroke-dasharray="5 4"')
pts = []
for i in range(0, 1001):
    v = 10 ** (-3 + 5 * i / 1000); e = math.floor(math.log2(v)); pts.append((v, 2 ** (e - 10) / v * 100))
o.append('<path d="M' + ' L'.join(f'{XL(v):.1f} {YP(p):.1f}' for v, p in pts) + f'" fill="none" stroke="{PUR}" stroke-width="2"/>')
step_i = 16 / 65535
o.append('<path d="M' + ' L'.join(f'{XL(v):.1f} {YP(min(step_i / v * 100, 100)):.1f}' for v in [10 ** (-3 + 5 * i / 200) for i in range(201)] if v <= 16) + f'" fill="none" stroke="{MUTED}" stroke-width="2"/>')
lx = 584
for i, (c, a, b, dash) in enumerate([(PUR, '16ビット浮動小数', 'どの値でも約0.05〜0.1%', ''),
                                     (MUTED, '16ビット整数（0〜16を均等）', '暗いところほど粗い', ''),
                                     (CORAL, '目が気づく差の目安', '約1%', 'stroke-dasharray="5 4"')]):
    y = Y5 + 100 + i * 50
    l(lx, y, lx + 22, y, c, 2.5, dash); t(lx, y + 18, a, 12, INK, weight=600); t(lx, y + 34, b, 11, SUB)
t(lx, Y5 + 270, '余った段を削っても、', 11, SUB); t(lx, Y5 + 286, '各区間は細かくならない', 11, SUB)
t(lx, Y5 + 302, '（細かさは仮数部10ビット', 11, SUB); t(lx, Y5 + 318, '　で決まる）', 11, SUB)
# 5b. 作る形式と送る形式
by = Y5 + 380
cols = [(24, PUR, PUR_BG, '作る段階：16ビット浮動小数', '余裕と汎用性',
         ['GPU の共通規格（IEEE 754）', 'ディスプレイの上限を知らなくてよい', '計算の途中ではみ出しても壊れない', '負の値で広い色域も表せる', 'どの明るさでも精度が一定']),
        (440, TEAL, TEAL_BG, '送る段階：PQ（HDR10）', '無駄のなさ',
         ['0〜1万ニトにぴったり', '目が気づく差に合わせた曲線', '10〜12ビットで段が見えない', 'ケーブルの帯域を節約', ''])]
for x, c, bg, title, sub, items in cols:
    r(x, by, 336, 196, bg, c)
    t(x + 16, by + 26, title, 14, c, weight=600); t(x + 16, by + 46, sub, 12, SUB)
    for k, it in enumerate([i for i in items if i]):
        t(x + 16, by + 76 + k * 24, '・' + it, 12, INK)
l(364, by + 98, 436, by + 98, MUTED, 1.5, 'marker-end="url(#ar)"')
t(400, by + 84, 'OS が', 11, SUB, 'middle'); t(400, by + 120, '詰め直す', 11, SUB, 'middle')
t(24, by + 226, '本当のコストは段の数ではなくメモリ：1画素 8バイト（8ビットの2倍）。今の GPU には小さな負担', 12, SUB)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" font-family=\'{FONT}\'>'
       '<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
       f'<path d="M2 1L8 5L2 9" fill="none" stroke="{MUTED}" stroke-width="1.5"/></marker></defs>' + ''.join(o) + '</svg>\n')
open(os.path.join(os.path.dirname(__file__), 'hdr-brightness.svg'), 'w').write(svg)

# 対話版ページ用に、3節と4節だけを切り出した図も作る
for name, vy, vh in [('hdr-float16.svg', 800, 460), ('hdr-gain.svg', 1250, 470), ('hdr-design.svg', 1750, 650)]:
    part = svg.replace(f'viewBox="0 0 {W} {H}" width="{W}"', f'viewBox="0 {vy} {W} {vh}" width="{W}"', 1)
    open(os.path.join(os.path.dirname(__file__), name), 'w').write(part)
