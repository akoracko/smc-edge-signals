# SMC Edge signals (automated)

Runs the three SMC Edge signal sessions on GitHub Actions: GBPJPY London (07:28 UK), NAS100 New York open (09:30 NY),
GOLD Tokyo open (23:00 UK, Mon–Thu). No PC and no Claude needed.

The strategy engine is not stored here. It is downloaded at run time from Telegram using the `TG_BOT_TOKEN` secret.

- Test without posting: Actions → "SMC Edge signals" → Run workflow → session = gold, mode = check.
- Run a session by hand: same, mode = live.
- Each run keeps its result file under the run's "Artifacts".
