# DWY MANAGEMENT Sunday messages: WEEKLY OUTLOOK (gold + NASDAQ 4H charts) and DWY BREAKDOWN (2-minute read). Ako 27 Dec 2026.
# Runs in the cloud by itself: no PC, no Claude, nobody has to do anything. auto() reads the prices, marks up the charts, picks the words and finds the news.
# If a hand-written file exists for that Sunday (room/sunday/<date>.json) and passes check(), that one is used instead.
# Rules from Ako: higher timeframe, open-ended, no exact prices in the outlook, no fixed bias, no "buy here", plain text, sources linked, never "we go risk free".
import sys, os, re, json, time, html, asyncio, random, string, datetime as dt, urllib.parse
import room as R
UK = R.UK; HERE = os.path.dirname(os.path.abspath(__file__))
MK = {'GOLD': dict(tv='OANDA:XAUUSD', sym='XAUUSD', dec=2, name='Gold'), 'NAS': dict(tv='OANDA:NAS100USD', sym='NAS100', dec=1, name='NASDAQ')}

def bars(symbol, tf='240', n=300):
    import websocket
    for a in range(5):
        try:
            ws = websocket.create_connection('wss://data.tradingview.com/socket.io/websocket?type=chart', header=['Origin: https://www.tradingview.com'], timeout=25)
            cs = 'cs_' + ''.join(random.choices(string.ascii_lowercase, k=12))
            def send(m, p): s = json.dumps({'m': m, 'p': p}); ws.send(f'~m~{len(s)}~m~{s}')
            ws.recv(); send('set_auth_token', ['unauthorized_user_token']); send('chart_create_session', [cs, ''])
            send('resolve_symbol', [cs, 's1', '={"symbol":"%s","adjustment":"splits"}' % symbol]); send('create_series', [cs, 'sds_1', 's1', 's1', tf, n, ''])
            for _ in range(80):
                for part in ws.recv().split('~m~'):
                    if part.startswith('~h~'): ws.send(f'~m~{len(part)}~m~{part}')
                    if '"timescale_update"' in part:
                        v = [x['v'][:5] for x in json.loads(part)['p'][1]['sds_1']['s']]; ws.close(); return v
        except Exception as ex: print('prices', symbol, ex, file=sys.stderr); time.sleep(8 * (a + 1))
    raise RuntimeError('no prices for ' + symbol)
def candles(k, upto=None):
    o = []
    for b in bars(MK[k]['tv'], '240', 420):
        if upto and b[0] >= upto: break
        b = b[:]
        if o: b[1] = o[-1][4]; b[2] = max(b[2], b[1]); b[3] = min(b[3], b[1])
        o.append(b)
    return o

# ---------- automatic mark-up. Every mark uses the bar's own time, so it can't slide ----------
def swings(B, k=4):
    H, L = [], []
    for i in range(k, len(B)):
        w = B[i - k:i + k + 1]
        if B[i][2] == max(x[2] for x in w) and i <= len(B) - 2: H.append(i)
        if B[i][3] == min(x[3] for x in w) and i <= len(B) - 2: L.append(i)
    return H, L
def edge(B, a, b, hi, up, least=0):
    """longest edge of the outer hull between bars a..b: a line along the highs (hi) or lows that never cuts through a candle"""
    P = [(i, B[i][2] if hi else -B[i][3]) for i in range(a, b + 1)]; S = []
    for p in P:
        while len(S) > 1 and (S[-1][1] - S[-2][1]) * (p[0] - S[-2][0]) <= (p[1] - S[-2][1]) * (S[-1][0] - S[-2][0]): S.pop()
        S.append(p)
    # only edges that lean the way the pullback goes
    E = [q for q in zip(S, S[1:]) if ((abs(q[1][1]) > abs(q[0][1])) == up) and q[1][0] - q[0][0] >= 3 and abs(abs(q[1][1]) - abs(q[0][1])) >= least]
    e = max(E, key=lambda q: q[1][0] - q[0][0], default=None)
    return e and (e[0][0], abs(e[0][1]), e[1][0], abs(e[1][1]))
def automark(B, n=58):
    N = len(B); v0 = N - n; H, L = swings(B); T = lambda i: B[i][0]; px = B[-1][4]; M = []; info = {}
    rng = sorted(x[2] - x[3] for x in B[-60:])[30]; top = max(x[2] for x in B[v0:]); bot = min(x[3] for x in B[v0:])
    hh = [i for i in H if i >= v0 - 40]; ll = [i for i in L if i >= v0 - 40]
    e = lambda span: sum(b[4] for b in B[-span:]) / span
    up = e(20) > e(60) and px > e(60); dn = e(20) < e(60) and px < e(60); tr = 'up' if up else 'down' if dn else 'mixed'
    # liquidity still resting above and below
    bsl = [i for i in H if i >= v0 and B[i][2] > px and all(x[2] <= B[i][2] for x in B[i + 1:]) and B[i][2] - px > rng]
    ssl = [i for i in L if i >= v0 and B[i][3] < px and all(x[3] >= B[i][3] for x in B[i + 1:]) and px - B[i][3] > rng]
    # key level: the closest open imbalance on the side of the trend, else the last swing the move started from
    gaps = []
    for i in range(max(v0, 1), N - 1):
        for s, lo, hi in (('b', B[i - 1][2], B[i + 1][3]), ('s', B[i + 1][2], B[i - 1][3])):
            if hi - lo >= .5 * rng and not any((x[3] <= lo if s == 'b' else x[2] >= hi) for x in B[i + 2:]): gaps.append((s, i, lo, hi))
    want = 's' if tr == 'down' else 'b' if tr == 'up' else None; boxes = []
    g = [q for q in gaps if (want is None or q[0] == want) and not q[2] <= px <= q[3]]; g.sort(key=lambda q: abs((q[2] + q[3]) / 2 - px))
    boxes += [(i, lo, hi) for _, i, lo, hi in g[:2]]
    if not boxes:
        c = [i for i in (H if want != 'b' else L) if v0 <= i < N - 3 and (B[i][2] > px + rng if want != 'b' else B[i][3] < px - rng)]
        if c:
            i = c[-1]; b = B[i]; boxes.append((i, max(b[1], b[4]) if want != 'b' else b[3], b[2] if want != 'b' else min(b[1], b[4])))
            lo, hi = boxes[-1][1:]
            if hi - lo < .35 * rng: boxes[-1] = (i, hi - .6 * rng, hi) if want != 'b' else (i, lo, lo + .6 * rng)
    boxes = [(i, min(lo, hi), max(lo, hi)) for i, lo, hi in boxes]; free = lambda p: not any(lo - .15 * rng <= p <= hi + .15 * rng for _, lo, hi in boxes)
    for i, lo, hi in boxes: M.append(dict(k='box', i=T(i), i2='end', p0=lo, p1=hi))
    bsl = [i for i in bsl if free(B[i][2])]; ssl = [i for i in ssl if free(B[i][3])]
    bi = min(bsl, key=lambda i: B[i][2]) if bsl else None; si = max(ssl, key=lambda i: B[i][3]) if ssl else None
    if si is not None: si = min((i for i in ssl if abs(B[i][3] - B[si][3]) < .15 * rng), default=si)   # equal lows: the line starts at the first one
    if bi is not None: bi = min((i for i in bsl if abs(B[i][2] - B[bi][2]) < .15 * rng), default=bi)
    if bi is not None: M.append(dict(k='line', i=T(bi), i2='end', p=B[bi][2], t='BSL'))
    if si is not None: M.append(dict(k='line', i=T(si), i2='end', p=B[si][3], t='SSL', below=1))
    # low resistance liquidity: the two lines along the last pullback
    d = tr == 'down'; lvl = (lambda i: B[i][3]) if d else (lambda i: -B[i][2]); best = []
    first = min(range(max(v0, N - 34), N - 5), key=lvl)
    for a in [first] + [i for i in reversed(L if d else H) if v0 + 1 <= i < N - 5 and i != first]:   # the latest pullback first, then older ones
        end = min(a + 16, N); z = min(range(a + 3, end), key=lambda i: -B[i][2] if d else B[i][3], default=None)
        if z is None or z - a < 4 or abs((B[z][2] - B[a][3]) if d else (B[a][2] - B[z][3])) < 2 * rng: continue
        got = []
        for hi in (1, 0):
            q = edge(B, a, min(N - 1, z + 4) if hi != d else z, hi, d, .3 * rng)   # the back line can run a touch past the turn
            if q: got.append(dict(k='seg', i=T(q[0]), p=q[1], i2=T(q[2]), q=q[3]))
        if len(got) > len(best): best = got
        if len(best) == 2: break
    if len(best) == 2: M += best   # both lines or none, never one on its own
    # last break of structure
    for i in sorted((hh if tr != 'down' else ll), reverse=True):
        if i < v0 or i in (bi, si): continue
        lv = B[i][2] if tr != 'down' else B[i][3]
        j = next((j for j in range(i + 4, N) if (B[j][4] > lv if tr != 'down' else B[j][4] < lv)), None)
        if j and j - i >= 7: M.append(dict(k='line', i=T(i), i2=T(j), p=lv, t='BOS', al='left', **({} if tr != 'down' else {'below': 1}))); break
    wk = next((x[4] for x in reversed(B) if x[0] <= B[-1][0] - 6.5 * 86400), B[0][4])
    info = dict(trend=tr, pos=(px - bot) / (top - bot), week=px / wk - 1, legs=round(rng, 2), bounce=(px - min(x[3] for x in B[-30:])) / (max(x[2] for x in B[-30:]) - min(x[3] for x in B[-30:])))
    return M, info
def spec(k, B, marks, t, n=58, pad=14):
    S = B[-n:]; ts = [x[0] for x in S]; dec = MK[k]['dec']; M = []
    for q in marks:
        q = dict(q); ok = True
        for f in ('i', 'i2'):
            if f not in q: continue
            if q[f] == 'end': q[f] = len(S) + pad - 1
            elif q[f] < ts[0]: q[f] = 0 if q['k'] != 'seg' else None
            else: q[f] = min(range(len(ts)), key=lambda j: abs(ts[j] - q[f]))
            ok = ok and q[f] is not None
        if ok: M.append(q)
    rows = [[dt.datetime.fromtimestamp(x[0], UK).strftime('%d %H:%M')] + [round(v, dec) for v in x[1:]] for x in S]; ys = [r[3] for r in rows] + [r[2] for r in rows] + [q[f] for q in M for f in ('p', 'p0', 'p1', 'q') if f in q]
    lo, hi = min(ys), max(ys); p = (hi - lo) * .09; st = min((5, 10, 20, 25, 50, 100, 200, 500), key=lambda s: abs((hi - lo + 2 * p) / s - 15))
    return dict(sym=MK[k]['sym'], icon=MK[k]['sym'], tf='4h', tfl='4H', tfs='4h', tickEvery=240, dec=dec, clock=t.strftime('%H:%M'), battery=40 + t.toordinal() % 45, date=t.strftime('%d/%m/%Y'), bars=rows,
                view=dict(i0=-1, i1=len(S) + pad, p0=lo - p, p1=hi + p), step=st, marks=M, countdown='00:00', avatar=None)
def draw(specs, outs):
    from playwright.async_api import async_playwright
    async def go():
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--allow-file-access-from-files']); pg = await b.new_page(viewport={'width': 1284, 'height': 2778})
            for s, o in zip(specs, outs):
                await pg.goto('file://' + HERE + '/chart/mobile_fc.html'); await pg.evaluate('document.fonts.ready'); await pg.evaluate('s=>draw(s)', s); await pg.wait_for_timeout(300)
                await (await pg.query_selector('canvas')).screenshot(path=o, type='jpeg', quality=92)
            await b.close()
    asyncio.run(go())

# ---------- the words, when the code has to write them itself. Week number picks the line, so nothing repeats for weeks ----------
TX = json.load(open(os.path.join(HERE, 'sunday_words.json')))
def week(d): m = d + dt.timedelta(days=1); return m, m + dt.timedelta(days=4)
fd = lambda d: f"{d.day} {d.strftime('%b')}"
def title(d): a, b = week(d); return f'**WEEKLY OUTLOOK | {fd(a)} TO {fd(b)}**'.upper()
def pick(L, d, salt=0): return L[(d.toordinal() // 7 + salt * 3) % len(L)]
def outlook(d, inf, hol):
    s = [title(d), pick(TX['open'], d)]
    for j, k in enumerate(('GOLD', 'NAS')):
        i = inf[k]; t = i['trend']; b = i['bounce']
        c = ('up_high' if i['pos'] > .75 else 'up_pull') if t == 'up' else ('down_low' if b < .33 else 'down_bounce') if t == 'down' else 'mixed'
        s.append(f"**{MK[k]['name']}**\n" + pick(TX[c], d, j))
    s.append(TX['holiday'] if hol else pick(TX['close'], d)); return '\n\n'.join(s)
def headline(q, need, bad=r'\?|opinion|podcast|live:|how to|what to|why |explained|price today'):
    x = R.get('https://news.google.com/rss/search?' + urllib.parse.urlencode(dict(q=q, hl='en-GB', gl='GB', ceid='GB:en')), 3)
    good = ('Reuters', 'CNBC', 'Bloomberg', 'Financial Times', 'BBC', 'The Guardian', 'WSJ', 'Yahoo Finance', 'MarketWatch', 'investingLive', 'Investing.com', 'Kitco', 'FXStreet', 'Morningstar', 'AP News', 'CNN')
    c = []
    for t, l, s in R.items(x.decode('utf-8', 'replace')) if x else []:
        h, _, src = t.rpartition(' - '); r = next((n for n, g in enumerate(good) if src.lower().startswith(g.lower())), None)
        if h and r is not None and re.search(need, h, re.I) and not re.search(bad, h, re.I) and 25 < len(h) < 115: c.append((r, -s.timestamp(), h.strip(), good[r], l))
    return min(c)[2:] if c else None
def move(sym):
    b = bars(sym, '1D', 12); p = next((x[4] for x in reversed(b) if x[0] <= b[-1][0] - 6 * 86400), b[0][4]); return b[-1][4], b[-1][4] / p - 1, b[-1][4] - p
def breakdown(d, events):
    P = ['**DWY BREAKDOWN (2-minute read)**']; src = []
    def link(h, w): src.append(f'[{h[1]} ({w})]({h[2]})'); return h[0].rstrip('.')
    try:
        _, dx, _ = move('TVC:DXY'); _, _, y = move('TVC:US10Y'); a = 'up' if dx > .002 else 'down' if dx < -.002 else 'flat'; r = 'up' if y > .03 else 'down' if y < -.03 else 'flat'
        s = pick(TX['rates'][a if a == r or r == 'flat' else r if a == 'flat' else 'split'], d)
    except Exception as ex: print('dollar', ex, file=sys.stderr); s = TX['rates_plain']
    h = headline('federal reserve interest rates when:7d', r'(\bfed\b|federal reserve).*(rate|hike|cut|inflation)|(rate|hike|cut|inflation).*(\bfed\b|federal reserve)'); P.append(s + (f". The big one on rates this week was \"{link(h, 'rates')}\"" if h else ''))
    try:
        _, o, _ = move('TVC:UKOIL'); s = pick(TX['oil']['up' if o > .015 else 'down' if o < -.015 else 'flat'], d).format(p=f'{abs(o) * 100:.0f}%')
    except Exception as ex: print('oil', ex, file=sys.stderr); s = ''
    h = headline('oil price when:5d', r'\b(oil|crude|brent)'); s = s + (('. ' if s else '') + f"The headline was \"{link(h, 'oil')}\"" if h else '')
    if s: P.append(s)
    h = headline('goldman OR jpmorgan OR ubs OR "morgan stanley" gold forecast when:10d', r'gold.*(goldman|jpmorgan|j\.p\.|ubs|morgan stanley|bank|forecast|target)|(goldman|jpmorgan|ubs|morgan stanley|bank).*gold')
    if h: P.append(pick(TX['banks'], d).format(h=link(h, 'gold')))
    a, b = week(d); W = ['**Dates to watch (UK time)**']; seen = set(); hol = {}
    for e in events or []:
        try: s = dt.datetime.fromisoformat(e['date']).astimezone(UK)
        except Exception: continue
        if not a <= s.date() <= b: continue
        if e['impact'] == 'High' and e['country'] in R.WHO:
            n = R.nice(e); q = (s.date(), n)
            if q in seen: continue
            seen.add(q); W.append((s, f"{s.strftime('%A')} {R.clock(s)}: {n}"))
        if e['impact'] == 'Holiday' and e['country'] in ('USD', 'GBP') and 'bank holiday' in e['title'].lower(): hol.setdefault(s.date(), set()).add('US' if e['country'] == 'USD' else 'UK')
    for x, c in hol.items(): W.append((dt.datetime(x.year, x.month, x.day, tzinfo=UK), f"{x.strftime('%A')}: {' + '.join(sorted(c))} bank holiday"))
    rows = [x[1] for x in sorted(W[1:], key=lambda x: x[0])][:9]; P.append('\n'.join([W[0]] + (rows or ['Nothing big in the diary this week'])))
    if src: P.append('Sources: ' + ', '.join(dict.fromkeys(src)))
    return '\n\n'.join(P)

# ---------- checks on anything before it goes in the room ----------
def check(j, d):
    bad = []; o = j.get('outlook', ''); b = j.get('breakdown', ''); plain = lambda s: re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', s).replace('**', '')
    if j.get('date') != str(d): bad.append('wrong date')
    if not o.startswith(title(d)): bad.append('outlook title should be ' + title(d))
    if not b.startswith('**DWY BREAKDOWN (2-minute read)**'): bad.append('breakdown title')
    if not 300 < len(plain(o)) <= 1000: bad.append(f'outlook length {len(plain(o))}')
    if not 400 < len(plain(b)) <= 2500: bad.append(f'breakdown length {len(plain(b))}')
    if re.search(r'\d[\d,]{3,}', plain(o).split('\n', 1)[-1]): bad.append('exact price in the outlook')
    if re.search(r'\b(guarantee|we go risk free|limit order|pips|buy here|sell here|sniper|claude|as an ai)\b', plain(o + b), re.I): bad.append('banned words')
    if len(re.findall(r'\]\(https://', b)) < 2 and not j.get('auto'): bad.append('needs at least 2 sources')
    if [c.get('m') for c in j.get('charts', [])] != ['GOLD', 'NAS']: bad.append('needs GOLD then NAS charts')
    for c in j.get('charts', []):
        k = [q.get('k') for q in c.get('marks', [])]
        if k.count('box') < 1 or k.count('seg') < 2: bad.append(f"{c.get('m')} chart needs a key level box and both low resistance lines")
    return bad
def written(d):
    p = os.path.join(HERE, 'sunday', f'{d}.json')   # optional: one written by hand for that Sunday
    return json.load(open(p)) if os.path.exists(p) else None
def auto(d, C):
    ev = R.get(R.CAL); ev = json.loads(ev) if ev else []; a, b = week(d); inf = {}; ch = []
    for k in ('GOLD', 'NAS'): M, inf[k] = automark(C[k]); ch.append(dict(m=k, marks=M))
    print(json.dumps(inf)); hol = any(e['impact'] == 'Holiday' and e['country'] == 'USD' for e in ev if a <= dt.datetime.fromisoformat(e['date']).date() <= b)
    return dict(date=str(d), auto=1, outlook=outlook(d, inf, hol), breakdown=breakdown(d, ev), charts=ch)
def run(chat, d=None, src='best'):
    d = d or R.now().date(); live = chat == R.ROOM; up = int(dt.datetime(d.year, d.month, d.day, 21, tzinfo=UK).timestamp()); C = {k: candles(k, up) for k in MK}; j = None
    if src != 'auto':
        j = written(d); bad = check(j, d) if j else ['none for ' + str(d)]
        if bad: print('not using the written one:', bad); j = None
    if not j:
        j = auto(d, C); bad = [x for x in check(j, d) if 'chart' not in x]
        if bad: print('::warning::auto version:', bad)
        if live and any('banned' in x or 'price' in x or 'title' in x for x in bad): sys.exit('auto version failed a check, nothing sent')
    t = R.now(); im = {}
    outs = [f'/tmp/sun_{c["m"]}.jpg' for c in j['charts']]; draw([spec(c['m'], C[c['m']], c['marks'], t) for c in j['charts']], outs)
    for i, o in enumerate(outs): im[f'p{i}'] = o
    if chat is None: return j
    if live: R.hold(18, 0)
    R.tg('sendMediaGroup', {'chat_id': chat, 'media': json.dumps([dict(type='photo', media='attach://' + k, **({'caption': R.rich(j['outlook']), 'parse_mode': 'HTML'} if i == 0 else {})) for i, k in enumerate(im)])}, im)
    time.sleep(3); R.text(chat, R.rich(j['breakdown'])); print('sent the', 'automatic one' if j.get('auto') else 'written one'); return j
if __name__ == '__main__':   # python3 sunday.py draft 2027-01-03  -> charts in /tmp + draft.json   |   python3 sunday.py check file.json 2027-01-03
    a = sys.argv[1:]; d = dt.date.fromisoformat(a[-1])
    if a[0] == 'draft': j = run(None, d, 'auto'); json.dump(j, open('draft.json', 'w'), indent=1, ensure_ascii=False); print('draft.json, /tmp/sun_GOLD.jpg, /tmp/sun_NAS.jpg'); print(j['outlook'], '\n\n----\n\n', j['breakdown'], sep='')
    if a[0] == 'check':
        j = json.load(open(a[1])); print(check(j, d) or 'all checks passed'); C = {k: candles(k) for k in MK}; draw([spec(c['m'], C[c['m']], c['marks'], R.now()) for c in j['charts']], [f'/tmp/sun_{c["m"]}.jpg' for c in j['charts']]); print('/tmp/sun_GOLD.jpg /tmp/sun_NAS.jpg')
