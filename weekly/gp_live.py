"""DWY MANAGEMENT daily game plan, new brand (Ako OK 26 Dec 2026): image card + a caption with real reasoning that changes daily.
Mon-Fri ~00:30 UK, silent, Asia first (Ako 27 Dec). News = ForexFactory high-impact USD/EUR/GBP/JPY (via content/gameplan.py's news()).
Usage: gp_live.py live|test [YYYY-MM-DD]"""
import sys, os, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/claude/smc/content'); sys.path.insert(0, HERE)
from zoneinfo import ZoneInfo
from newcards import *
import tg, gp_caption
from gameplan import news as ff_news
UK = ZoneInfo('Europe/London')

def sess(y,flag,name,time,assets,seed):
    chips=''.join(f'<span style="display:inline-block;padding:9px 20px;margin-left:12px;border-radius:999px;background:rgba(46,230,184,.12);box-shadow:inset 0 0 0 2px rgba(46,230,184,.55);font:900 24px Montserrat;color:#eafff8">{a}</span>' for a in assets)
    return (f'<div class="card" style="left:70px;top:{y}px;width:940px;height:112px;padding:0 30px;display:flex;align-items:center;z-index:4">'
            f'<span style="font-size:44px;width:70px">{flag}</span><div style="flex:1"><div style="font:900 30px Montserrat;letter-spacing:-.01em">{name}</div>'
            f'<div style="font:600 21px Montserrat;color:#9dbdb3;margin-top:4px">{time}</div></div>{chips}</div>'+el(70,y,940,112,24,seed))
def gameplan_html(room,day_txt,sessions,news):
    y=330; body=BG+TOP+K(f'{room} · GAME PLAN')+H(f'{day_txt}.<br><span class="gl">Here\'s the plan.</span>',80,120)
    for i,s in enumerate(sessions): body+=sess(y+i*134,*s,seed=20+i)
    ny=y+len(sessions)*134+14
    if not news:
        nb=f'<div class="card" style="left:70px;top:{ny}px;width:940px;height:96px;padding:0 30px;display:flex;align-items:center;gap:18px;z-index:4"><span style="font-size:38px">✅</span><div style="font:800 26px Montserrat">No high-impact news today<div style="font:600 20px Montserrat;color:#9dbdb3;margin-top:4px">USD · EUR · GBP · JPY all clear</div></div></div>'+el(70,ny,940,96,24,31)
    else:
        rows=''.join(f'<div style="display:flex;gap:22px;font:800 24px Montserrat;margin-top:8px"><span style="color:#ffcf5a;width:80px">{t}</span><span style="color:#9dbdb3;width:62px">{c}</span><span>{n}</span></div>' for t,c,n in news[:3])
        h=70+38*len(news[:3])
        nb=f'<div class="card" style="left:70px;top:{ny}px;width:940px;height:{h}px;padding:18px 30px;z-index:4"><div style="font:900 20px Montserrat;letter-spacing:.16em;color:#ffcf5a">⚠️ HIGH-IMPACT NEWS (UK TIME)</div>{rows}</div>'+el(70,ny,940,h,24,31,'#ffcf5a')
    body+=nb+RP+fn("UK times. Check your own firm's news rules.",'right:66px;bottom:58px')
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'

def sessions(day):
    uk = lambda h, m, z: dt.datetime.combine(day, dt.time(h, m), ZoneInfo(z)).astimezone(UK).strftime('%H:%M')
    return [('🌏', 'ASIA', f"Tokyo open {uk(9, 0, 'Asia/Tokyo')} UK", ['JPN225']), ('🇬🇧', 'LONDON', 'GER40 07:00 · GBPUSD 08:00 UK', ['GER40', 'GBPUSD']),
            ('🇺🇸', 'NEW YORK', f"Opens {uk(9, 30, 'America/New_York')} UK", ['NAS100', 'GOLD'])]
def all_closed(d):   # every session is off on these days, so no game plan
    y = d.year; a = y % 19; b, c = divmod(y, 100); e, f = divmod(b, 4); g = (b - (b + 8)//25 + 1)//3; h = (19*a + b - e - g + 15) % 30
    i, k = divmod(c, 4); l = (32 + 2*f + 2*i - h - k) % 7; m = (a + 11*h + 22*l)//451; mo, dd = divmod(h + l - 7*m + 114, 31)
    good_friday = dt.date(y, mo, dd + 1) - dt.timedelta(days=2)
    return d == good_friday or (d.month, d.day) in {(1, 1), (12, 24), (12, 25), (12, 26), (12, 31)}
if __name__ == '__main__':
    mode = sys.argv[1]
    day = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else dt.datetime.now(UK).date()
    if mode == 'test' and day.weekday() >= 5: day = day + dt.timedelta(days=7 - day.weekday())   # weekend test shows next Monday
    if mode == 'live' and all_closed(day): print('markets closed today, no game plan'); raise SystemExit
    n = ff_news(day)
    nn = None if n is None else [(t.strftime('%H:%M'), c, title) for t, c, title in n]
    shoot(gameplan_html('DWY MANAGEMENT', day.strftime('%A %-d %b'), sessions(day), nn if nn is not None else [('--:--', '', "Calendar didn't load, check ForexFactory")]), '/tmp/gameplan.jpg')
    cap = gp_caption.caption(day, nn)
    if len(cap) > 1020: cap = cap[:cap.rfind('\n\n', 0, 1020)]
    print(cap)
    tg.call('sendPhoto', {'chat_id': str(tg.CHAT if mode == 'live' else tg.AKO), 'caption': cap, 'disable_notification': 'true'}, {'photo': '/tmp/gameplan.jpg'})
