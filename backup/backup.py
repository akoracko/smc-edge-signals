"""Channel backup (Ako 25 Dec 2026): every new post in our channels is forwarded into the private RP CHANNEL BACKUP channel.
Started every 20 minutes by dispatcher.yml (.github/workflows/channel_backup.yml) with the signals bot (admin in every channel below).
Telegram keeps new posts for the bot for 24 hours, so a late or skipped run loses nothing.
Note: posts the bot sends itself (e.g. forwarded TPs) don't come back to it, so they aren't in the backup.
25 Dec: the free community has "Restrict saving content" on, so Telegram refuses forwards from it. Those posts are
re-sent into the backup instead (same text, links, photo/video/voice), with a small label saying where they came from."""
import os, json, urllib.request, urllib.parse, time, uuid
SOURCES = {'-1003865593821': 'FUNDED RAPID PASS!', '-1004381561004': 'JacobSMC Trading Community', '-1003771729652': 'PROP LIGHTSPEED'}   # Lightspeed added 25 Dec (Ako 17:20)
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


def upload(method, field, data, name, **p):
    bnd = uuid.uuid4().hex; body = b''
    for k, v in p.items():
        v = json.dumps(v) if isinstance(v, (list, dict)) else str(v)
        body += f'--{bnd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += f'--{bnd}\r\nContent-Disposition: form-data; name="{field}"; filename="{name}"\r\n\r\n'.encode() + data + f'\r\n--{bnd}--\r\n'.encode()
    req = urllib.request.Request('https://api.telegram.org/bot' + T + '/' + method, body, {'Content-Type': 'multipart/form-data; boundary=' + bnd})
    try: return json.loads(urllib.request.urlopen(req, timeout=120).read())
    except Exception as ex: return {'ok': False, 'description': type(ex).__name__}   # never print the request


MEDIA = [('photo', 'sendPhoto'), ('video', 'sendVideo'), ('voice', 'sendVoice'), ('audio', 'sendAudio'), ('animation', 'sendAnimation'), ('document', 'sendDocument')]


def resend(m, src):
    """Re-send a post that can't be forwarded (protected channel)."""
    label = api('sendMessage', chat_id=BACKUP, text=f'↓ {src} · post {m["message_id"]}', disable_notification='true')
    reply = {'message_id': label['result']['message_id']} if label.get('ok') else None
    extra = {'disable_notification': 'true'}
    if reply: extra['reply_parameters'] = reply
    if 'text' in m:
        return api('sendMessage', chat_id=BACKUP, text=m['text'], entities=m.get('entities', []), link_preview_options={'is_disabled': True}, **extra)
    for kind, method in MEDIA:
        if kind not in m: continue
        obj = m[kind][-1] if kind == 'photo' else m[kind]
        cap = {'caption': m.get('caption', ''), 'caption_entities': m.get('caption_entities', [])}
        r = api(method, chat_id=BACKUP, **{kind: obj['file_id']}, **cap, **extra)
        if r.get('ok'): return r
        f = api('getFile', file_id=obj['file_id'])   # last try: download and upload again (files up to 20MB)
        if not f.get('ok'): return f
        try: data = urllib.request.urlopen('https://api.telegram.org/file/bot' + T + '/' + f['result']['file_path'], timeout=120).read()
        except Exception as ex: return {'ok': False, 'description': type(ex).__name__}
        return upload(method, kind, data, f['result']['file_path'].split('/')[-1], chat_id=BACKUP, **cap, **extra)
    return api('sendMessage', chat_id=BACKUP, text='(post type not copied: ' + ', '.join(k for k in m if k not in ('chat', 'date', 'message_id', 'sender_chat')) + ')', **extra)


KINDS = ['channel_post', 'chat_member', 'edited_channel_post']   # same list as every other reader of these updates; chat_member = somebody joined or left (join alerts, Ako 28 Dec)
n, seen = 0, []
for page in range(10):
    ups = api('getUpdates', timeout=0, limit=100, allowed_updates=KINDS)
    if not ups.get('ok'): raise SystemExit('getUpdates failed: ' + str(ups.get('description')))
    full = len(ups['result']) == 100
    # a fresh post from any other channel is left waiting for 10 minutes, because another job reads it too (30 Dec)
    for i, u in enumerate(ups['result']):
        m = u.get('channel_post') or u.get('edited_channel_post')
        if m and str(m['chat']['id']) not in SOURCES and time.time() - max(m['date'], m.get('edit_date', 0)) < 600: ups['result'] = ups['result'][:i]; full = False; break
    if not ups['result']: break
    for u in ups['result']:
        m = u.get('channel_post')
        if not m or str(m['chat']['id']) not in SOURCES: continue
        r = api('forwardMessage', chat_id=BACKUP, from_chat_id=m['chat']['id'], message_id=m['message_id'], disable_notification='true')
        if not r.get('ok'): r = resend(m, SOURCES[str(m['chat']['id'])])   # protected channel: copy it over instead
        n += bool(r.get('ok'))
        print('backed up', SOURCES[str(m['chat']['id'])], m['message_id'], r.get('ok'), '' if r.get('ok') else r.get('description'), flush=True)
        time.sleep(1)
    seen += ups['result']
    api('getUpdates', offset=ups['result'][-1]['update_id'] + 1, timeout=0, limit=1, allowed_updates=KINDS)   # mark them done
    if not full: break
print('backed up', n, 'post(s)')
try:
    import joins; joins.handle(api, seen)
except Exception as ex: print('join alerts failed:', type(ex).__name__)   # never stops the backup
