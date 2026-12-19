"""Hooks the DWY add-on (dwy.py) into the engine at install time. Run ONLY in signals.yml (DWY room).
Every hook is inert unless env DWY=1. Fails loudly if an anchor is missing, so an engine change can't silently drop a feature."""
import pathlib, shutil, sys
S = pathlib.Path('/home/claude/smc')
shutil.copy(pathlib.Path(__file__).with_name('dwy.py'), S / 'dwy.py')
ON = "os.environ.get('DWY') == '1'"
EDITS = {
    'edge_core.py': [
        ("            _, side, e, st, t_last, k, c = d\n",
         "            _, side, e, st, t_last, k, c = d\n"
         f"            if {ON} and __import__('dwy').blocked(str(day)): res['result'] = 'stop trading today'; return res\n"),
        ("            res['posts'].append(post(txt, img=img))\n",
         f"            if {ON}: txt = __import__('dwy').entry_text(CFG, side, e, st, tps, DEC)\n"
         "            res['posts'].append(post(txt, img=img))\n"),
    ],
    'mgr.py': [
        ("    cap = f\"TAKE PROFIT {n} ✅🔥🔥\\n\\n\" + __import__('hype').line(n)\n",
         "    cap = f\"TAKE PROFIT {n} ✅🔥🔥\\n\\n\" + __import__('hype').line(n)\n"
         f"    if {ON}: cap += '\\n\\n' + __import__('dwy').tp_call(n)\n"),
        ("        res['tps_hit'] = tr['tps_hit']\n        if tr['status'] != 'open':\n",
         "        res['tps_hit'] = tr['tps_hit']\n"
         f"        if {ON} and tr['status'].startswith('stopped'): __import__('dwy').record_loss(st['day'], tr['asset'], m.post)\n"
         f"        if live and {ON} and tr['status'] == 'open': __import__('dwy').news_tick(tr, tr['asset'], m.post)\n"
         "        if tr['status'] != 'open':\n"),
    ],
}
for fn, eds in EDITS.items():
    p = S / fn; s = p.read_text()
    if 'import os' not in s and 'os.' not in s.split('\n', 30)[-1]: pass
    for a, b in eds:
        if s.count(a) != 1: sys.exit(f'DWY patch: anchor not found once in {fn}')
        s = s.replace(a, b)
    p.write_text(s)
print('DWY upgrades installed: entry zone + limit, risk, reason, plan, news warning, TP calls, news alerts, stop-trading-today')
