# DWY MANAGEMENT small messages (Ako 27 Dec 2026). No daily game plan, no daily breakdowns. Weekdays are for trades.
#   plan     : what is due now? prints "<job> <key>" for the dispatcher (nothing = nothing due)
#   news     : 20 minutes before HIGH impact news, USD EUR GBP JPY only
#   breaking : big breaking news only (war, oil, tariffs, surprise rate moves). Two different publishers must carry it, max 2 a day, same topic once a day
#   sat      : Saturday 12:00 UK, one of 12 posts / polls, in order, so nothing repeats for 12 weeks
#   sunday   : Sunday 18:00 UK, weekly outlook (2 charts) + DWY breakdown, from room/sunday/<date>/ ; no folder for that date = nothing is sent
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
    try: r = json.loads(urllib.request.urlopen(urllib.request.Request(f'https://api.telegram.org/bot{T}/{method}', body, h), timeout=60).read())
    except urllib.error.HTTPError as ex: sys.exit(f'telegram said no: {method} {ex.code} {ex.read()[:200]}')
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
         'MarketWatch': 'https://feeds.content.dowjones.io/public/rss/mw_topstories', 'The Guardian': 'https://www.theguardian.com/world/rss', 'Sky News': 'https://feeds.skynews.com/feeds/rss/world.xml', 'Al Jazeera': 'https://www.aljazeera.com/xml/rss/all.xml'}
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
SOFT = r"(\?|opinion|analysis|explain|what we know|what to know|how |why |who |live:|watch:|podcast|in pictures|review|years? (ago|on)|anniversary|could|may |might|fears|warns?|threat|preview|week ahead|inside |interview|says he|here's|here’s|: the |film|book)"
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
STOP = set('the a an of to in on for and as at by with after over from is are be its his her says say said new amid into us u.s. uk has have will that this it'.split())
words = lambda t: {w[:6] for w in re.findall(r"[a-z][a-z'-]{2,}", t.lower()) if w not in STOP}
def find(rows, t, hours=1.5):
    """rows = (publisher, title, link, time). A story counts when two different publishers carry the same topic with shared words in the last `hours`."""
    c = [(p, ti, l, s, topic(ti)) for p, ti, l, s in rows if 0 <= (t - s).total_seconds() < hours * 3600 and topic(ti)]
    c.sort(key=lambda r: r[3])
    for i, a in enumerate(c):
        for b in c[i + 1:]:
            if a[4] == b[4] and FAM(a[0]) != FAM(b[0]) and len(words(a[1]) & words(b[1])) >= 3: return a[4], a, b
def breaking_text(k, a, b):
    line = next(x[3] for x in TOPICS if x[0] == k); hd = re.sub(r'\s+[-|]\s+[^-|]+$', '', a[1]).rstrip('.')
    e = html.escape
    return f"<b>🚨 BREAKING: {e(hd)}</b>\n\n{line}\n\nSource: <a href=\"{e(a[2])}\">{e(FAM(a[0]))}</a>, <a href=\"{e(b[2])}\">{e(FAM(b[0]))}</a>"
def job_breaking(chat):
    sp = os.path.expanduser('~/.smc/breaking.json')
    try: st = json.load(open(sp))
    except Exception: st = {}
    d = str(now().date()); st = {k: v for k, v in st.items() if k == d}; done = st.setdefault(d, [])
    if len(done) >= 2: print('already 2 today'); return
    rows = []
    for p, u in FEEDS.items():
        x = get(u, 1)
        if x: L = items(x.decode('utf-8', 'replace')); rows += [(p, *i) for i in L]; print(p, len(L))
    hit = find([r for r in rows if topic(r[1]) not in done], dt.datetime.now(dt.timezone.utc))
    if not hit: print('nothing big'); return
    text(chat, breaking_text(*hit), silent=False)
    if chat == ROOM:
        done.append(hit[0]); json.dump(st, open(sp, 'w'))
        if os.environ.get('GITHUB_OUTPUT'): open(os.environ['GITHUB_OUTPUT'], 'a').write('posted=1\n')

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
    p = os.path.join(HERE, 'sunday', str(day or now().date()))
    if not os.path.exists(p + '/outlook.txt'): print('no outlook written for', p, '-> nothing sent'); return
    if chat == ROOM: hold(18, 0)
    a = rich(open(p + '/outlook.txt').read().strip()); im = {f'p{i}': f'{p}/{f}' for i, f in enumerate(sorted(x for x in os.listdir(p) if x.endswith('.jpg')))}
    tg('sendMediaGroup', {'chat_id': chat, 'media': json.dumps([dict(type='photo', media='attach://' + k, **({'caption': a, 'parse_mode': 'HTML'} if i == 0 else {})) for i, k in enumerate(im)])}, im)
    time.sleep(3); text(chat, rich(open(p + '/breakdown.txt').read().strip()))

# ---------- what is due (used by the dispatcher every 20 minutes) ----------
def due(t, events):
    m = t.hour * 60 + t.minute; wd = t.weekday(); out = []
    g = upcoming(events, t, 21, 46)
    if g and wd < 5: s = next(iter(g)); out.append(('news', s.strftime('%Y-%m-%d %H%M')))
    if wd < 5 and 6 * 60 + 30 <= m < 21 * 60: out.append(('breaking', t.strftime('%Y-%m-%d %H%M')))
    if wd == 5 and 11 * 60 + 20 <= m < 13 * 60 and t.date() >= SAT0: out.append(('sat', str(t.date())))
    if wd == 6 and 17 * 60 + 20 <= m < 19 * 60: out.append(('sunday', str(t.date())))
    return out
if __name__ == '__main__':
    j = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else 'test'
    if j == 'plan':
        ev = get(CAL, 2); print('\n'.join(' '.join(x) for x in due(now(), json.loads(ev) if ev else [])))
    else: {'news': job_news, 'breaking': job_breaking, 'sat': job_sat, 'sunday': job_sunday}[j](ROOM if mode == 'live' else AKO)
