"""Sends the best TAKE PROFITS from the Free Signals room on to other channels (Ako 24 + 25 Dec 2026, calmer version 29 Dec 11:05).
Set by env: FORWARD_TPS_TO = channel id(s), comma separated. Empty = off. A forwarding problem can never stop or delay a signal.
Each TP is FORWARDED (keeps "Forwarded from" = proof it was a real signal), then a short reply goes under it.
Ako 29 Dec: not every TP, captions never the same back to back, only half of the Fast Pass ones carry a CTA, the two channels don't mirror each other.
- FUNDED RAPID PASS!: TP3, TP5, FULL TP HIT.   - Free community: TP2, TP5, FULL TP HIT (now and again a line that they come free with Fast Pass, no link).
- Max one a day per channel. What was last used is kept in tp_forwards.json on the "state" branch."""
import os, re, functools, threading, json, base64, urllib.request, urllib.error, datetime as dt
from zoneinfo import ZoneInfo
FROM = '-1005667126911'   # JacobSMC Free Signals (the ONLY room this forwards from)
SEEN = set()
FPDM = 'https://t.me/m/EtgxRSD2ODk0'   # Fast Pass DM link
FC = '-1004381561004'   # JacobSMC Trading Community: no link there
FP_TPS, FC_TPS = {'3', '5', 'FULL'}, {'1', '2', '3', '4', '5', 'FULL'}   # Ako 29 Dec 13:01: free community gets EVERY TP, no daily limit
def _cta(lead, line): return f'\n\n<b>{lead}</b>\n<a href="{FPDM}"><b>👉🏻 {line}</b></a>'
C1 = _cta('FOR CHALLENGE PASSING:', 'MESSAGE US NOW TO GET YOUR ACCOUNT PASSED IN 24H')
C2 = _cta('WANT YOUR CHALLENGE PASSED?', 'MESSAGE US HERE TO GET STARTED')
C3 = _cta('GOT A CHALLENGE TO PASS?', 'TAP HERE AND WE PASS IT FOR YOU')
# {hit} = "TP3 hit" / "All 5 TPs hit" / "Full TP hit"
FP_CTA = [
    'Our free signals are cooking as always. By the way, this is included for <b>FREE</b> when you use our <b>FAST PASS</b> service.' + C1,
    '{hit}. Our signals are on fire right now, and every Fast Pass client gets them at <b>NO EXTRA COST</b>.' + C2,
    'Another winner from our signals room. We pass your challenge, then you get these for <b>FREE</b>.' + C3,
    'Other people charge monthly for signals like these. Ours come <b>FREE</b> with every <b>FAST PASS</b>.' + C1,
    '{hit}. Imagine catching this one on a funded account. We get you funded <b>AND</b> give you the signals.' + C2,
    'Our signals just keep delivering 🔥 Want in? They\'re a <b>FREE BONUS</b> with our Fast Pass service.' + C3,
    'Look at that move. Our Fast Pass clients had the entry, stop loss and targets sent straight to them, for <b>FREE</b>.' + C1,
    '{hit}, and all our clients had to do was copy it. Access is included when you use <b>FAST PASS</b>.' + C2,
    'Signals this good and they\'re completely <b>FREE</b> for our Fast Pass clients. Get your account passed and you\'re in.' + C3,
    'The signals room is eating again. Every Fast Pass client gets added for <b>FREE</b>.' + C1,
]
FP_PLAIN = [
    'Our signals are on fire right now 🔥 {hit}.',
    'Another one for our signals room. Too good.',
    '{hit}. Our signals just keep delivering.',
    'Called it, sent it, hit it. Our signals room is different.',
    'Look at that move. Our clients had this one from the entry.',
    'Our signals are cooking again. {hit} 🔥',
    'Huge one for everyone in our signals room. {hit}.',
    'This is what our signals do. Straight to target.',
    '{hit}. Big congrats to everyone who took this one with us.',
    'And another one. Our signals room is eating 🔥',
]
FC_LINES = [   # Ako 29 Dec 13:01: the Fast Pass line is rare (1 of 15 captions, and only about half the forwards get a caption)
    'My signals have been cooking lately 🔥 Another one in the bag.',
    '{hit}. Called it, sent it, hit it.',
    'Look at that move. My signals are on FIRE right now.',
    '{hit} 🔥 If you were in this one, well done.',
    'My signals are doing BITS right now 🔥',
    'And another one. My signals room is eating.',
    '{hit}. This one was too clean.',
    'Straight to target. My signals just keep delivering 🔥',
    'Who caught this one with me? {hit}.',
    '{hit}. If you\'re wondering how to get these signals, they come free with our Fast Pass service.',
    'My signals are cooking AGAIN. {hit}.',
    'That one was beautiful. Big congrats to everyone who took it.',
    '{hit}. The signals room is on a different level right now.',
    'Sent the entry, sent the targets, price did the rest 🔥',
    'Another winner for the signals room.',
]
STATE_URL = 'https://api.github.com/repos/{}/contents/tp_forwards.json'


def targets():
    return [x.strip() for x in os.environ.get('FORWARD_TPS_TO', '').split(',') if re.fullmatch(r'-100\d+', x.strip())]


def which(txt):
    m = re.match(r'\s*(?:TAKE PROFIT ([1-5])|(FULL) TP HIT)\b', txt)
    return (m.group(1) or m.group(2)) if m else None


def _api(method, url, body=None):
    q = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                               headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Accept': 'application/vnd.github+json'})
    return json.loads(urllib.request.urlopen(q, timeout=20).read())


def claim(ch, today, daily=True):
    """Next caption number for this channel, or None if it already had its forward today. Two runs at once can't both win: GitHub refuses the second write."""
    try:
        url = STATE_URL.format(os.environ['GITHUB_REPOSITORY'])
        for _ in range(4):
            f = _api('GET', url + '?ref=state'); st = json.loads(base64.b64decode(f['content'])); c = st.get(ch, {'n': -1, 'day': ''})
            if daily and c['day'] == today: return None
            st[ch] = {'n': c['n'] + 1, 'day': today}
            try:
                _api('PUT', url, {'message': 'TP forward counter', 'branch': 'state', 'sha': f['sha'], 'content': base64.b64encode(json.dumps(st).encode()).decode()})
                return c['n'] + 1
            except urllib.error.HTTPError as ex:
                if ex.code not in (409, 422): raise
        return None
    except Exception as ex:   # counter not reachable: go by the date, so it still changes every day
        print('forward counter not reachable, using the date', type(ex).__name__, flush=True)
        return dt.date.fromisoformat(today).toordinal()


def caption(ch, n, tp):
    hit = {'5': 'All 5 TPs hit', 'FULL': 'Full TP hit'}.get(tp, f'TP{tp} hit')
    if ch == 'fc': t = FC_LINES[n % len(FC_LINES)]
    else: t = (FP_PLAIN, FP_CTA)[n % 2][n // 2 % 10]   # one without a CTA, one with, and so on = exactly half
    return t.replace('{hit}', hit)


def wrap(tg):
    @functools.wraps(tg)
    def call(method, data=None, files=None, *a, **k):
        r = tg(method, data, files, *a, **k) if files is not None or a or k else tg(method, data)
        try:
            d = data or {}
            txt = re.sub(r'<[^>]+>', '', str(d.get('caption') or d.get('text') or ''))
            tp = which(txt)
            if method in ('sendPhoto', 'sendMessage') and str(d.get('chat_id')) == FROM and tp and r.get('ok'):
                mid = r['result']['message_id']
                if mid not in SEEN:
                    SEEN.add(mid)
                    def go():
                        today = str(dt.datetime.now(ZoneInfo('Europe/London')).date())
                        for to in targets():
                            try:
                                ch = 'fc' if to == FC else 'fp'
                                if tp not in (FC_TPS if to == FC else FP_TPS): continue
                                n = claim(ch, today, daily=(ch != 'fc'))
                                if n is None: print('TP', tp, 'not forwarded to', ch, '(already one today)', flush=True); continue
                                f = tg('forwardMessage', {'chat_id': to, 'from_chat_id': FROM, 'message_id': mid})
                                ok = bool(f.get('ok'))
                                if ok and (ch != 'fc' or n % 2 == 0):   # free community: a caption only on about half (Ako 29 Dec 13:01). Forwards can't carry a caption, so it goes under as a reply
                                    tg('sendMessage', {'chat_id': to, 'text': caption(ch, n, tp), 'parse_mode': 'HTML',
                                                       'reply_to_message_id': f['result']['message_id']})
                                print('forwarded TP', tp, mid, 'to', to, ok, flush=True)
                            except Exception as ex: print('forward failed', mid, to, type(ex).__name__, flush=True)   # never print the request: it holds the bot token
                    threading.Thread(target=go).start()
        except Exception as ex: print('forward skipped', type(ex).__name__, flush=True)
        return r
    return call
