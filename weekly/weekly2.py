"""Saturday weekly posts, new RapidPass brand (Ako approved 26 Dec 2026):
  DWY MANAGEMENT        10:30 UK  weekly recap + trade of the week   (SMC Edge signals chat)
  JACOBSMC FREE SIGNALS 10:45 UK  weekly recap + trade of the week   (OFF for now, Ako 30 Dec 2026 16:30: FS_ON)
Recap shows winning trades only (no break-even, no stop-outs, Ako 26 Dec). The full numbers still go privately to Ako.
The week is rebuilt by replaying the engines on real history (content pack weekstats.py), so no stored state is needed.
Usage: weekly2.py live|test [monday YYYY-MM-DD]   (test = everything to Ako's chat, no waiting)"""
import sys, os, time, random, datetime as dt
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/claude/smc'); sys.path.insert(0, '/home/claude/smc/content'); sys.path.insert(0, HERE)
import weekstats, tg, newcards
UK = ZoneInfo('Europe/London')
FS_CHAT = '-1005667126911'
DWY_ENGINES = [('e6_jpn_run', 'JPN225', 'Asia', (0, 1, 2, 3, 4)), ('e6_ger_run', 'GER40', 'London', (0, 1, 2, 3, 4)),
               ('e6_gu_run', 'GBPUSD', 'London', (0, 1, 2, 3, 4)), ('e6_nas_run', 'NAS100', 'New York', (0, 1, 2, 3, 4)),
               ('e6_gold_run', 'XAUUSD', 'New York', (0, 1, 2, 3, 4))]   # the live DWY line-up (signals.yml, v18)
_D = (0, 1, 2, 3, 4)
DWY_MIX = [('e6_jpn_run', 'JPN225', 'Asia', _D), ('m_ger_run', 'GER40', 'London', _D), ('m_uj_run', 'USDJPY', 'London', _D), ('m_nzj_run', 'NZDJPY', 'London', _D),
           ('m_nas_run', 'NAS100', 'New York', _D), ('m_gold_run', 'XAUUSD', 'New York', _D), ('m_spx_run', 'SPX500', 'New York', _D), ('m_gerny_run', 'GER40', 'New York', _D)]
DWY_MAX2 = [('d_ger_run', 'GER40', 'London', _D), ('d_nas_run', 'NAS100', 'New York', _D), ('d_gold_run', 'XAUUSD', 'New York', _D), ('d_gerny_run', 'GER40', 'New York', _D)]
CAP0 = dt.date(2026, 12, 29)   # from New York that day: Gold, GER40 and NASDAQ only, never more than 2 trades open (Ako 29 Dec 2026)
def dwy_engines(mon):
    """old line-up up to Mon 28 Dec, the mix in London on Tue 29 Dec, the 3 markets from New York that day"""
    if mon < dt.date(2026, 12, 28): return DWY_ENGINES
    if mon > dt.date(2026, 12, 28): return DWY_MAX2
    return [DWY_ENGINES[0][:3] + ((0, 1),)] + [(m, a, s, (0,)) for m, a, s, _ in DWY_ENGINES[1:]] + [(m, a, s, (1,)) for m, a, s, _ in DWY_MIX if s == 'London'] + [(m, a, s, (2, 3, 4) if s == 'London' else (1, 2, 3, 4)) for m, a, s, _ in DWY_MAX2]
def posted_only(w):
    """the replay finds every setup. Only the ones that really went out (the room's own list) may be in the recap"""
    if not any(x.get('kind') and dt.date.fromisoformat(x['date']) >= CAP0 for x in w): return w
    import importlib
    D = importlib.import_module('d_nas_run'); L = None
    for a in range(6):
        try: L = D._read()[1]; break
        except Exception:
            if a == 5: raise
            time.sleep(10)
    def went(x):
        d = dt.date.fromisoformat(x['date'])
        return d < CAP0 or (d == CAP0 and x['session'] != 'New York') or any(q[0] == x['asset'] and q[1] == x['side'] and abs(q[2] - float(x['entry'])) <= abs(q[2] - q[3]) * 0.1
                               and abs((dt.datetime.fromtimestamp(q[4], UK).date() - d).days) <= 1 for q in L)
    out = [x for x in w if not x.get('kind') or went(x)]
    print('setups found', len([x for x in w if x.get('kind')]), '· really posted', len([x for x in out if x.get('kind')])); return out
FS_ENGINES = [('e6_nas_run', 'NAS100', 'New York', (0, 1, 2, 3, 4)), ('e6_gold_run', 'GOLD', 'New York', (0, 1, 2, 3, 4)),
              ('e6_gj_run', 'GBPJPY', 'London', (0, 1, 2, 3, 4))]
FS_MIX = [('f_lon_run', 'NAS100', 'London', _D), ('f_nas_run', 'NAS100', 'New York', _D)]   # London (one target, 1R) on top since 29 Dec 2026
FS_ON = False   # no weekly recap in Free Signals right now (Ako 30 Dec 2026 16:30)
def fs_engines(mon):
    """same switch day for Free Signals, NAS100 only (Ako 28 Dec 20:18)"""
    if mon < dt.date(2026, 12, 28): return FS_ENGINES
    if mon > dt.date(2026, 12, 28): return [('gu_run', 'GBPUSD', 'London', _D), ('eu_run', 'EURUSD', 'New York', _D)]   # Ako 30 Dec 2026: EURUSD + GBPUSD + GBPJPY only (GBPJPY comes from the feed, so it can't be replayed)
    return [(m, a, s, (0,)) for m, a, s, _ in FS_ENGINES] + [(m, a, s, (1, 2, 3, 4)) for m, a, s, _ in FS_MIX]
def names(win):
    """the markets that hit a take profit this week: 'NAS100, Gold and USDJPY'"""
    n = list(dict.fromkeys('Gold' if x['asset'] in ('GOLD', 'XAUUSD') else x['asset'] for x in win))
    return n[0] if len(n) == 1 else ', '.join(n[:-1]) + ' and ' + n[-1]
ROOMS = {
    'dwy': dict(name='DWY MANAGEMENT', chat=None, at=(10, 30),
                recap="Weekly recap 📊\n\n{tps} take profit{s} hit this week across our signals.\n\nNew week, same plan. Let's get it 🔥",
                totw=["Trade of the week 🏆\n\n{day}'s {asset} {side} ran to TP{tp}. On a 400K account at 1% risk, that's +${money:,}.\n\nThis is why we stick to the plan every single day.",
                      "Trade of the week 🏆\n\n{asset} {side} on {day}, TP{tp} hit. +${money:,} on a 400K at 1% risk.\n\nPatience, then let it run 🔥",
                      "Our trade of the week 🏆\n\n{day}'s {asset} {side} went all the way to TP{tp}. That's +${money:,} on a 400K account at 1% risk.\n\nWho caught this one? 👀"]),
    'fs': dict(name='JACOBSMC FREE SIGNALS', chat=FS_CHAT, at=(10, 45),
               recap="Weekly recap 📊\n\n{tps} take profit{s} hit this week on {assets}, all completely free.\n\nSame plan next week. See you Monday 🔥",
               totw=["Trade of the week 🏆\n\n{day}'s {asset} {side} from the {session} session {ran} TP{tp}. On a 400K account at 1% risk, that's +${money:,}.\n\nCalled live in here, completely free 🔥"]),
}
DP = {'NAS100': 1, 'GER40': 1, 'JPN225': 0, 'XAUUSD': 2, 'GOLD': 2, 'GBPJPY': 3, 'GBPUSD': 5, 'EURUSD': 5, 'USDJPY': 3, 'NZDJPY': 3, 'SPX500': 1}
def monday_of(d): return d - dt.timedelta(days=d.weekday())
def rng(mon):
    f = mon + dt.timedelta(days=4)
    return f"{mon.day} – {f.day} {f.strftime('%b')}" if mon.month == f.month else f"{mon.day} {mon.strftime('%b')} – {f.day} {f.strftime('%b')}"
def wait_until(hm):
    now = dt.datetime.now(UK); t = now.replace(hour=hm[0], minute=hm[1], second=0, microsecond=0)
    if t > now: time.sleep((t - now).total_seconds())
def room(key, w, mon, mode, report):
    R = ROOMS[key]; chat = (R['chat'] or tg.CHAT) if mode == 'live' else tg.AKO
    for x in w:
        if key == 'fs' and x['session'] == 'London' and x['asset'] == 'NAS100' and x.get('tps'): x['R'] = 1.0; x['tps'] = newcards.FullTP(1)   # one target
    tr = [x for x in w if x.get('kind')]
    errs = [x for x in w if x.get('error')]
    report += ['', f"— {R['name']} —"]
    if errs: report.append('⚠️ Replay errors: ' + '; '.join(f"{x['asset']} {x['date']}: {x['error']}" for x in errs))
    win = [x for x in tr if (x.get('tps') or 0) > 0]
    n = len(tr); tps = sum(x['tps'] for x in win)
    if not win:
        report.append(f"Signals {n}, none hit a take profit → nothing posted."); return
    rows = [(dt.date.fromisoformat(x['date']).strftime('%a'), x['asset'], f"{x['session']} · {str(x['side']).capitalize()}", x['tps']) for x in win]
    if mode == 'live': wait_until(R['at'])
    if mode == 'test': tg.text(f"TEST · {R['name']} weekly posts below (live would go to the room at {R['at'][0]}:{R['at'][1]:02d})", chat)
    newcards.recap(R['name'], rng(mon), n, rows, f'/tmp/recap_{key}.jpg')
    tg.photo(f'/tmp/recap_{key}.jpg', R['recap'].format(tps=tps, s='' if tps == 1 else 's', assets=names(win)), chat)
    best = max(win, key=lambda x: (x['tps'], x.get('R') or 0))
    if best['tps'] >= 2 and best.get('img'):
        d = dt.date.fromisoformat(best['date']); dp = DP.get(best['asset'], 2)
        try: entry = f"{float(best['entry']):,.{dp}f}"
        except Exception: entry = str(best['entry'])
        newcards.totw(R['name'], best['asset'], str(best['side']).capitalize(), d.strftime('%a %-d %b'), best['session'], entry, best['tps'], best['img'], f'/tmp/totw_{key}.jpg')
        tg.photo(f'/tmp/totw_{key}.jpg', random.choice(R['totw']).format(day=d.strftime('%A'), asset=best['asset'], side=str(best['side']).lower(), ran='ran all the way to' if best['tps'] >= 5 else 'ran to', session=best['session'],
                                                                         tp=best['tps'], money=int(4000 * best['tps'])), chat)
        report.append(f"Posted: recap + trade of the week ({best['asset']} {best['date']} TP{best['tps']})")
    else:
        report.append('Posted: recap (no trade reached TP2, so no trade of the week)')
    be = sum(1 for x in tr if x['kind'] == 'be'); loss = sum(1 for x in tr if x['kind'] == 'loss')
    Rsum = sum(x.get('R') or 0 for x in tr)
    report.append(f"Signals {n} · TP hit {len(win)} · BE {be} · stop-outs {loss} · TPs hit {tps} · net {Rsum:+.1f}R (private, not posted)")
    report += [f"{x['date'][5:]} {x['asset']:<6} {x['session']:<8} {x['result']}  {(x.get('R') or 0):+.1f}R" for x in tr]
def run(mode, mon):
    report = [f"WEEKLY POSTS REPORT ({mon.day} {mon.strftime('%b')}) · mode {mode}"]
    try:
        weekstats.ENGINES = dwy_engines(mon)
        room('dwy', posted_only(weekstats.week(mon)), mon, mode, report)
    except Exception as ex: report.append(f'⚠️ DWY weekly failed: {str(ex)[:200]}')
    try:
        if not FS_ON: report += ['', '— JACOBSMC FREE SIGNALS —', 'Weekly recap is off.']
        else:
            weekstats.ENGINES = fs_engines(mon)
            room('fs', weekstats.week(mon), mon, mode, report)
    except Exception as ex: report.append(f'⚠️ Free Signals weekly failed: {str(ex)[:200]}')
    try:
        import weekly; f = weekly.gh_failures()
        if f: report += ['', f"GitHub runs this week: {f[0]}, problems: {len(f[1])}"] + f[1][:10]
    except Exception: pass
    tg.text('\n'.join(report)[:4000], tg.AKO); print('\n'.join(report))
if __name__ == '__main__':
    mode = sys.argv[1]
    mon = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else monday_of(dt.datetime.now(UK).date())
    run(mode, mon)
