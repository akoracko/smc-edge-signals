"""Game plan caption v3 (Ako 26 Dec 13:43): SHORT, 3 lines, different every day. The card is above, so never 'below'.
Line 1 opener (by weekday) · line 2 the one thing that matters today (news, else day/holiday logic) · line 3 one insight (no repeat for 24 days)."""
import random
OPEN = {
    0: ["Alright team, new week, plan's on the card 👆", "New day team, Monday plan is up 👆", "Alright fam, fresh week, here's the plan 👆",
        "Hey everyone, week starts now, plan's up 👆", "New day, Monday's plan is on the card 👆"],
    1: ["Alright team, Tuesday plan's up 👆", "New day team, here's Tuesday 👆", "Alright fam, plan for today 👆",
        "Hey everyone, Tuesday, plan's on the card 👆", "New day, day two, here's what we're watching 👆"],
    2: ["Alright team, midweek plan's up 👆", "New day team, Wednesday plan 👆", "Alright fam, halfway through, here's today 👆",
        "Hey everyone, Wednesday, plan's on the card 👆", "New day, midweek, same discipline. Plan's up 👆"],
    3: ["Alright team, Thursday plan's up 👆", "New day team, here's Thursday 👆", "Alright fam, plan for today 👆",
        "Hey everyone, Thursday, plan's on the card 👆", "New day, nearly there, here's today 👆"],
    4: ["Alright team, last day of the week, plan's up 👆", "New day team, Friday plan 👆", "Alright fam, let's close the week properly 👆",
        "Hey everyone, Friday, plan's on the card 👆", "New day, Friday, here's what we're watching 👆"],
}
DAY = {
    0: ["Mondays can be slow while the market picks a direction. If the open is messy, we don't need to be in it.",
        "First session of the week. We let the range form properly before we judge anything."],
    1: ["Tuesday often brings the first real move of the week. Same rules, it has to come to our levels.",
        "Monday's range is set, so today's breakouts tend to mean more. We still wait for confirmation."],
    2: ["By midweek the market has usually shown its hand. We trade what's in front of us, not what we expect.",
        "Midweek ranges can be wide. Let the first move happen, then look for ours."],
    3: ["Thursdays can get busy. If the open is choppy, no setup is still a good outcome.",
        "Late in the week moves can stretch. We only want the clean ones."],
    4: ["Friday is about protecting the week, not making it. No need to force anything.",
        "If you're already up on the week, Friday is not the day to give it back."],
}
INSIGHT = [
    "One clean trade is enough. Five average ones is how accounts get blown.",
    "Missing a move costs nothing. Chasing one costs money.",
    "Prop firms pay for consistency, not excitement.",
    "On tilt or near your daily limit? Then the best trade today is no trade.",
    "Same size on every trade, so one loss never decides your day.",
    "A stop loss isn't failure, it's the price of finding out.",
    "Most losing days start with one boredom trade. Stay out between sessions.",
    "Wait for confirmation. Early entries get swept first.",
    "The range shows where price agreed. The breakout shows who won.",
    "Your job isn't to find a trade. It's to spot a good one and ignore the rest.",
    "Protect the account first. Profits come from still being here.",
    "No setup, no trade. Simple as that.",
    "Patience is a position too.",
    "If you have to talk yourself into it, it's not the setup.",
    "Small, boring, consistent. That's what passes challenges.",
    "The market will be here tomorrow. Make sure your account is too.",
    "Trade the plan, not your feelings about the last trade.",
    "Fewer trades, better trades.",
    "Let the trade come to you. Never chase it.",
    "Good traders spend most of the day waiting. That's the job.",
    "Losses are part of it. Breaking your rules isn't.",
    "If you're up on the week, protect it.",
    "Clean entry or no entry.",
    "Discipline today is the payout next month.",
]
def holiday(day): return (day.month == 12 and day.day >= 27) or (day.month == 1 and day.day <= 2)
def key_line(day, news, r):
    if news is None: return "News calendar didn't load, so check ForexFactory before you take anything."
    if news:
        t, c, title = news[0]; h = int(t[:2]) * 60 + int(t[3:]) if t[:2].isdigit() else 0
        more = f" (+{len(news) - 1} more on the card)" if len(news) > 1 else ''
        if h < 4 * 60 + 15: return f"{c} {title} at {t} lands in the Asia session. Don't be in a fresh entry as it drops{more}."
        if h < 7 * 60: return f"{c} {title} at {t} is before London, it should be priced in by the open{more}."
        if h < 12 * 60: return f"{c} {title} at {t} lands in London. Don't be in a fresh entry as it drops{more}."
        if h < 14 * 60 + 30: return f"{c} {title} at {t} is before New York. If the first hour is huge, the move may already be done{more}."
        return f"{c} {title} at {t} lands in New York. Check your firm's news rules before holding through it{more}."
    if holiday(day): return "Holiday week, liquidity is thin. Fewer clean setups is normal, sitting out is part of the plan."
    return r.choice(DAY[min(day.weekday(), 4)])
def caption(day, news, seed=None):
    r = random.Random(seed if seed is not None else day.toordinal())
    return "\n\n".join([r.choice(OPEN[min(day.weekday(), 4)]), key_line(day, news, r), INSIGHT[day.toordinal() % len(INSIGHT)]])
