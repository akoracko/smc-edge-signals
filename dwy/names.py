"""DWY room: every take profit says which trade it is and how far it has got, and the risk free / profits protected lines reply to their signal (Ako 29 Dec 12:38).
A trade that ends at its stop gets one reply: "THIS TRADE IS CLOSED", always exactly that, nothing else (Ako 29 Dec 13:11).
Runs after dwy/patch.py and caps/patch.py. If anything looks different, the engine is left as it was."""
import pathlib, sys
S = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/smc')
ADD = '''

def _steps(n, of=5):
    return ' '.join(f'TP{i} ✅' if i <= n else f'TP{i} ⏳' if i == n + 1 else f'TP{i}' for i in range(1, of + 1))


def _dwy_cap(m, n, side):
    end = '🏁 ALL 5 TARGETS HIT. Trade closed.' if n >= 5 else _steps(n)
    return f"{m.NAME} {side.upper()}: TP{n} HIT ✅🔥🔥\\n\\n" + __import__('hype').line(n) + '\\n\\n' + end


def _say(m, text, reply_to):
    """same bold first line as m.post, as a reply to the signal"""
    esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    a, _, b = text.partition('\\n'); d = {'chat_id': m.CHAT, 'text': '<b>' + esc(a) + '</b>' + ('\\n' + esc(b) if b else ''), 'parse_mode': 'HTML'}
    if reply_to: d['reply_parameters'] = {'message_id': int(reply_to), 'allow_sending_without_reply': True}
    r = m.tg('sendMessage', d)
    if not r.get('ok'): raise RuntimeError(r)
    return r['result']['message_id']


def _closed(m, tr, res):
    """the trade ended at its stop: say so once, under its signal. A failed message never stops the engine"""
    for i in range(4):
        try: res['posts'].append(_say(m, 'THIS TRADE IS CLOSED', tr['entry_msg_id'])); return
        except Exception as ex: print('closed message failed', type(ex).__name__); time.sleep(10 if i < 3 else 0)


'''
ED = [("def tp_photo(m, n, img, reply_to):\n", ADD.lstrip('\n') + "def tp_photo(m, n, img, reply_to, side='buy'):\n"),
      ("    data = {'chat_id': str(m.CHAT), 'caption': cap}\n", "    cap = _dwy_cap(m, n, side)\n    data = {'chat_id': str(m.CHAT), 'caption': cap}\n"),
      ("tp_photo(m, n, img, tr['entry_msg_id'])", "tp_photo(m, n, img, tr['entry_msg_id'], tr['side'])"),
      ("res['posts'].append(m.post(p['text']))", "res['posts'].append(_say(m, p['text'], tr['entry_msg_id']))"),
      ("        if os.environ.get('DWY') == '1' and tr['status'].startswith('stopped'):", "        if tr['status'].startswith('stopped'): _closed(m, tr, res)\n        if os.environ.get('DWY') == '1' and tr['status'].startswith('stopped'):"),
      ("    res = dict(date=st['day'], posts=[], resumed=True)\n", "    res = dict(date=st['day'], posts=[], resumed=True)\n    try: load('d_nas_run').register(st['tr'], st['t'])\n    except Exception as ex: print('open-trade list skipped,', type(ex).__name__)\n")]
try:
    p = S / 'mgr.py'; s = p.read_text(); bad = [i for i, (a, _) in enumerate(ED) if s.count(a) != 1]
    if bad: print('WARNING: trade names not added, parts', bad, 'look different')
    else:
        for a, b in ED: s = s.replace(a, b)
        compile(s, 'mgr', 'exec'); p.write_text(s); print('trade names on every take profit: on')
except Exception as ex: print('WARNING: trade names skipped,', type(ex).__name__, ex)
