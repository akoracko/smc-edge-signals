# DWY MANAGEMENT small messages (Ako 27 Dec 2026). No daily game plan, no daily breakdowns. Weekdays are for trades.
#   plan     : what is due now? prints "<job> <key>" for the dispatcher (nothing = nothing due)
#   news     : 20 minutes before HIGH impact news, USD EUR GBP JPY only
#   breaking : big breaking news only (war, oil, tariffs, surprise rate moves). Two different publishers must carry it, max 2 a day, same topic once a day
#              28 Dec (the US strike on Cuba was missed, Cuba wasn't on the list): 1) US military action ANYWHERE counts, no country list needed
#              2) ANY other story, whatever the subject: 3 publishers carry it, it's new, NASDAQ, gold or oil is moving hard right now,
#                 and the market pages name it as the reason (war, coup, bank collapse etc. don't wait for that last one)
#              3) checks every 2-3 minutes, day and night while the markets are open (no sound 10pm to 6am)
#   sat      : Saturday 12:00 UK, one of 12 posts / polls, in order, so nothing repeats for 12 weeks
#   sunday   : Sunday 18:00 UK, weekly outlook (2 charts) + DWY breakdown, written by room/sunday.py, fully automatic
import sys, os, re, json, time, html, datetime as dt, urllib.request, urllib.parse, uuid
from zoneinfo import ZoneInfo
UK = ZoneInfo('Europe/London'); HERE = os.path.dirname(os.path.abspath(__file__))
ROOM = '-1005637231272'; AKO = '7798538959'
CAL = 'https://nfs.faireconomy.media/ff_calendar_thisweek.json'
SAT0 = dt.date(2027, 1, 2)
now = lambda: dt.datetime.now(UK)
clock = lambda t: t.strftime('%I:%M%p').lstrip('0').lower()

def get(u, tries=3):
    for a in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read()
        except Exception as ex:
            err = ex; time.sleep(6 * (a + 1))
    print('could not read', u, err, file=sys.stderr); return None

def tg(method, data, files=None):
    T = open(os.path.expanduser('~/.smc/token')).read().strip()
    if files:
        b = uuid.uuid4().hex; body = b''
        for k, v in data.items(): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, p in files.items(): body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{k}.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + open(p, 'rb').read() + b'\r\n'
        body += f'--{b}--\r\n'.encode(); h = {'Content-Type': 'multipart/form-data; boundary=' + b}
    else: body = urllib.parse.urlencode(data).encode(); h = {}
    for a in range(6):   # a connection that never opened is tried again; an answer that got lost is not, so nothing goes out twice
        try: r = json.loads(urllib.request.urlopen(urllib.request.Request(f'https://api.telegram.org/bot{T}/{method}', body, h), timeout=60).read()); break
        except urllib.error.HTTPError as ex:
            if ex.code not in (429, 502, 503) or a == 5: sys.exit(f'telegram said no: {method} {ex.code} {ex.read()[:200]}')
        except urllib.error.URLError as ex:
            if a == 5: sys.exit(f'could not reach telegram: {method} {ex.reason}')
        print('trying again', method); time.sleep(8 * (a + 1))
    print('sent', method); return r
def text(chat, t, silent=False): return tg('sendMessage', {'chat_id': chat, 'text': t, 'parse_mode': 'HTML', 'disable_web_page_preview': 'true', 'disable_notification': 'true' if silent else 'false'})
rich = lambda s: re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2">\1</a>', re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(s, quote=False)))

# ---------- 20 minutes before the news ----------
NAMES = [('FOMC Meeting Minutes', 'Fed minutes'), ('Federal Funds Rate', 'Fed interest rate decision'), ('FOMC Statement', 'Fed statement'), ('FOMC Press Conference', 'Fed press conference'),
         ('Non-Farm Employment Change', 'US jobs report (NFP)'), ('Unemployment Claims', 'US jobless claims'), ('Unemployment Rate', 'unemployment rate'), ('Average Hourly Earnings', 'wages'),
         ('Core CPI', 'inflation (CPI)'), ('CPI', 'inflation (CPI)'), ('Core PCE', 'inflation (PCE)'), ('PPI', 'producer prices (PPI)'), ('Core Retail Sales', 'retail sales'), ('Retail Sales', 'retail sales'), ('Advance GDP', 'GDP'), ('Prelim GDP', 'GDP'), ('Final GDP', 'GDP'), ('GDP', 'GDP'),
         ('ISM Manufacturing PMI', 'ISM manufacturing'), ('ISM Services PMI', 'ISM services'), ('JOLTS', 'US job openings'), ('ADP', 'ADP jobs'), ('Main Refinancing Rate', 'ECB interest rate decision'), ('ECB Press Conference', 'ECB press conference'),
         ('Official Bank Rate', 'Bank of England rate decision'), ('BOJ Policy Rate', 'Bank of Japan rate decision')]
WHO = {'USD': 'US', 'EUR': 'Europe', 'GBP': 'UK', 'JPY': 'Japan'}
def nice(ev):
    for a, b in NAMES:
        if a.lower() in ev['title'].lower():
            return b if b.startswith(('Fed', 'US', 'ECB', 'Bank')) else f"{WHO[ev['country']]} {b}"
    return f"{WHO[ev['country']]}: {ev['title']}"
def upcoming(events, t, lo, hi):
    """high impact events that start between lo and hi minutes from t, grouped by start time"""
    g = {}
    for e in events or []:
        if e.get('impact') != 'High' or e.get('country') not in WHO: continue
        try: s = dt.datetime.fromisoformat(e['date']).astimezone(UK)
        except Exception: continue
        if lo <= (s - t).total_seconds() / 60 <= hi:
            n = nice(e); L = g.setdefault(s, [])
            if n not in L: L.append(n)
    for s, L in g.items():   # one clear name when a few come out together
        for top in ('US jobs report (NFP)', 'Fed interest rate decision', 'ECB interest rate decision', 'Bank of England rate decision', 'Bank of Japan rate decision'):
            if top in L: g[s] = [top]; break
    return dict(sorted(g.items()))
def news_text(start, names, mins):
    w = ' + '.join(names[:3]); w = w[0].upper() + w[1:]
    return (f"<b>⚠️ NEWS IN {mins} MINUTES</b>\n\n{html.escape(w)}, {clock(start)} UK\n\n"
            "If your firm doesn't let you trade the news, close your position now.\n\nIf it does, expect a big spike, both ways.")
def job_news(chat):
    ev = get(CAL); g = upcoming(json.loads(ev) if ev else [], now(), 6, 50)
    if not g: print('no high impact news coming up'); return
    s, names = next(iter(g.items())); wait = (s - now()).total_seconds() - 20 * 60
    if wait > 0 and chat == ROOM: time.sleep(wait)
    mins = max(1, round((s - now()).total_seconds() / 60)); mins = 20 if 18 <= mins <= 22 else mins
    text(chat, news_text(s, names, mins), silent=not 6 <= now().hour < 22)

# ---------- breaking news ----------
FEEDS = {'Investing.com': 'https://www.investing.com/rss/news_1.rss', 'BBC': 'https://feeds.bbci.co.uk/news/world/rss.xml', 'BBC Business': 'https://feeds.bbci.co.uk/news/business/rss.xml',
         'MarketWatch': 'https://feeds.content.dowjones.io/public/rss/mw_topstories', 'The Guardian': 'https://www.theguardian.com/world/rss', 'Sky News': 'https://feeds.skynews.com/feeds/rss/world.xml', 'Al Jazeera': 'https://www.aljazeera.com/xml/rss/all.xml',
         'CBS News': 'https://www.cbsnews.com/latest/rss/main', 'Fox News': 'https://moxie.foxnews.com/google-publisher/world.xml', 'New York Times': 'https://rss.nytimes.com/services/xml/rss/nyt/World.xml', 'ABC News': 'https://abcnews.go.com/abcnews/internationalheadlines'}
FAM = lambda f: 'BBC' if f.startswith('BBC') else f
BIG = r'(attack|strike|struck|missile|bomb|invade|invasion|ceasefire|cease-fire|truce|declares? war|peace deal|nuclear|explosion|seiz|blockade|shuts?|closes?|closure|reopen)'
TOPICS = [
 ('hormuz', r'(hormuz|red sea|oil (tanker|field|facilit|refiner)|opec)', BIG + r'|(cuts?|output|production)', "Oil moves first on this. Gold usually follows if people get nervous, so expect it to jump about."),
 ('iran', r'\b(iran|tehran)', BIG, "Gold and oil usually react to this straight away. Expect it to jump about."),
 ('russia', r'\b(russia|ukraine|putin|nato|kremlin)', r'(ceasefire|cease-fire|truce|peace deal|invade|invasion|nuclear|declares? war|article 5)', "Gold and oil usually react to this straight away. Expect it to jump about."),
 ('china', r'\b(china|taiwan|beijing)', r'(invade|invasion|blockade|declares? war|missile|tariff|trade deal)', "This one hits NASDAQ and gold the most. Expect it to jump about."),
 ('fed', r'\b(fed|federal reserve|fomc|warsh)\b', r'(emergency|surprise|unexpected|unscheduled|resign|fired|fires|sacked|steps down)', "Anything to do with rates moves gold and NASDAQ quickly. Expect a spike, both ways."),
 ('tariffs', r'\btariffs?\b', r'(trump|white house|announc|impos|new|scrap|suspend|court)', "Tariff news usually hits NASDAQ first. Expect it to jump about."),
]
SOFT = r"(\?|\b(opinion|analysis|explain\w*|what we know|what to know|how|why|who|podcast|in pictures|review|years? (ago|on)|anniversary|could|may|might|fears|warns?|threat\w*|preview|week ahead|inside|interview|says he|here's|here’s|films?|books?)\b|live:|watch:|: the )"
# US military action anywhere in the world
US = r"(\bu\.s\.|\bus\b|united states|american|\btrump\b|pentagon|white house)"
HIT = r"(\b(launch\w*|carr(y|ies|ied) out|conduct\w*|order\w*|announc\w*|begins?|began|starts?)\b.{0,40}\b(strikes?|air ?strikes?|attacks?|invasion|military operations?|military action|bombing|war)\b|\b(strikes|struck|bombs|bombed|attacks|attacked|invades|invaded)\b|\b(military|precision|air|missile) (strikes?|attacks?|operations?)\b|\bstrikes? (on|against|in)\b|\bdeclares? war\b)"
NOTHIT = r"(strikes? (down|out|back|deal|a deal|a blow)|on strike|union|workers|nurses|walkout|\bboats?\b|vessel|drug|smuggl|shark|heart|cyber|court|judge|police|shooting|\bstreet\b)"
AFTER = r"\b(react\w*|condemn\w*|respond\w*|response|rall(y|ies)|protest\w*|defends?|timeline|key moments|shares|images|leaders|urge[sd]?|lawmakers|braces?|possible|plans?|witness\w*|stocks?|futures|dollar|oil|markets?|cheers|rebukes?|latest|takeover)\b"
LANDS = 'cuba|havana|venezuela|caracas|colombia|mexico|panama|nicaragua|haiti|greenland|iran|tehran|iraq|baghdad|syria|damascus|yemen|houthi|lebanon|hezbollah|israel|gaza|qatar|saudi|egypt|libya|somalia|sudan|nigeria|afghanistan|pakistan|india|north korea|pyongyang|china|taiwan|russia|ukraine|turkey|niger|mali'.split('|')
SAME = {'havana': 'cuba', 'caracas': 'venezuela', 'tehran': 'iran', 'baghdad': 'iraq', 'damascus': 'syria', 'houthi': 'yemen', 'hezbollah': 'lebanon', 'pyongyang': 'north korea'}
WAR = "This kind of news moves NASDAQ, gold and oil straight away. Expect big spikes, both ways."
MOVING = "The market's moving on this right now. Expect it to jump about."
STRONG = r"\b(declares? war|invasion|invades?|coup|missiles?|assassinat\w*|nuclear|bank (collapse\w*|fail\w*|run)|defaults? on|state of emergency|martial law|blockade|explosions?)\b"
# market pages: "Stock futures slip after ...", "Oil jumps as ..."
MARKET = r"\b(stocks?|futures|wall st(reet)?|nasdaq|s&p|dow|gold|oil|crude|dollar|markets?|treasur\w*|yields?|bitcoin)\b"
MOVED = r"\b(falls?|fell|drop\w*|slip\w*|sinks?|sank|slides?|slid|tumbl\w*|plung\w*|dives?|crash\w*|dips?|lower|down|jump\w*|surg\w*|soar\w*|spik\w*|ris(e|es|ing)|rose|climb\w*|rall(y|ies)|gains?|higher|up|sell-?off|rattl\w*|roil\w*)\b"
MWORDS = {w[:6] for w in 'stock stocks future futures wall street nasdaq dow gold oil crude dollar market markets treasury treasuries yields bitcoin falls fell drops dropped slips slip slipped sink sinks slides tumble tumbles tumbled plunge plunges dives crash dips lower down jump jumps surge surges soar soars spike spikes rises rise rose climb climbs rally rallies gains higher selloff rattle rattles prices price shares investors traders trading week month year record high low open opens close closes monday tuesday wednesday thursday friday today live updates tech big chip chips'.split()}
GN = 'https://news.google.com/rss'
SECTIONS = ['/headlines/section/topic/WORLD', '/headlines/section/topic/NATION', '/headlines/section/topic/BUSINESS']
REASON = GN + '/search?q=' + urllib.parse.quote('("stock futures" OR "wall street" OR "stocks fall" OR "stocks drop" OR "stocks slide" OR "stocks jump" OR "nasdaq falls" OR "nasdaq drops" OR "oil jumps" OR "oil falls" OR "oil rises" OR "oil prices" OR "gold prices" OR "gold falls" OR "gold jumps") when:2h') + '&hl=en-US&gl=US&ceid=US:en'
OLD = {'military cuba': '2026-12-28T07:17:00+00:00'}   # missed on the day, so it can't go out hours late
def items(xml):
    out = []
    for m in re.findall(r'<item[\s>].*?</item>', xml, re.S):
        f = lambda t: (re.search(rf'<{t}[^>]*>(.*?)</{t}>', m, re.S) or [0, ''])[1]
        c = lambda s: html.unescape(re.sub(r'<!\[CDATA\[|\]\]>|<[^>]+>', '', s)).strip()
        d = c(f('pubDate')); ts = None
        try:
            from email.utils import parsedate_to_datetime; ts = parsedate_to_datetime(d)
            if ts.tzinfo is None: ts = ts.replace(tzinfo=dt.timezone.utc)
        except Exception:
            try: ts = dt.datetime.fromisoformat(d).replace(tzinfo=dt.timezone.utc)
            except Exception: pass
        if ts: out.append((c(f('title')), c(f('link')), ts))
    return out
def topic(t):
    x = t.lower()
    if re.search(SOFT, x): return None
    for k, a, b, line in TOPICS:
        if re.search(a, x) and re.search(b, x): return k
    return military(x)
def military(x):
    x = x.lower()
    if re.search(SOFT, x) or re.search(NOTHIT, x) or re.search(AFTER, x): return None
    if not (re.search(US, x) and re.search(HIT, x)): return None
    L = [l for l in LANDS if re.search(r'\b' + l, x)]
    return 'military ' + SAME.get(L[0], L[0]) if L else None
AGAIN = r"\b(new|second|third|fresh|another|more|further|wave|again|retaliat\w*|resum\w*|expand\w*)\b"
def fresh(k, ti, rows, t, last, moving):
    """US military action: only the start of it. The same country stays quiet for 3 days, unless 12 hours have passed, the headline says it's a NEW attack and the market is moving hard again."""
    if not k.startswith('military'): return True
    if last: h = (t - dt.datetime.fromisoformat(last)).total_seconds() / 3600; return h >= 72 or (h >= 12 and moving and bool(re.search(AGAIN, ti.lower())))
    return moving or not any(topic(ti) == k and 3 * 3600 < (t - s).total_seconds() < 72 * 3600 for p, ti, l, s in rows)
def market():
    """how far NASDAQ, gold and oil moved in the last 40 minutes, in %. True = one of them is moving hard"""
    hard = False
    for sym, lim in (('NQ=F', 0.5), ('GC=F', 0.6), ('CL=F', 2.0)):
        try:
            j = json.loads(get(f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=5m&range=1d', 1))['chart']['result'][0]
            c = [(a, b) for a, b in zip(j['timestamp'], j['indicators']['quote'][0]['close']) if b]
            n = c[-1]; old = [b for a, b in c if n[0] - a <= 2400]
            if time.time() - n[0] > 1200: continue   # market shut
            mv = max((n[1] / o - 1) * 100 for o in old), min((n[1] / o - 1) * 100 for o in old); mv = max(mv, key=abs)
            print(sym, f'{mv:+.2f}%'); hard = hard or abs(mv) >= lim
        except Exception as ex: print('no price for', sym, type(ex).__name__)
    return hard
def google():
    """Google's own story groups (World, US, Business): [(title, link, time, publishers in the group)]"""
    out = []
    for u in SECTIONS:
        x = get(GN + u + '?hl=en-US&gl=US&ceid=US:en', 1)
        for m in re.findall(r'<item>.*?</item>', (x or b'').decode('utf-8', 'replace'), re.S):
            it = items(m)
            if not it: continue
            pubs = {html.unescape(p) for p in re.findall(r'<font[^>]*>(.*?)</font>', html.unescape((re.search(r'<description>(.*?)</description>', m, re.S) or [0, ''])[1]))}
            src = html.unescape((re.search(r'<source[^>]*>(.*?)</source>', m) or [0, ''])[1])
            out.append((it[0][0].rsplit(' - ', 1)[0], it[0][1], it[0][2], src, pubs | {src}))
    return out
def reasons():
    """what the market pages say moved the market: [(title, time)]"""
    x = get(REASON, 1); L = items((x or b'').decode('utf-8', 'replace'))
    return [(ti.rsplit(' - ', 1)[0], s) for ti, l, s in L if not ti.endswith(' - Nasdaq') and re.search(MARKET, ti.lower()) and re.search(MOVED, ti.lower())]
def cluster(rows, groups, why, t, hours=1.5):
    """any other story, whatever the subject. Only used when the market is moving hard. Returns (key, a, b) or None."""
    age = lambda s: (t - s).total_seconds() / 3600
    core = lambda ti: words(ti) - MWORDS
    story = lambda ti: not re.search(r'\| [A-Z][\w’\'-]+ [A-Z][\w’\'-]+$|^Now |[Dd]eclines to', ti) and not re.search(SOFT, ti.lower()) and not re.search(AFTER, ti.lower())
    everything = [(ti, s) for p, ti, l, s in rows] + [(g[0], g[2]) for g in groups]
    named = [core(ti) for ti, s in why if 0 <= age(s) < 2]
    best = None
    for p, ti, l, s in [r for r in rows] + [(g[3], g[0], g[1], g[2]) for g in groups]:
        if not 0 <= age(s) < hours or not story(ti): continue
        w = core(ti); grp = next((g[4] for g in groups if g[0] == ti), set())
        same = [r for r in rows if FAM(r[0]) != FAM(p) and 0 <= age(r[3]) < hours and len(w & core(r[1])) >= 3]
        pubs = {FAM(r[0]) for r in same} | {FAM(x) for x in grp} | {FAM(p)}
        if len(pubs) < 3: continue
        if any(age(s2) >= 3 and len(w & core(ti2)) >= 4 for ti2, s2 in everything): continue   # been around for hours = not breaking
        votes = sum(len(w & n) >= 2 for n in named)
        key = {x for n in named if len(w & n) >= 2 for x in w & n}   # the words the market pages use for it
        if key and any(age(s2) >= 3 and len(key & core(ti2)) >= 2 for ti2, s2 in everything): continue   # same event, hours old
        if votes < 2 and not re.search(STRONG, ti.lower()): continue
        if best is None or votes > best[0]: best = (votes, (p, ti, l, s), same[0] if same else None, sorted(pubs - {FAM(p)})[:1])
    if not best: return None
    v, a, b, other = best
    return 'other ' + ' '.join(sorted(core(a[1]))[:6]), a, b or ((other or [''])[0], a[1], a[2], a[3])
STOP = set('the a an of to in on for and as at by with after over from is are be its his her says say said new amid into us u.s. uk has have will that this it'.split())
words = lambda t: {w[:6] for w in re.findall(r"[a-z][a-z'-]{2,}", t.lower()) if w not in STOP}
def find(rows, t, hours=1.5):
    """rows = (publisher, title, link, time). A story counts when two different publishers carry the same topic with shared words in the last `hours`."""
    c = [(p, ti, l, s, topic(ti)) for p, ti, l, s in rows if 0 <= (t - s).total_seconds() < hours * 3600 and topic(ti)]
    c.sort(key=lambda r: r[3])
    for i, a in enumerate(c):
        for b in c[i + 1:]:
            if a[4] == b[4] and FAM(a[0]) != FAM(b[0]) and len(words(a[1]) & words(b[1])) >= (2 if a[4].startswith('military') else 3): return a[4], a, b
def breaking_text(k, a, b):
    line = WAR if k.startswith('military') else MOVING if k.startswith('other') else next(x[3] for x in TOPICS if x[0] == k); hd = re.sub(r'\s+[-|]\s+[^-|]+$', '', a[1]).rstrip('.')
    e = html.escape
    return f"<b>🚨 BREAKING: {e(hd)}</b>\n\n{line}\n\nSource: <a href=\"{e(a[2])}\">{e(FAM(a[0]))}</a>, <a href=\"{e(b[2])}\">{e(FAM(b[0]))}</a>"
def pick(rows, t, done, last, moving, extra=lambda: ([], [])):
    """the one story to send now, or None. done = topics sent today, last = when each US military story went out"""
    rows = [r for r in rows if r[3] <= t]
    ok = [r for r in rows if topic(r[1]) and topic(r[1]) not in done and fresh(topic(r[1]), r[1], rows, t, last.get(topic(r[1])), moving)]
    hit = find(ok, t)
    if hit or not moving: return hit
    groups, why = extra(); hit = cluster([r for r in rows if not topic(r[1])], [g for g in groups if not topic(g[0])], why, t)
    if not hit: return None
    w = words(hit[1][1]); sent = [set(d.split(' ')[1:]) for d in [*done, *(k for k, v in last.items() if (t - dt.datetime.fromisoformat(v)).total_seconds() < 72 * 3600)] if d.split(' ')[0] in ('other', 'military')]
    return None if any({x[:6] for x in d} & w if len(d) == 1 else len(d & w) >= 2 for d in sent) else hit   # the same story never goes out twice
def job_breaking(chat):
    sp = os.path.expanduser('~/.smc/breaking.json'); live = chat == ROOM
    try: st = json.load(open(sp))
    except Exception: st = {}
    last = {**OLD, **st.get('last', {})}
    for turn in range(6 if live else 1):   # live: looks every 2.5 minutes until the next run takes over
        if turn: time.sleep(150)
        d = str(now().date()); done = st.get(d, [])
        if len(done) >= 2: print('already 2 today'); return
        rows = []; n = 0
        for p, u in FEEDS.items():
            x = get(u, 1)
            if x: L = items(x.decode('utf-8', 'replace')); rows += [(p, *i) for i in L]; n += bool(L)
        print('news sites read:', n, 'of', len(FEEDS)); t = dt.datetime.now(dt.timezone.utc)
        hit = pick(rows, t, done, last, market(), lambda: (google(), reasons()))
        if not hit: print('nothing big'); continue
        text(chat, breaking_text(*hit), silent=not 6 <= now().hour < 22)
        if live:
            if hit[0].startswith('military'): last[hit[0]] = t.isoformat()
            json.dump({d: done + [hit[0]], 'last': last}, open(sp, 'w'))
            if os.environ.get('GITHUB_OUTPUT'): open(os.environ['GITHUB_OUTPUT'], 'a').write('posted=1\n')
        return

# ---------- Saturday ----------
def job_sat(chat, day=None):
    S = json.load(open(os.path.join(HERE, 'sat.json'))); d = day or now().date(); n = (d - SAT0).days // 7 % len(S); x = S[n]
    if chat == ROOM: hold(12, 0)
    if isinstance(x, list): tg('sendPoll', {'chat_id': chat, 'question': x[0], 'options': json.dumps(x[1]), 'is_anonymous': 'true'})
    else: text(chat, rich(x))
def hold(h, m):
    t = now().replace(hour=h, minute=m, second=0, microsecond=0); s = (t - now()).total_seconds()
    if s > 0: time.sleep(s)
# ---------- Sunday ----------
def job_sunday(chat, day=None):
    import sunday; sunday.run(chat, day)   # prices, charts, words and news all made in the cloud (room/sunday.py)

# ---------- what is due (used by the dispatcher every 20 minutes) ----------
def due(t, events):
    m = t.hour * 60 + t.minute; wd = t.weekday(); out = []
    g = upcoming(events, t, 21, 46)
    if g and wd < 5: s = next(iter(g)); out.append(('news', s.strftime('%Y-%m-%d %H%M')))
    if (wd < 4 or (wd == 4 and m < 22 * 60) or (wd == 6 and m >= 22 * 60)): out.append(('breaking', t.strftime('%Y-%m-%d %H%M')))
    if wd == 5 and 11 * 60 + 20 <= m < 13 * 60 and t.date() >= SAT0: out.append(('sat', str(t.date())))
    if wd == 6 and 17 * 60 + 20 <= m < 19 * 60 and t.date() >= dt.date(2027, 1, 3):   # 27 Dec was scheduled by hand
        out.append(('sunday', str(t.date())))
    return out
if __name__ == '__main__':
    j = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else 'test'
    if j == 'plan':
        ev = get(CAL, 2); print('\n'.join(' '.join(x) for x in due(now(), json.loads(ev) if ev else [])))
    else: {'news': job_news, 'breaking': job_breaking, 'sat': job_sat, 'sunday': job_sunday}[j](ROOM if mode == 'live' else AKO)
