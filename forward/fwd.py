"""Forwards every TAKE PROFIT message from the Free Signals room to another channel (Ako 24 Dec 2026).
Set by env: FORWARD_TPS_TO = channel id(s), comma separated. Empty = off. A forwarding problem can never stop or delay a signal."""
import os, re, functools, threading
FROM = '-1005667126911'   # JacobSMC Free Signals (the ONLY room this forwards from)
SEEN = set()


def targets():
    return [x.strip() for x in os.environ.get('FORWARD_TPS_TO', '').split(',') if re.fullmatch(r'-100\d+', x.strip())]


def wrap(tg):
    @functools.wraps(tg)
    def call(method, data=None, files=None, *a, **k):
        r = tg(method, data, files, *a, **k) if files is not None or a or k else tg(method, data)
        try:
            d = data or {}
            txt = re.sub(r'<[^>]+>', '', str(d.get('caption') or d.get('text') or ''))
            if method in ('sendPhoto', 'sendMessage') and str(d.get('chat_id')) == FROM and re.match(r'\s*TAKE PROFIT [1-5]\b', txt) and r.get('ok'):
                mid = r['result']['message_id']
                if mid not in SEEN:
                    SEEN.add(mid)
                    def go():
                        for to in targets():
                            try: print('forwarded TP', mid, 'to', to, bool(tg('forwardMessage', {'chat_id': to, 'from_chat_id': FROM, 'message_id': mid}).get('ok')), flush=True)
                            except Exception as ex: print('forward failed', mid, to, type(ex).__name__, flush=True)   # never print the request: it holds the bot token
                    threading.Thread(target=go).start()
        except Exception as ex: print('forward skipped', type(ex).__name__, flush=True)
        return r
    return call
