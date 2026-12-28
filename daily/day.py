# DWY MANAGEMENT daily messages (Ako 27 Dec 2026): never more than these 2 a day.
#   look : 07:00 UK, London open, "we're looking for trades"
#   none : after New York is done, "no trades today", only if Asia + London + New York ALL had nothing
# Nothing goes out on days when every market is closed. Lines rotate, no emojis.
import sys, os, json, glob, time, subprocess, tempfile, datetime as dt, urllib.request, urllib.parse
from zoneinfo import ZoneInfo
UK = ZoneInfo('Europe/London'); ROOM = os.environ.get('DAY_CHAT', '-1005637231272')
DWY5 = {'e6jpn', 'mger', 'muj', 'mnzj', 'mnas', 'mgold', 'mspx', 'mgerny'}   # the new DWY mix (Ako 28 Dec)
LOOK = [
 "We're on the charts looking for London and New York trades now. If we see anything A+ we'll call it out in here",
 "London's opening and we're looking for trades from here through to New York. If something A+ shows up you'll see it in here",
 "Morning. We're locked in for London and New York, anything A+ gets called out in here",
 "We've started looking for today's London and New York trades. If it's A+ we'll send it, if it's not we leave it",
 "Charts are up for London, then New York later. The second we see something A+ it goes in here",
 "Looking for London and New York trades now. Keep your notifications on, if there's an A+ one we'll call it in here",
 "We're watching London now and New York after. Only sending it if it's A+, u know how we do it",
 "London open, we're on it. New York later. If we like what we see we'll call it out in here",
 "Alright we're looking for London and New York trades now. If it's A+ you'll know",
 "Back on the charts for London and New York. Anything A+ and we'll drop it in here straight away",
 "We're looking for London and New York trades now. No need to stare at the charts, we'll call it out in here",
 "Eyes on London from now, then New York. If there's an A+ trade it'll be in here",
 "We've started looking for London trades, New York's next. Sit tight, if something A+ comes we'll send it in here",
 "On the charts for London and New York. We're picky fr, so if we send something it's because it's A+",
 "Looking for trades in London and New York today. We'll do the watching, u just keep an eye on this chat",
 "London's getting going and so are we. Anything A+ between now and New York gets called out in here",
 "We're live on the charts for London, then New York. If the market gives us something A+ we'll send it over",
 "Starting the London session looking for trades, then it's New York. If there's a good one it's going in here",
 "We're scanning London now and New York later. Only the A+ ones make it into this chat",
 "Right, we're looking for London and New York trades. If an A+ one shows up we'll call it out in here",
 "Watching the London open now, New York this afternoon. If we get an A+ entry we'll post it in here with everything u need",
 "We're at the charts for London and New York. If nothing's A+ we wait, simple as that",
 "London first, New York after. We're looking for trades now. A+ or nothing",
 "We've got the London charts open and we're looking. New York later. You'll hear from us in here if it's A+",
 "Looking for London and New York trades from now. Get on with your day, we'll call it out in here if we see something A+",
 "We're on the hunt for London and New York trades. If it's A+ it's getting sent in here",
 "London's open and we're looking, New York after. Phone on loud lol, if it's A+ we're calling it",
 "We're looking for London and New York trades now. Not forcing anything, just waiting for the A+ one",
 "Charts open for London and New York. We'll let u know in here the moment there's an A+ one",
 "The search for London and New York trades starts now. If we find something A+ it goes straight in here",
]
NONE = [
 "No trades today. Nothing was A+ so we sat on our hands, that's how u keep the account safe",
 "Nothing today fr. We'd rather take zero trades than force a bad one. Back at it {n}",
 "No trades today. Boring? yeah. But boring keeps accounts alive",
 "We looked all day and nothing was clean enough. No trades today, we go again {n}",
 "No trades today. Account's untouched and that's a W in our book",
 "Nothing A+ today so we stayed out. Capital's safe, back {n}",
 "Zero trades today. U don't lose money on the trades u don't take",
 "No trades today. The market will still be there {n}, our job is to still have the account when it is",
 "Today was a no from us. Price was messy and we're not gambling the account on messy",
 "No trades today. Patience is literally what gets u funded and keeps u funded",
 "We stayed flat today. No drawdown, no stress, we look again {n}",
 "No trades today. If u didn't force anything either, that's a win for u too",
 "Nothing worth risking the account on today. Back on the charts {n}",
 "No trades today. We're not here to trade a lot, we're here to trade WELL",
 "Quiet one today, no trades. Protecting the account IS the strategy most days",
 "Nothing lined up with our rules today so we left it. Rules first, always",
 "No trades today. Most blown accounts come from days exactly like this, not ours",
 "We sat today out. Not every day deserves your money lol",
 "No trades today. We'd rather miss a move than take a bad one. Again {n}",
 "Nothing today. The hardest skill in trading is sitting still and we did it",
 "No trades today. If u were itching to enter something, that's the urge that blows accounts. Let it go",
 "Flat today. The goal is to still be here next month, not to trade every candle",
 "No trades today. Waiting is a position too",
 "We looked, nothing was A+, we left it. That's discipline. Back {n}",
 "No trades today. Zero risk taken, zero money lost",
 "Nothing clean today so we didn't touch it. Discipline > excitement every time",
 "No trades today. Prop firms reward consistency, not action",
 "Today gave us nothing. Not a bad day, a protected day",
 "No trades today. Clean account, clear head, we go again {n}",
 "We didn't take anything today. Funny how the days u don't trade are the ones that save your account",
 "No trades today. Not chasing it, if it's not our trade it's not our trade",
 "All noise today, no trades. We kept the account clean and we're back {n}",
 "No trades today. The A+ ones come to the people who wait",
 "Nothing for us today. No FOMO, no revenge, no stress",
 "No trades today. Some of our best weeks had days like this in them",
 "Sat on our hands today. Fewer trades, better trades, that's how it works",
 "No trades today. We only take the A+ stuff, everything else is noise",
 "Nothing today and honestly that's fine. The best traders do NOTHING most of the time",
 "No trades today. Protect the account today so u can grow it {n}",
 "We passed on everything today. Easy decision when nothing's A+. See u {n}",
]
def closed(d):   # days when all three sessions are off (same list as the engines)
    y = d.year; a = y % 19; b, c = divmod(y, 100); e, f = divmod(b, 4); g = (b - (b + 8)//25 + 1)//3; h = (19*a + b - e - g + 15) % 30
    i, k = divmod(c, 4); l = (32 + 2*f + 2*i - h - k) % 7; m = (a + 11*h + 22*l)//451; mo, dd = divmod(h + l - 7*m + 114, 31)
    return d.weekday() > 4 or d in {dt.date(y,1,1), dt.date(y,12,24), dt.date(y,12,25), dt.date(y,12,26), dt.date(y,12,31), dt.date(y,mo,dd+1) - dt.timedelta(days=2)}
def idx(d): return (d.toordinal() - 1)//7*5 + min(d.weekday(), 4)
def back(d):
    n = d + dt.timedelta(days=1)
    while closed(n): n += dt.timedelta(days=1)
    return 'tomorrow' if (n - d).days == 1 else n.strftime('%A') if (n - d).days < 7 else 'next week'
def look(d): return LOOK[idx(d) % len(LOOK)]
def none(d): return NONE[idx(d) % len(NONE)].format(n=back(d))
def quiet(rows, day):
    """True only if every DWY engine reported for this day and none of them had a trade. Anything missing or odd = False (say nothing)."""
    by = {}
    for k, r in rows:
        if k not in DWY5: continue   # GBPJPY = Free Signals only
        if r.get('date') == str(day): by.setdefault(k, []).append(r)
    return set(by) == DWY5 and all(r.get('result') == 'no setup' and not r.get('signal') for v in by.values() for r in v)
def send(t):
    T = open(os.path.expanduser('~/.smc/token')).read().strip()
    d = urllib.parse.urlencode({'chat_id': ROOM, 'text': t}).encode()
    print(urllib.request.urlopen(f'https://api.telegram.org/bot{T}/sendMessage', d, timeout=30).read()[:200])
def rows_from(folder):
    out = []
    for p in glob.glob(folder + '/**/*_last.json', recursive=True):
        out.append((os.path.basename(p)[:-10], json.load(open(p))))
    return out
def main_look():
    now = dt.datetime.now(UK); d = now.date(); t = now.replace(hour=7, minute=0, second=0, microsecond=0)
    if closed(d): print('markets closed, no message'); return
    if now > t + dt.timedelta(minutes=4): print('started too late, a trade could already be out, no message'); return
    if now < t: time.sleep((t - now).total_seconds())
    send(look(d))
def main_none():
    d = dt.datetime.now(ZoneInfo('America/New_York')).date()
    if closed(d): print('markets closed, no message'); return
    rows = rows_from(os.path.expanduser('~/.smc')); repo = os.environ['GITHUB_REPOSITORY']
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=26)).strftime('%Y-%m-%dT%H:%M:%SZ')
    a = json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/actions/artifacts?per_page=100']))['artifacts']
    for x in a:
        if x['name'].startswith(('result-asia-','result-london-')) and x['created_at'] >= since and not x['expired']:
            t = tempfile.mkdtemp(); subprocess.run(['gh','run','download',str(x['workflow_run']['id']),'-R',repo,'-n',x['name'],'-D',t], check=True); rows += rows_from(t)
    print([(k, r.get('date'), r.get('result'), bool(r.get('signal'))) for k, r in rows])
    if quiet(rows, d): send(none(d))
    else: print('a trade went out today, or a session is not confirmed, no message')
if __name__ == '__main__': {'look': main_look, 'none': main_none}[sys.argv[1]]()
