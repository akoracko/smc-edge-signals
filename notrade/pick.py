# No-trade message bank (Ako 26 Dec 2026): framed as a WIN, rotates so it never reads automated. v2 13:25: half the length, max one emoji, DWY only.
# pick(label, room) -> text. Index moves 3 a day and 1 per session, so no repeat within a week (21 lines), and DWY uses a
# different offset than Free Signals so people in both rooms don't see the same line on the same day.
import datetime as _dt
from zoneinfo import ZoneInfo as _Z
NT = [
    "No trade this {s} session. No A+ setup, so we stayed out.\n\nCapital protected. That's a win.",
    "{s}: no setup, no trade. Zero losses today, and that's discipline paying you ✅",
    'Nothing clean in {s}, so we sat on our hands.\n\nAccount untouched. Next session we go again.',
    "No trade in {s}. Most accounts get blown forcing days like this. We don't.",
    '{s} done, we passed. No money left the account, and protecting capital is winning.',
    "No trade this {s} session. No revenge, no FOMO. That's how funded traders stay funded.",
    "Sitting out {s} was the right call. Every day you don't lose gets you closer to the payout.",
    '{s} gave us nothing worth taking, so we took nothing. Discipline +1 ✅',
    'Zero trades, zero losses this {s} session. Protect the account and the profits follow.',
    'Quiet {s} session. No setup, no drawdown. Locked in for the next one.',
    "No entry in {s}. The trades you don't take matter as much as the ones you do.",
    "{s}: no A+ setup, so we're flat. A flat day keeps you in the game, and staying in the game is how you get paid.",
    "No trade this {s} session, and that's the plan working. We wait for the setup that pays.",
    'Win of the day: account protected. Nothing clean in {s}, so we stayed out.',
    "No trade, no problem. {s} didn't line up, so we keep the powder dry for the next one.",
    '{s} wrapped, account untouched. Stack enough days like this and the payouts come.',
    "Sat this {s} session out. That's not missing out, that's dodging the trades that cost you.",
    'No setup in {s}, capital protected. Patience over boredom trades, every time.',
    'Clean sheet this {s} session. No trade, no loss, no stress ✅',
    '{s}: nothing worth our money today. We only pull the trigger on A+ setups.',
    'Patience paid again. No trade in {s}, not one dollar lost.',
]
def pick(label, room='fs', today=None):
    d = today or _dt.datetime.now(_Z('Europe/London')).date()
    si = {'Asia': 0, 'London': 1, 'New York': 2}.get(label, 0)
    i = (d.toordinal() * 3 + si + (11 if room == 'dwy' else 0)) % len(NT)
    return NT[i].format(s=label)
