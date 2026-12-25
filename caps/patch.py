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
