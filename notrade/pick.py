# No-trade message bank (Ako 26 Dec 2026): framed as a WIN, more hype, rotates so it never reads automated.
# pick(label, room) -> text. Index moves 3 a day and 1 per session, so no repeat within a week (21 lines), and DWY uses a
# different offset than Free Signals so people in both rooms don't see the same line on the same day.
import datetime as _dt
from zoneinfo import ZoneInfo as _Z
NT = [
    "No trade this {s} session, and that's a WIN 🏆\n\nThe market didn't give us an A+ setup, so we didn't force one. Capital protected, mind clear.\n\nThe best traders get paid for waiting. We go again next session 💪",
    "{s} session: no setup = no trade ✅\n\nZero losses today. That's not a quiet day, that's discipline paying you 💰\n\nWe stay patient and strike when it's clean 🎯",
    "Nothing clean in {s} today, so we sat on our hands 🙌\n\nAccount untouched. Stress level zero. That's a green day in our book 🟢\n\nNext session we're locked in again 🔥",
    "No trade in {s}. Account still fully loaded 🔋\n\nMost traders blow accounts on days like this by forcing it. We don't.\n\nPatience is a position too. See you next session 👊",
    "{s} done: we passed ✋\n\nNo A+ setup showed up, so no money left the account. Protecting capital IS winning 🏆\n\nWhen the setup comes, we'll be ready 🎯",
    "Another day the account didn't go backwards ✅\n\nNo trade this {s} session. No revenge, no FOMO, no forced entries.\n\nThat's how funded traders stay funded 💪",
    "No trade this {s} session 🧘‍♂️\n\nSitting out is a skill, and you just levelled it up 📈 Every day you don't lose is a day closer to that payout.\n\nWe go again next session 🔥",
    "{s} gave us nothing worth taking, so we took nothing 😎\n\nCapital safe. Discipline +1. That's a W ✅\n\nThe next clean setup is the one we want. Stay ready 🎯",
    "Zero trades, zero losses this {s} session 🛡️\n\nThe market isn't going anywhere. Our job is to wait for the trade that's actually worth it.\n\nProtect the account, the profits follow 💰",
    "Quiet {s} session, and we love it 🙌\n\nNo setup, no stress, no drawdown. Your account just had a great day doing nothing 😂\n\nLocked in for the next one 🔒",
    "No entry in {s} today ✋\n\nThe trades you don't take are just as important as the ones you do. That's the whole game 🧠\n\nCapital protected ✅ Back at it next session",
    "{s}: no A+ setup, so we're flat and happy 🟢\n\nA flat day keeps you in the game. Staying in the game is how you get paid 💸\n\nNext session, same plan 💪",
    "We didn't trade this {s} session, and that's exactly the plan working ✅\n\nNo forcing. No gambling. Just waiting for the setup that pays.\n\nRest up, we go again 🔥",
    "Win of the day: we protected the account 🏆\n\nNothing clean in {s}, so we stayed out. Boring is profitable 😎\n\nSee you next session 👊",
    "No trade, no problem 👌\n\n{s} didn't line up, so we keep the powder dry 🔋 The best entries come to the patient ones.\n\nNext session we hunt again 🎯",
    "{s} session wrapped, account untouched ✅\n\nEvery day you don't give money back to the market is a win. Stack enough of those and the payouts come 💰\n\nWe go again next session",
    "Sat this {s} session out 🧘‍♂️\n\nThat's not missing out. That's dodging the trades that would've cost you 🛡️\n\nOne clean setup is all we need. Stay locked in 🔒",
    "No setup in {s} = capital protected 💪\n\nThe market rewards patience and punishes boredom trades. We choose patience every time.\n\nNext session, we're ready 🎯",
    "Clean sheet this {s} session 🟢\n\nNo trade, no loss, no stress. You'll thank yourself for days like this when you're passing challenges 🏆\n\nSee you next session 🔥",
    "{s}: nothing worth our money today 🙅‍♂️\n\nWe only pull the trigger on A+ setups. Everything else is noise.\n\nAccount safe, mindset sharp ✅ Back next session",
    "Patience paid again 💰\n\nNo trade in {s}, which means not one dollar lost. That's the kind of consistency prop firms pay for 🏆\n\nWe go again next session 💪",
]
def pick(label, room='fs', today=None):
    d = today or _dt.datetime.now(_Z('Europe/London')).date()
    si = {'Asia': 0, 'London': 1, 'New York': 2}.get(label, 0)
    i = (d.toordinal() * 3 + si + (11 if room == 'dwy' else 0)) % len(NT)
    return NT[i].format(s=label)
