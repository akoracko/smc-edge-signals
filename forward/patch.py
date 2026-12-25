"""Installs fwd.py into the engine after it is downloaded: every tg() sender gets wrapped. If anything looks different, the engine is left as it was."""
import pathlib, re, shutil, sys, ast
S = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/smc')
try:
    shutil.copy(pathlib.Path(__file__).with_name('fwd.py'), S / 'fwd.py'); done = []
    for p in sorted(S.glob('*.py')):
        if p.name == 'fwd.py': continue
        s = p.read_text()
        if "__import__('fwd')" in s: done.append(p.name); continue
        t, n = re.subn(r"(?m)^def tg\(method, data=None, files=None\):", "@__import__('fwd').wrap\ndef tg(method, data=None, files=None):", s)
        if n == 1:
            ast.parse(t); p.write_text(t); done.append(p.name)
    g = S / 'mgr.py'
    if g.exists():
        c = g.read_text(); print('trade watcher sends through the wrapped sender:', len(re.findall(r"\btg\(\s*['\"]send(?:Photo|Message)", c)), 'place(s); its own direct sends:', len(re.findall(r'api\.telegram\.org|curl', c)))
    print('TP forwarding installed in:', ', '.join(done) or 'NOTHING (sender not found)')
except Exception as ex: print('TP forwarding skipped,', type(ex).__name__, ex)
