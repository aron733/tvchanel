#!/usr/bin/env python3
from datetime import datetime, timedelta, timezone
import json, urllib.request

# 1. Lire le streamer pour connaître le show courant + offset
try:
    with urllib.request.urlopen('http://127.0.0.1:10001/api/nowplaying', timeout=3) as r:
        nowplaying = json.loads(r.read().decode())
    current_name = nowplaying.get('show_name')
    offset = nowplaying.get('offset_seconds', 0)
    print(f"Streamer: {current_name} (offset {offset}s)")
except Exception as e:
    print(f"Streamer injoignable ({e}), fallback sur now")
    current_name = None
    offset = 0

shows = [
    ("Clodo (1971)", 1967),
    ("Sintel (2010)", 888),
    ("Pub VOKYVO TV", 10),
    ("Agent 327 (2017)", 232),
    ("Cosmos Laundromat (2015)", 731),
    ("Sprite Fright (2021)", 630),
    ("Tears of Steel (2012)", 736),
]

now = datetime.now(timezone.utc)

# 2. Trouver le show courant et calculer le début réel du cycle
if current_name and any(name == current_name for name, _ in shows):
    idx = next(i for i, (name, _) in enumerate(shows) if name == current_name)
    cur_dur = shows[idx][1]
    # Début réel du show courant = maintenant - offset
    cur_start = now - timedelta(seconds=offset)
    # Les shows suivants commencent à cur_start + cur_dur, etc.
    remaining = cur_dur - offset
    cur = cur_start
    ordered = shows[idx:] + shows[:idx]
else:
    cur = now
    ordered = shows
    remaining = 0

lines = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<tv generator-info-name="VOKYVO TV">',
    '  <channel id="vokyvo">',
    '    <display-name>VOKYVO TV</display-name>',
    '    <icon src="https://tv.vokyvo.com/brand/logo.png"/>',
    '  </channel>',
]

days = 7
end = now + timedelta(days=days)

# 3. Générer l'EPG en enchaînant les shows depuis le début réel du show courant
first = True
while cur < end:
    for name, dur in ordered:
        if first:
            nxt = cur + timedelta(seconds=dur)
            first = False
        else:
            nxt = cur + timedelta(seconds=dur)
        if nxt <= now:
            cur = nxt
            continue
        lines.append(f'  <programme start="{cur.strftime("%Y%m%d%H%M%S")} +0000" stop="{nxt.strftime("%Y%m%d%H%M%S")} +0000" channel="vokyvo">')
        lines.append(f'    <title>{name}</title>')
        lines.append('  </programme>')
        cur = nxt
        if cur >= end:
            break
    # une fois le premier cycle fait, on repart dans l'ordre original pour les cycles suivants
    ordered = shows

lines.append('</tv>')
open('/home/vokyvo/tvchanel/public/vokyvo.xml', 'w', encoding='utf-8').write('\n'.join(lines))
print(f'EPG updated for 7 days from {now}')
