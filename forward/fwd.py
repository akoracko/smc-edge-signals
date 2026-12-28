"""Sends every TAKE PROFIT from the Free Signals room on to other channels, with a Fast Pass CTA under it (Ako 24 + 25 Dec 2026).
Set by env: FORWARD_TPS_TO = channel id(s), comma separated. Empty = off. A forwarding problem can never stop or delay a signal.
Each TP is FORWARDED (keeps "Forwarded from" = proof it was a real signal), then a reply goes straight under it: FUNDED RAPID PASS! gets the Fast Pass CTA, the free community gets a plain line (no Fast Pass, no CTA)."""
import os, re, functools, threading
FROM = '-1005667126911'   # JacobSMC Free Signals (the ONLY room this forwards from)
SEEN = set()
FPDM = 'https://t.me/m/EtgxRSD2ODk0'   # Fast Pass DM link
FC = '-1004381561004'   # JacobSMC Trading Community: no Fast Pass, no CTA there (Ako 25 Dec)
FC_LINE = 'My signals have been cooking lately 🔥 Another one in the bag.'
CTA = ('Our free signals are cooking as always. By the way, this is included for <b>FREE</b> when you use our <b>FAST PASS</b> service.'
         f'\n\n<b>FOR CHALLENGE PASSING:</b>\n<a href="{FPDM}"><b>👉🏻 MESSAGE US NOW TO GET YOUR ACCOUNT PASSED IN 24H</b></a>')


def targets():
    return [x.strip() for x in os.environ.get('FORWARD_TPS_TO', '').split(',') if re.fullmatch(r'-100\d+', x.strip())]


def wrap(tg):
    @functools.wraps(tg)
    def call(method, data=None, files=None, *a, **k):
        r = tg(method, data, files, *a, **k) if files is not None or a or k else tg(method, data)
        try:
            d = data or {}
            txt = re.sub(r'<[^>]+>', '', str(d.get('caption') or d.get('text') or ''))
            if method in ('sendPhoto', 'sendMessage') and str(d.get('chat_id')) == FROM and re.match(r'\s*(?:TAKE PROFIT [1-5]|FULL TP HIT)\b', txt) and r.get('ok'):
                mid = r['result']['message_id']
                if mid not in SEEN:
                    SEEN.add(mid)
                    def go():
                        for to in targets():
                            try:
                                f = tg('forwardMessage', {'chat_id': to, 'from_chat_id': FROM, 'message_id': mid})
                                ok = bool(f.get('ok'))
                                if ok:   # forwarded messages can't carry a new caption, so the CTA goes straight under it as a reply
                                    tg('sendMessage', {'chat_id': to, 'text': FC_LINE if to == FC else CTA, 'parse_mode': 'HTML',
                                                       'reply_to_message_id': f['result']['message_id']})
                                print('forwarded TP', mid, 'to', to, ok, flush=True)
                            except Exception as ex: print('forward failed', mid, to, type(ex).__name__, flush=True)   # never print the request: it holds the bot token
                    threading.Thread(target=go).start()
        except Exception as ex: print('forward skipped', type(ex).__name__, flush=True)
        return r
    return call
