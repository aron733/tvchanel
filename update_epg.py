#!/usr/bin/env python3
from datetime import datetime, timedelta, timezone

now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
shows = [
    ("Clodo (1971)", 1967),
    ("Sintel (2010)", 888),
    ("Pub VOKYVO TV", 10),
    ("Agent 327 (2017)", 232),
    ("Cosmos Laundromat (2015)", 731),
    ("Sprite Fright (2021)", 630),
    ("Tears of Steel (2012)", 736),
]
lines = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<tv generator-info-name="VOKYVO TV">',
    '  <channel id="vokyvo">',
    '    <display-name>VOKYVO TV</display-name>',
    '    <icon src="https://tv.vokyvo.com/brand/logo.png"/>',
    '  </channel>',
]
cur = now
days = 7
end = now + timedelta(days=days)
while cur < end:
    for name, dur in shows:
        nxt = cur + timedelta(seconds=dur)
        lines.append(f'  <programme start="{cur.strftime("%Y%m%d%H%M%S")} +0000" stop="{nxt.strftime("%Y%m%d%H%M%S")} +0000" channel="vokyvo">')
        lines.append(f'    <title>{name}</title>')
        lines.append('  </programme>')
        cur = nxt
lines.append('</tv>')
open('/home/vokyvo/tvchanel/public/vokyvo.xml', 'w', encoding='utf-8').write('\n'.join(lines))
print('EPG updated for 7 days from', now)
