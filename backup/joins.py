"""Join alerts (Ako 28 Dec 2026): the signals bot messages Ako when somebody joins one of the channels, plus a weekly count on Sundays.
Called from backup.py, because Telegram hands each update to the bot only once, so one job has to read them all.
This repo is public: never print names, usernames or ids of members. The saved file only holds numbers."""
import os, json, html, datetime as dt
from zoneinfo import ZoneInfo
UK = ZoneInfo('Europe/London')
CHANNELS = {'-1003865593821': 'FUNDED RAPID PASS!', '-1004381561004': 'JacobSMC Trading Community', '-1003771729652': 'PROP LIGHTSPEED'}   # Lightspeed + the capitals format: Ako 2 Jan
JACOB = '7798538959'   # the Jacob RP account, used if the bot can't message Ako's own account
FILE = os.path.expanduser('~/.smc/joins.json')
IN = ('member', 'administrator', 'creator')


def load():
    try: return json.load(open(FILE))
    except Exception: return {}


def save(s):
    os.makedirs(os.path.dirname(FILE), exist_ok=True); json.dump(s, open(FILE, 'w'))
    if os.environ.get('GITHUB_OUTPUT'): open(os.environ['GITHUB_OUTPUT'], 'a').write('joins=1\n')


def inside(m): return m.get('status') in IN or (m.get('status') == 'restricted' and m.get('is_member'))


def send(api, text):
    r = api('getChatAdministrators', chat_id=list(CHANNELS)[1])   # Ako's own account = the other human admin of the community
    own = [str(a['user']['id']) for a in (r.get('result') or []) if not a['user'].get('is_bot') and str(a['user']['id']) != JACOB]
    for i, chat in enumerate(own[:1] + [JACOB]):
        r = api('sendMessage', chat_id=chat, text=text, parse_mode='HTML', link_preview_options={'is_disabled': True})
        if r.get('ok'): return 'jacob' if chat == JACOB else 'own'
    print('join alert not delivered:', r.get('description')); return 0


def count(s, ch, first, days=7, k=0): return sum(s.get('d', {}).get((first + dt.timedelta(i)).isoformat(), {}).get(ch, [0, 0])[k] for i in range(days))


def members(api, ch):
    r = api('getChatMemberCount', chat_id=ch); return r.get('result') if r.get('ok') else None


def who(u, link):
    name = html.escape((' '.join(x for x in (u.get('first_name'), u.get('last_name')) if x) or 'Someone').upper())
    t = f'<a href="tg://user?id={u["id"]}">{name}</a>' + (f' (@{u["username"]})' if u.get('username') else '')
    return t, (f' (LINK: {html.escape(link["name"].upper())})' if link and link.get('name') else '')


def handle(api, updates, now=None):
    now = now or dt.datetime.now(UK); s = load(); new = {}; changed = False
    for u in updates:
        m = u.get('chat_member')
        if not m or str(m['chat']['id']) not in CHANNELS or m['new_chat_member']['user'].get('is_bot'): continue
        ch = str(m['chat']['id']); a, b = inside(m['old_chat_member']), inside(m['new_chat_member'])
        if a == b: continue
        day = dt.datetime.fromtimestamp(m['date'], UK).date().isoformat()
        c = s.setdefault('d', {}).setdefault(day, {}).setdefault(ch, [0, 0]); c[0 if b else 1] += 1; changed = True
        if b: new.setdefault(ch, []).append(who(m['new_chat_member']['user'], m.get('invite_link')))
    mon = now.date() - dt.timedelta(now.weekday())
    if not s.get('on3'):   # sent once, to confirm all three channels (Ako 2 Jan)
        t = '✅ <b>JOIN ALERTS ARE ON FOR ALL 3 CHANNELS</b>\n\n' + '\n'.join(f'• {html.escape(n.upper())}: {members(api, c) or "?"} MEMBERS' for c, n in CHANNELS.items()) + '\n\nWHEN SOMEBODY JOINS, YOU\'LL SEE: ✅ NEW LEAD JOINED THE CHANNEL'
        k = send(api, t)
        if k: s['on3'] = now.date().isoformat(); s.setdefault('on', s['on3']); changed = True; print('three channels on, account', k)
    for ch, L in new.items():
        n = members(api, ch); wk = count(s, ch, mon); tail = f'\n\nJOINED THIS WEEK: {wk}' + (f'\nMEMBERS NOW: {n}' if n else '')
        nm = f'<b>{html.escape(CHANNELS[ch].upper())}</b>'
        head = f'✅ <b>NEW LEAD JOINED THE CHANNEL</b>\n\nCHANNEL: {nm}\nNAME: {L[0][0]}{L[0][1]}' if len(L) == 1 else f'✅ <b>{len(L)} NEW LEADS JOINED THE CHANNEL</b>\n\nCHANNEL: {nm}\n' + '\n'.join('• ' + x + y for x, y in L[:40]) + (f'\n• AND {len(L) - 40} MORE' if len(L) > 40 else '')
        print('joins:', len(L), 'told account', send(api, head + tail))
    if now.weekday() == 6 and now.hour >= 20 and s.get('week') != mon.isoformat():
        t = f'📊 <b>New members this week</b> ({mon.day} {mon:%b} to {now.day} {now:%b})'
        for ch, nm in CHANNELS.items():
            n = members(api, ch); prev = count(s, ch, mon - dt.timedelta(7)); full = s.get('on', '9') <= (mon - dt.timedelta(7)).isoformat()
            t += f'\n\n<b>{html.escape(nm)}</b>\nJoined: {count(s, ch, mon)}' + (f' (last week {prev})' if full else '') + f'\nLeft: {count(s, ch, mon, k=1)}' + (f'\nMembers now: {n}' if n else '')
        if send(api, t): s['week'] = mon.isoformat(); changed = True
    if changed:
        for q in [q for q in s.get('d', {}) if q < (now.date() - dt.timedelta(400)).isoformat()]: s['d'].pop(q)
        save(s)
