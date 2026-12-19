"""DWY Management room add-on (Ako's DWY spec, 18 Dec 2026). Loaded ONLY by signals.yml (env DWY=1), never by Free Signals.
Adds to every signal: an entry zone + limit level, risk per trade, the reason for the trade, the plan, and a news warning.
Adds live calls on each TP, a news alert while a trade is open, and a stop-trading-today alert after 2 losses in a session.
Strategy rules, entries, stops and TPs are NOT changed."""
import os, json, time, datetime as dt, urllib.request
from zoneinfo import ZoneInfo

UK = ZoneInfo('Europe/London')
ZONE_R = 0.1          # entry zone = entry .. entry + 0.1R against you (Monte Carlo: fills worse than ~0.1R cut payout odds hard)
RISK_TXT = '0.5% of your account per trade'   # Monte Carlo 11 Dec: taking every signal at 0.5% = lowest blow-up rate on prop rules
MAX_LOSSES = 2        # stop trading today after 2 losses in one session
CCY = {'GER40': ('EUR',), 'GBPJPY': ('GBP', 'JPY'), 'GBPUSD': ('GBP', 'USD'), 'XAUUSD': ('USD',), 'NAS100': ('USD',), 'JPN225': ('JPY',)}
FEED = 'https://nfs.faireconomy.media/ff_calendar_thisweek.json'
D = os.path.expanduser('~/.smc')


def on():
    return os.environ.get('DWY') == '1'


def _f(x, dec):
    return f'{x:.{dec}f}'


def _news_all():
    """High-impact events this week, cached once per runner (the feed rate-limits)."""
    p = os.path.join(D, 'ff_week.json')
    try:
        if time.time() - os.path.getmtime(p) < 6 * 3600: return json.load(open(p))
    except Exception: pass
    for a in range(3):
        try:
            ev = json.loads(urllib.request.urlopen(urllib.request.Request(FEED, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read())
            ev = [e for e in ev if e.get('impact') == 'High']
            os.makedirs(D, exist_ok=True); json.dump(ev, open(p, 'w')); return ev
        except Exception:
            time.sleep(10)
    return None


def news_near(name, t0, before_min, after_min):
    """High-impact events for this market's currencies between t0-before and t0+after (epoch secs). None = feed down."""
    ev = _news_all()
    if ev is None: return None
    out = []
    for e in ev:
        if e.get('country') not in CCY.get(name, ()): continue
        try: t = dt.datetime.fromisoformat(e['date']).timestamp()
        except Exception: continue
        if t0 - before_min * 60 <= t <= t0 + after_min * 60:
            out.append((t, e['country'], e.get('title', 'news')))
    return sorted(out)


def reason(cfg, side):
    up = side == 'buy'; f = cfg['family']; n = cfg['name']
    if f == 'PDB': return f"{n} broke {'above' if up else 'below'} yesterday's {'high' if up else 'low'} after the open"
    if f == 'ORB': return f"{n} closed {'above' if up else 'below'} its first {cfg['rng']}-min opening range"
    if f == 'MOMO': return f"strong {'bullish' if up else 'bearish'} momentum candle broke the recent {'highs' if up else 'lows'}"
    return cfg.get('label', n)


def entry_text(cfg, side, e, sl, tps, dec, now=None):
    n = cfg['name']; sgn = 1 if side == 'buy' else -1; risk = abs(e - sl)
    worst = e + sgn * risk * ZONE_R
    lo, hi = (e, worst) if side == 'buy' else (worst, e)
    lines = [f"🚨 {n} {side.upper()} NOW @ {_f(e, dec)}", '',
             f"✅ ENTRY ZONE: {_f(lo, dec)} – {_f(hi, dec)}",
             f"Price already past {_f(worst, dec)}? SKIP this one, or set a {side.upper()} LIMIT at {_f(e, dec)}.", '',
             f"SL: {_f(sl, dec)}", ''] + [f"TP{k+1}: {_f(v, dec)}" for k, v in enumerate(tps)] + ['',
             f"📊 RISK: {RISK_TXT}",
             f"📌 WHY: {reason(cfg, side)}",
             "🎯 PLAN: set your SL + TP5 and let it run. We'll call every move here."]
    nn = news_near(n, now or time.time(), 15, 90)
    if nn:
        t, c, title = nn[0]
        lines += ['', f"⚠️ NEWS at {dt.datetime.fromtimestamp(t, UK).strftime('%H:%M')} UK: {c} {title}. If your prop firm has news rules, skip this trade."]
    return '\n'.join(lines)


def tp_call(n):
    if n >= 5: return "🏁 ALL 5 TARGETS HIT. Trade closed. Well done if you held it."
    if n == 1: return "👉🏻 HOLD. Leave your SL + TP5 in place. Next target: TP2."
    if n == 4: return "👉🏻 HOLD for TP5. One more to go."
    return f"👉🏻 HOLD for TP{n+1}–TP5. No action needed."


# ---------- stop trading today (shared by the engines running side by side in one session) ----------
def _lpath(day):
    return os.path.join(D, f'dwy_losses_{day}.json')


def blocked(day):
    try: return json.load(open(_lpath(day))).get('stopped', False)
    except Exception: return False


def record_loss(day, name, post):
    """Call when a trade hits its original stop. Posts the stop-trading alert once, when losses reach MAX_LOSSES."""
    os.makedirs(D, exist_ok=True)
    try: s = json.load(open(_lpath(day)))
    except Exception: s = {'losses': [], 'stopped': False}
    s['losses'].append(name)
    if len(s['losses']) >= MAX_LOSSES and not s['stopped']:
        s['stopped'] = True
        json.dump(s, open(_lpath(day), 'w'))
        post("⛔ STOP TRADING FOR TODAY\n\n2 losses today. Protect your daily drawdown: no more trades today, from us or on your own.\n\nWe go again next session 💪")
        return
    json.dump(s, open(_lpath(day), 'w'))


# ---------- news alert while a trade is open ----------
def news_tick(tr, name, post):
    """Once per event: warn 10 min before high-impact news while the trade is still open."""
    if tr.get('status') != 'open': return
    nn = news_near(name, time.time(), -1, 12)   # events starting 1–12 min from now
    if not nn: return
    seen = tr.setdefault('news_warned', [])
    for t, c, title in nn:
        k = f'{int(t)}{c}'
        if k in seen: continue
        seen.append(k)
        post(f"⚠️ {name}: {c} {title} at {dt.datetime.fromtimestamp(t, UK).strftime('%H:%M')} UK\n\nIf your prop firm has news rules, close this trade now. Otherwise hold, SL + TP5 stay in place.")
