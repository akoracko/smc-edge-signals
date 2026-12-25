"""Channel backup (Ako 25 Dec 2026): every new post in our channels is forwarded into the private RP CHANNEL BACKUP channel.
Runs every 10 minutes from .github/workflows/channel_backup.yml with the signals bot (admin in every channel below).
Telegram keeps new posts for the bot for 24 hours, so a late or skipped run loses nothing.
Note: posts the bot sends itself (e.g. forwarded TPs) don't come back to it, so they aren't in the backup."""
import os, json, urllib.request, urllib.parse, time
SOURCES = {'-1003865593821': 'FUNDED RAPID PASS!', '-1004381561004': 'JacobSMC Trading Community'}
BACKUP = '-1005665417688'   # RP CHANNEL BACKUP (private)
T = os.environ['TG']


def api(method, **p):
    d = urllib.parse.urlencode({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in p.items()}).encode()
    for i in range(3):
        try: return json.loads(urllib.request.urlopen('https://api.telegram.org/bot' + T + '/' + method, d, timeout=40).read())
        except Exception as ex:
            err = type(ex).__name__   # never print the request: it holds the bot token
            if hasattr(ex, 'read'):
                try:
                    r = json.loads(ex.read())
                    if r.get('parameters', {}).get('retry_after'): time.sleep(r['parameters']['retry_after'] + 1); continue
                    return r
                except Exception: pass
            time.sleep(3)
    return {'ok': False, 'description': err}


ups = api('getUpdates', timeout=0, limit=100, allowed_updates=['channel_post'])
if not ups.get('ok'): raise SystemExit('getUpdates failed: ' + str(ups.get('description')))
last, n = None, 0
for u in ups['result']:
    last = u['update_id']
    m = u.get('channel_post')
    if not m or str(m['chat']['id']) not in SOURCES: continue
    r = api('forwardMessage', chat_id=BACKUP, from_chat_id=m['chat']['id'], message_id=m['message_id'], disable_notification='true')
    n += bool(r.get('ok'))
    print('backed up', SOURCES[str(m['chat']['id'])], m['message_id'], r.get('ok'), '' if r.get('ok') else r.get('description'), flush=True)
    time.sleep(1)
if last is not None: api('getUpdates', offset=last + 1, timeout=0, limit=1, allowed_updates=['channel_post'])   # mark them done
print('backed up', n, 'post(s)')
