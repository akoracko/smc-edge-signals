"""Game plan caption: longer and with real reasoning, different every day (Ako 26 Dec).
Built from: day-of-week context + what today's news means for each session + how each session is traded + one rotating insight.
The card is ABOVE the caption in Telegram, so the caption never says 'below'."""
import datetime as dt, random
OPEN = {
    0: ["Morning team ☕ new week, fresh start.", "Gm team ☀️ Monday, week one of the plan starts now.", "Morning fam ☕ let's set the tone for the week."],
    1: ["Morning team ☕ Tuesday, the week usually wakes up today.", "Gm team ☀️ here's how we're approaching Tuesday.", "Morning everyone 🙌 Tuesday plan."],
    2: ["Morning team ☕ midweek, same discipline.", "Gm team ☀️ Wednesday, halfway through the week.", "Morning fam ☕ here's the thinking for Wednesday."],
    3: ["Morning team ☕ Thursday, let's keep it clean.", "Gm team ☀️ Thursday plan.", "Morning everyone 🙌 here's what matters today."],
    4: ["Morning team ☕ last day of the week.", "Gm team ☀️ Friday, let's close the week properly.", "Morning fam ☕ Friday plan."],
}
DAY = {
    0: ["Monday ranges are often slower while the market works out its direction for the week. If the open is messy, we don't need to be in it.",
        "Mondays can open off the weekend gap. We let the first range form properly before we judge anything."],
    1: ["Tuesday often brings the first real move of the week once Monday's range is set. Same rules though, it has to come to our levels."],
    2: ["By midweek the market has usually shown its hand. We trade what's in front of us, not what we think should happen."],
    3: ["Thursday can be busy with data. If the open is choppy, no setup is still a good outcome."],
    4: ["Friday is about protecting the week, not making it. Don't try to win the whole week back on one trade.",
        "Friday afternoon moves can be thin and fast. If you're already up on the week, there's no need to force anything."],
}
SESS = [
    "London: GER40 builds its first 30 minutes after 07:00. We only look for an entry once that range is set and price breaks out of it with intent. GBPUSD follows at 08:00.",
    "New York: NAS100 and Gold get a full 60-minute range from the 14:30 open. Most fake moves happen inside that first hour, which is exactly why we wait it out.",
    "Asia tonight: JPN225 at the Tokyo open. Lower volume session, so the setup has to be clean or we leave it.",
]
INSIGHT = [
    "Your job today isn't to find a trade. It's to recognise a good one when it shows up and ignore everything else.",
    "One clean trade a day is plenty to pass a challenge. Five average ones is how accounts get blown.",
    "The range tells you where the market agreed on price. The breakout tells you who won. We only want to be on the winning side.",
    "Missing a move costs you nothing. Chasing one costs you money. Let it go and wait for the next.",
    "Prop firms don't pay for excitement, they pay for consistency. Boring execution is the edge.",
    "If you've hit your daily limit or you're on tilt, the best trade today is no trade. The setup will be there tomorrow.",
    "Size is the one thing you fully control. Keep it the same on every trade so one loss never decides your day.",
    "A stop loss isn't a failure, it's the price of finding out. Take it clean and move on.",
    "Most losing days start with one trade taken out of boredom. Know your sessions and stay out between them.",
    "Wait for confirmation. An early entry feels smart until the range gets swept and you're stopped out first.",
]
def holiday(day):
    return (day.month == 12 and day.day >= 27) or (day.month == 1 and day.day <= 2)
def news_logic(news):
    if news is None:
        return "The news calendar didn't load this morning, so double-check ForexFactory before you take anything."
    if not news:
        return "No high-impact news today, so the ranges should be driven by price, not headlines. That usually means cleaner breakouts."
    out = []
    for t, c, title in news:
        h = int(t[:2]) * 60 + int(t[3:])
        if h < 7 * 60: out.append(f"{c} {title} at {t} is before London, so it should be priced in by the open.")
        elif h < 12 * 60: out.append(f"{c} {title} at {t} lands in the London session. Expect a spike around it. Don't be in a fresh entry right as it drops.")
        elif h < 14 * 60 + 30: out.append(f"{c} {title} at {t} is before the New York open. It can stretch the range, so if the first hour is huge, the move may already be done.")
        else: out.append(f"{c} {title} at {t} lands inside the New York session. Check your firm's rules on trading around news before you hold anything through it.")
    return "\n".join(out[:3])
def caption(day, news, seed=None):
    r = random.Random(seed if seed is not None else day.toordinal())
    wd = min(day.weekday(), 4)   # weekend test runs read as Friday
    parts = [r.choice(OPEN[wd]), "The plan's on the card 👆"]
    parts.append(r.choice(DAY[wd]))
    if holiday(day):
        parts.append("Holiday week, so liquidity is thinner than usual. Fewer clean setups is normal. Sitting out is part of the plan, not a missed day.")
    parts.append(news_logic(news))
    parts.append(SESS[day.toordinal() % 2] if wd == 4 else SESS[day.toordinal() % 3])
    parts.append(r.choice(INSIGHT) + " 🎯")
    return "\n\n".join(parts)
