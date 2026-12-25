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
if done == 0: print('WARNING: risk-free wording not found, caption left as it was')
