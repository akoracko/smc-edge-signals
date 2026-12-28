"""Signal caption fixes (Ako 25 Dec 2026), run at install time in BOTH rooms (signals.yml = DWY, free_signals.yml = Free Signals).
Risk-free call gets a second line: "If you want, you can move your stop loss to break even here." Strategy logic is NOT touched.
Prints counts only (repo is public: never print engine code)."""
import pathlib, re, sys
S = pathlib.Path('/home/claude/smc')
ADD = 'If you want, you can move your stop loss to break even here.'
done = 0
for p in S.glob('*.py'):
    s = p.read_text()
    if 'YOU CAN NOW GO RISK FREE' not in s or ADD in s: continue
    s2 = re.sub(r'(YOU CAN NOW GO RISK FREE ✅)(?=[\'"])', lambda m: m.group(1) + '\\n\\n' + ADD, s)
    if s2 != s: p.write_text(s2); done += s2.count(ADD) - s.count(ADD)
print('risk-free line added:', done)

# 6-hour fix (Ako 25 Dec): mgr.py measured its 5h10 hand-over from when it was first IMPORTED (often only when a trade opened),
# so a trade opened late in a session was cut off by GitHub's 6-hour job limit before it handed over and no TPs were called.
# Now the clock starts at the job: SMC_JOB_T0 (set below for the later steps, 5 min early to be safe).
import os, time
m = S / 'mgr.py'
if m.exists():
    s = m.read_text(); a = 'T0 = time.time()'
    if s.count(a) == 1:
        m.write_text(s.replace(a, "T0 = float(os.environ.get('SMC_JOB_T0') or time.time())")); print('hand-over clock = job start: on')
    else: print('WARNING: hand-over clock anchor not found (count %d)' % s.count(a))
ge = os.environ.get('GITHUB_ENV')
if ge and not os.environ.get('SMC_JOB_T0'):
    open(ge, 'a').write(f'SMC_JOB_T0={time.time() - 300:.0f}\n')
if done == 0: print('WARNING: risk-free wording not found, caption left as it was')

# TPs not being called (Ako 28 Dec). 16 TPs were missed 14 to 28 Dec: 15 from the 6-hour cut-off (fixed 25 Dec, above),
# 1 because the price feed dropped for 40 seconds and the trade watcher crashed. From now on a dropped connection, a failed chart
# or a failed hand-over never stops the watcher: it keeps trying and catches up from where it was. Rules, entries, stops and TPs not touched.
def swap(f, pairs):
    p = S / f; n = 0
    if not p.exists(): return 0
    s = p.read_text()
    for a, b in pairs:
        if s.count(a) == 1: s = s.replace(a, b); n += 1
        else: print('WARNING: watcher fix, anchor', pairs.index((a, b)) + 1, 'not found in', f, '(count %d)' % s.count(a))
    compile(s, f, 'exec'); p.write_text(s); return n
try:
    k = swap('edge_core.py', [
        ('    for a in range(8):\n', '    for a in range(80):\n'),
        ('            if a == 7: raise\n            time.sleep(5)\n', '            if a == 79: raise\n            time.sleep(5 if a < 8 else 20)\n'),
        ('    for a in range(6):\n', '    for a in range(30):\n'),
        ('a < 5:\n', 'a < 29:\n')])
    j = swap('mgr.py', [
        ('MAX_HOPS = 40\n', 'MAX_HOPS = 200\n'),   # Ako 28 Dec: some trades run for weeks, 40 hand-overs was only about 9 days
        ("        B = fetch(m, script, st['t']); closed = ",
         "        try: B = fetch(m, script, st['t'])\n"
         "        except Exception as ex:\n"
         "            if not live: raise\n"
         "            print('no prices, trying again:', type(ex).__name__); B = []\n"
         "        closed = "),
        ("            time.sleep(30); continue\n",
         "            if time.time() - T0 > HANDOVER_S and handover(st): res['result'] = f\"handed over (TP{tr['tps_hit']})\"; res['tps_hit'] = tr['tps_hit']; return res\n"
         "            time.sleep(30); continue\n"),
        ('img = m.render(', 'img = draw(m, '),
        ("    r = m.tg('sendPhoto', data, {'photo': img})\n",
         "    r = m.tg('sendPhoto', data, {'photo': img}) if img else m.tg('sendMessage', {'chat_id': data['chat_id'], 'text': cap, **({'reply_parameters': json.loads(data['reply_parameters'])} if reply_to else {})})\n"),
        ('    for a in range(5):\n', '    for a in range(40):\n'),
        ('def new_state(', "def draw(m, *a):   # a chart that won't draw never stops a TP call: 4 tries, then it goes out as text\n"
         "    for i in range(4):\n"
         "        try: return m.render(*a)\n"
         "        except Exception as ex: print('chart failed', type(ex).__name__); time.sleep(10)\n"
         "    return None\n\n\n"
         "def new_state(")])
    print('watcher keeps going after a drop: on (%d of 11 parts)' % (k + j))
except Exception as ex: print('WARNING: watcher fix skipped,', type(ex).__name__, ex)

# One-target trades (NAS100 London in Free Signals): the entry says "TP" and the call says "FULL TP HIT", not TP1 (Ako 28 Dec 22:19).
# Only in the room that has them; trades with TP1 to TP5 keep their wording.
if (S / 'f_lon_run.py').exists():
    try:
        q = swap('mgr.py', [('    cap = f"TAKE PROFIT {n} ✅🔥🔥\\n\\n" + ',
                             '    cap = ("FULL TP HIT" if getattr(m, "CFG", {}).get("tps", 5) == 1 else f"TAKE PROFIT {n}") + " ✅🔥🔥\\n\\n" + ')]) \
          + swap('edge_core.py', [('f"TP{n+1}: {v:.{DEC}f}"', """f"TP{n+1 if len(tps) > 1 else ''}: {v:.{DEC}f}\"""")])
        print('full TP wording: on' if q == 2 else 'WARNING: full TP wording %d of 2' % q)
    except Exception as ex: print('WARNING: full TP wording skipped,', type(ex).__name__, ex)
