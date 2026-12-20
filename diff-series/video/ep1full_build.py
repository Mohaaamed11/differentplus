# Builds the 9:00 Episode 1 timeline (voices, shots, subtitles, overlays, music cues) -> diff/ep1full_tl.js + audio/ep1full/timeline.json
import json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H + '/../diff'); from ep1full_data import P
A = H + '/audio/ep1full/'
dur = lambda f: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
def ts(s): m, x = s.split(':'); return int(m) * 60 + float(x)
F, DN, PH, FB, DK, CO, GM, SL, BL, LA, TK, SC = 's1_football s2_dinner s3_phone s4_fistbump s5_desk s6_corridor s7_gaming s7_sleep s8_blank s9_laugh s9_talk s10_schedule'.split()
NIGHT = 'saturate(.35) brightness(.6) contrast(1.1)'
# per scene: shots [(anchor,img,x,y,zoom,grade)], overlays [(anchor,dur,type,text)], extras
S = {
 '1.1': dict(mood='tense', tail=4.2, shots=[('s0', SC, .6, .32, 1.7, NIGHT), ('L2', LA, .3, .3, 1.9, 'saturate(.2) brightness(.55)'), ('L3', SC, .62, .3, 2.1, NIGHT), ('L4', F, .5, .45, 1.15, 'sepia(.6) saturate(.7)')],
     ov=[('L4e', 1.6, 'caption', 'قبل ٦ شهور…'), ('E-3.6', 3.6, 'title', '')], heart=[('s0', 'L3e')]),
 '1.2': dict(mood='hope', at=[0.2, 7.6, 10.0, 14.8], clip=('s0', 14.3, .7), shots=[('s14.1', F, .5, .4, 1.55, '')],
     ov=[('s10.0', 2.4, 'goal', 'قووووول!'), ('s14.6', 4.8, 'id', 'ديف · ١٧ سنة · ثاني ثانوي|الحلم: ١٠٠')], flash=['s10.0']),
 '1.3': dict(mood='warm', shots=[('s0', DN, .5, .5, 1.0, ''), ('L1', DN, .3, .2, 2.2, ''), ('L2', DN, .12, .12, 2.3, ''), ('L3', DN, .45, .55, 1.9, ''), ('L4', DN, .82, .58, 2.3, ''),
     ('L5', DN, .45, .55, 1.6, ''), ('L6', DN, .13, .58, 2.3, ''), ('L7', DN, .85, .15, 2.3, ''), ('L8', DN, .12, .12, 2.5, ''), ('L9', DN, .3, .2, 2.3, ''), ('L10', DN, .5, .45, 1.2, 'saturate(.85)')],
     ov=[('L6', 2.6, 'bubble', 'قدرات = لعبة؟ 🎮')]),
 '1.4': dict(mood='mystery', shots=[('s0', PH, .5, .5, 1.0, 'brightness(.95)'), ('L1', PH, .55, .68, 1.9, ''), ('L2', PH, .5, .32, 1.7, ''), ('L3', PH, .5, .3, 2.1, ''), ('L4', PH, .5, .5, 1.05, 'brightness(.8)'), ('L5', SL, .5, .32, 1.9, 'brightness(.75)')],
     ov=[('L1+0.3', 4.6, 'num', '100|قدرات|r'), ('L1+1.0', 3.9, 'num', '99|قدرات|l'), ('L1+1.7', 3.2, 'num', '98|تحصيلي|m'), ('L3+1.2', 2.8, 'bubble', 'تناظر لفظي؟! 🤯'), ('E-3.6', 3.6, 'next', 'الجزء ٢ ⬅ الوعد')]),
 '2.1': dict(mood='rewind', shots=[('s0', F, .5, .45, 1.2, 'sepia(.4)'), ('s1.8', DN, .45, .55, 1.5, 'sepia(.4)'), ('s3.6', PH, .5, .35, 1.4, 'sepia(.4)')], ov=[('s0.2', 3.6, 'part', 'الجزء ٢|الوعد')]),
 '2.2': dict(mood='hopeful', shots=[('s0', FB, .5, .4, 1.05, ''), ('L1', FB, .75, .3, 1.7, ''), ('L2', FB, .3, .3, 1.7, ''), ('L3', FB, .75, .32, 1.9, ''), ('L4', TK, .25, .27, 1.7, ''), ('L5', FB, .75, .3, 1.8, ''),
     ('L6', FB, .3, .45, 1.5, ''), ('L7', FB, .75, .3, 2.0, ''), ('L8', FB, .55, .42, 1.5, '')],
     ov=[('L4+0.6', 5.0, 'pill', 'تأسيس|r'), ('L4+1.8', 3.8, 'pill', 'حل|m'), ('L4+3.0', 2.6, 'pill', 'مراجعة|l'), ('L8e', 1.6, 'ray', '')], flash=['L8e']),
 '2.3': dict(mood='beat', shots=[('s0', DK, .5, .62, 1.05, ''), ('f.22', DK, .72, .55, 1.8, ''), ('f.4', DK, .45, .75, 1.9, ''), ('L2', DK, .5, .3, 1.6, ''), ('L3', DK, .5, .28, 1.9, '')],
     ov=[('L2+0.5', 2.6, 'pill', '✓ ١|r'), ('L2+2.6', 2.4, 'pill', '✓ ٢|l'), ('L3+1.0', 2.8, 'comic', 'سهلة!')]),
 '2.4': dict(mood='lofi', shots=[('s0', DK, .5, .4, 1.3, 'saturate(.6) brightness(.85)'), ('L2', SL, .3, .76, 1.6, 'saturate(.85)'), ('L3', PH, .55, .68, 1.9, 'saturate(.7) brightness(.8)'), ('L4', DK, .5, .5, 1.05, 'saturate(.4) brightness(.65)')],
     ov=[('L1', 2.2, 'caption', 'اليوم ٢: 🔥🔥🔥'), ('L1+2.3', 2.2, 'caption', 'اليوم ٣: 🔥'), ('L2+0.4', 3.4, 'zzz', 'Z z z'), ('L3', 3.0, 'caption', '9:00 ← 10:15 🕙'), ('E-3.6', 3.6, 'next', 'الجزء ٣ ⬅ مستحيل')]),
 '3.1': dict(mood='lofi', shots=[('s0', SL, .3, .76, 1.7, 'saturate(.6)')], ov=[('s0.2', 3.6, 'part', 'الجزء ٣|مستحيل')]),
 '3.2': dict(mood='school', shots=[('s0', CO, .5, .35, 1.0, ''), ('L1', CO, .25, .22, 1.7, ''), ('L2', CO, .75, .2, 1.8, ''), ('L3', CO, .75, .22, 2.1, ''), ('L4', CO, .25, .22, 2.0, ''), ('L5', CO, .72, .2, 1.6, ''), ('L6', CO, .22, .24, 2.3, 'saturate(1.15) contrast(1.08)')],
     ov=[('L2+1.0', 2.2, 'never', 'مستحيل!')], tint=[('L6', 'E')]),
 '3.3': dict(mood='lofi', shots=[('s0', PH, .55, .6, 1.6, 'saturate(.8)'), ('L2', F, .5, .45, 1.3, 'saturate(.85)'), ('L3', GM, .5, .42, 1.2, 'saturate(.85)'), ('L5', GM, .5, .3, 1.6, 'saturate(.85)')],
     ov=[('L1', 2.0, 'counter', 'بكرة ×1'), ('L2', 2.2, 'counter', 'بكرة ×7'), ('L5', 3.0, 'counter', 'بكرة ×23')], black=[('L6-0.4', 'E')], words=('L6', ['يوم', 'أسبوع', 'شهر'])),
 '3.4': dict(mood='sad', shots=[('s0', SL, .5, .32, 1.9, ''), ('L2', TK, .25, .27, 1.8, ''), ('L3', GM, .5, .32, 1.6, 'saturate(.85)'), ('L4', SL, .5, .3, 2.2, 'saturate(.6)'), ('L5', SL, .5, .45, 1.05, 'saturate(.4) brightness(.6)')],
     ov=[('E-3.6', 3.6, 'next', 'الجزء ٤ ⬅ الصدمة')]),
 '4.1': dict(mood='sad', shots=[('s0', SL, .5, .3, 1.6, 'saturate(.4) brightness(.6)')], ov=[('s0.2', 3.6, 'part', 'الجزء ٤|الصدمة')]),
 '4.2': dict(mood='shock', shots=[('s0', BL, .5, .7, 1.4, 'saturate(.7) brightness(.9)'), ('L1', BL, .5, .3, 1.6, 'saturate(.7) brightness(.9)'), ('L2', BL, .45, .72, 2.0, 'saturate(.5)')],
     ov=[('s0.3', 3.2, 'caption', 'سبتمبر ← فبراير 📅')], heart=[('s0', 'E')]),
 '4.3': dict(mood='sisters', gaps={4: 2.4}, shots=[('s0', LA, .5, .55, 1.0, ''), ('L2', LA, .3, .3, 1.8, ''), ('L3', TK, .25, .27, 1.7, ''), ('L4-2.2', TK, .8, .33, 1.8, 'saturate(.55)'), ('L5', LA, .3, .3, 2.1, 'saturate(.6)'), ('L6', TK, .25, .27, 2.0, 'saturate(.6)')],
     heart=[('L3e', 'L4e')]),
 '4.4': dict(mood='decision', shots=[('s0', SC, .5, .5, 1.0, 'brightness(.7) saturate(.8)'), ('f.1', PH, .55, .68, 1.9, 'brightness(.6) saturate(.7)'), ('L1', SC, .6, .35, 1.8, 'contrast(1.1)'), ('f.45', SC, .15, .3, 1.9, ''), ('L2', SC, .5, .4, 1.2, 'contrast(1.06)'), ('f.82', SC, .6, .33, 2.0, 'contrast(1.06)')],
     ov=[('f.45', 5.0, 'caption', 'الخطة: فجر · كمي · لفظي · مراجعة'), ('L1e', 1.8, 'ray', ''), ('E-3.6', 3.6, 'next', 'الجزء ٥ ⬅ الأخير')], flash=['L1e']),
 '5.1': dict(mood='rise', shots=[('s0', SC, .5, .45, 1.1, 'brightness(1.05)'), ('L1', SC, .5, .36, 1.35, ''), ('L2', SC, .6, .33, 1.7, '')],
     ov=[('s0.2', 3.6, 'part', 'الجزء ٥|يوم… ويومين'), ('s0.6', 2.4, 'caption', '٥:٠٠ الفجر ⏰'), ('L1+0.2', 99, 'k1', 'يوم ١'), ('L1+1.6', 99, 'k2', 'يوم ٢'), ('L2e-1.1', 99, 'hook', 'بيكمّل؟')], flash=['L2e-1.1']),
 '5.2': dict(mood='outro', shots=[], outro=True),
}
# ---- durations, scene layout (parts are fixed: 2:00 each, last 1:00)
lines = {}
for p in P:
    for s in p[6]:
        lines[s[0]] = [dict(f=f"{s[0]}_{i+1:02d}", sp=l[0], text=re.sub(r'\s*\[[a-z ,\-]+\]\s*', ' ', l[2]).strip(), d=dur(A + f"{s[0]}_{i+1:02d}.mp3")) for i, l in enumerate(s[6])]
LEAD, GAP, TAILD = 0.7, 0.5, 1.0
scenes = []
for p in P:
    p0, p1 = ts(p[2]), ts(p[3]); sc = p[6]
    tgt = [ts(s[2].split('–')[1]) - ts(s[2].split('–')[0]) for s in sc]
    need = []
    for s in sc:
        sp = S[s[0]]; L = lines[s[0]]
        if 'at' in sp: need.append(sp['at'][-1] + L[-1]['d'] + 1.5 + sp.get('tail', 0))
        else: need.append(LEAD + sum(l['d'] for l in L) + GAP * (len(L) - 1) + sum(sp.get('gaps', {}).values()) + TAILD + sp.get('tail', 0) + (3.6 if any(o[2] == 'next' for o in sp.get('ov', [])) else 0))
    d = [max(a, b) for a, b in zip(tgt, need)]
    over = sum(d) - (p1 - p0)
    if over > 0:   # take time back from scenes that have slack
        slack = [x - n for x, n in zip(d, need)]; tot = sum(slack)
        d = [x - over * sl / tot for x, sl in zip(d, slack)]
    elif over < 0: d[-1] -= over
    t = p0
    for s, dd in zip(sc, d): scenes.append(dict(id=s[0], part=p[0], t0=round(t, 3), t1=round(t + dd, 3), title=s[1])); t += dd
    assert abs(t - p1) < 1e-6, (p[0], t, p1)
# ---- place lines
for sc in scenes:
    sp = S[sc['id']]; L = lines[sc['id']]; D = sc['t1'] - sc['t0']
    if 'at' in sp:
        for l, a in zip(L, sp['at']): l['t'] = sc['t0'] + a
    else:
        nxt = 3.6 if any(o[2] == 'next' for o in sp.get('ov', [])) else 0
        free = D - (LEAD + sum(l['d'] for l in L) + GAP * (len(L) - 1) + sum(sp.get('gaps', {}).values()) + TAILD + sp.get('tail', 0) + nxt)
        extra = min(max(free, 0) / max(len(L), 1), 3.0)
        t = sc['t0'] + LEAD + min(extra, 1.2)
        for i, l in enumerate(L, 1):
            t += sp.get('gaps', {}).get(i, 0); l['t'] = t; t += l['d'] + GAP + extra
    sc['lines'] = L
def anchor(a, sc):
    L = sc['lines']; m = re.match(r'([sfELe]+)(\d*\.?\d*)(e?)([+-]\d+\.?\d*)?$', a)
    if a == 'E': return sc['t1']
    if a.startswith('E-'): return sc['t1'] - float(a[2:])
    if a[0] == 's': return sc['t0'] + float(a[1:])
    if a[0] == 'f': return sc['t0'] + float(a[1:]) * (sc['t1'] - sc['t0'])
    m = re.match(r'L(\d+)(e?)([+-]\d+\.?\d*)?$', a); l = L[int(m[1]) - 1]
    return l['t'] + (l['d'] if m[2] else -0.25) + (float(m[3]) if m[3] else 0)
SH, OV, SUB, FL, TINT, HEART, BLACK, WORDS, CLIP = [], [], [], [], [], [], [], [], []
SPN = {'Narrator': 'N', 'Diff': 'D', 'Diva': 'V', 'Dana': 'A', 'Father': 'F', 'Mother': 'M', 'Saud': 'S', 'Sultan': 'K', 'Lulu': 'U', 'Creator': 'C'}
for sc in scenes:
    sp = S[sc['id']]
    if 'clip' in sp: a, d, spd = sp['clip']; CLIP.append([anchor(a, sc), anchor(a, sc) + d, spd])
    sh = sorted([(anchor(x[0], sc), x) for x in sp['shots']], key=lambda z: z[0])
    for i, (t0, x) in enumerate(sh):
        t1 = sh[i + 1][0] + 0.45 if i + 1 < len(sh) else sc['t1'] + 0.45
        z = x[4]; SH.append([x[1], round(t0, 3), round(t1, 3), {'x': x[2], 'y': x[3], 's': z}, {'x': x[2] + (0.015 if i % 2 else -0.015), 'y': x[3] - 0.01, 's': round(z * 1.12, 3)}, x[5]])
    for o in sp.get('ov', []):
        t0 = anchor(o[0], sc); t1 = min(t0 + o[1], sc['t1'] + (0.3 if o[1] < 90 else 0)); OV.append([round(t0, 3), round(t1, 3), o[2], o[3]])
    for f in sp.get('flash', []): FL.append(round(anchor(f, sc), 3))
    for a, b in sp.get('tint', []): TINT.append([anchor(a, sc), anchor(b, sc)])
    for a, b in sp.get('heart', []): HEART.append([anchor(a, sc), anchor(b, sc)])
    for a, b in sp.get('black', []): BLACK.append([anchor(a, sc), anchor(b, sc)])
    if 'words' in sp:
        l = sc['lines'][int(sp['words'][0][1:]) - 1]; n = len(sp['words'][1])
        WORDS.append([l['t'] - 0.3, sc['t1'], [[l['t'] + k * l['d'] / n, w] for k, w in enumerate(sp['words'][1])]])
    for l in sc['lines']:   # subtitles, long lines split in two
        txt = l['text']; parts = [txt]
        if len(txt) > 46:
            cut = [m.end() for m in re.finditer(r'(…|،|\.|؟|!)\s', txt)]
            if cut:
                c = min(cut, key=lambda c: abs(c - len(txt) / 2)); parts = [txt[:c].strip(), txt[c:].strip()]
        t = l['t']; tot = sum(len(p) for p in parts)
        for p_ in parts:
            dd = l['d'] * len(p_) / tot; SUB.append([round(t, 3), round(t + dd, 3), SPN[l['sp']], p_]); t += dd
OUTRO = [s['t0'] for s in scenes if S[s['id']].get('outro')][0]
TL = dict(D=540, SH=SH, OV=OV, SUB=SUB, FL=FL, TINT=TINT, HEART=HEART, BLACK=BLACK, WORDS=WORDS, CLIP=CLIP, OUTRO=OUTRO,
          PARTS=[[ts(p[2]), ts(p[3]), p[0], p[1]] for p in P])
open(H + '/../diff/ep1full_tl.js', 'w').write('window.TL=' + json.dumps(TL, ensure_ascii=False) + ';')
json.dump(dict(scenes=[{k: v for k, v in s.items() if k != 'lines'} | {'mood': S[s['id']]['mood']} for s in scenes],
               lines=[l for s in scenes for l in s['lines']], OV=OV, SH=[[x[0], x[1]] for x in SH], FL=FL, HEART=HEART, CLIP=CLIP, WORDS=WORDS, OUTRO=OUTRO),
          open(A + 'timeline.json', 'w'), ensure_ascii=False, indent=0)
for s in scenes: print(s['id'], round(s['t0'], 1), round(s['t1'], 1), 'last line ends', round(max(l['t'] + l['d'] for l in s['lines']), 1))
print('shots', len(SH), 'subs', len(SUB), 'overlays', len(OV))
