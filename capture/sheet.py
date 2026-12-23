"""確認用: 章ごとに 画像+当たり枠(赤) を並べた一覧画像を作る"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('GUIDE_OUT') or os.path.join(ROOT, 'out_guide')
course = sys.argv[1]
only = sys.argv[2:]
data = json.load(open(f'{OUT}/{course}.json', encoding='utf-8'))
font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 22)
TH = 420
rows = []
for ch in data['chapters']:
    if only and ch['id'] not in only:
        continue
    if not ch.get('pages'):
        continue
    tiles = []
    for pg in ch['pages'] + [ch['final']]:
        im = Image.open(f"{OUT}/{course}/{ch['id']}/{pg['image']}").convert('RGB')
        s = im.width / pg['width']
        d = ImageDraw.Draw(im)
        for i, t in enumerate(pg.get('targets', [])):
            b = t['box']
            d.rectangle([b['x'] * s, b['y'] * s, (b['x'] + b['w']) * s, (b['y'] + b['h']) * s], outline=(255, 40, 40), width=5)
            d.text((b['x'] * s + 4, b['y'] * s + 2), str(i + 1), fill=(255, 40, 40), font=font)
        r = TH / im.height
        tiles.append(im.resize((int(im.width * r), TH)))
    w = sum(t.width for t in tiles) + 10 * len(tiles)
    row = Image.new('RGB', (max(w, 600), TH + 34), 'white')
    ImageDraw.Draw(row).text((4, 2), f"{ch['id']} {ch['title']}", fill='black', font=font)
    x = 0
    for t in tiles:
        row.paste(t, (x, 34)); x += t.width + 10
    rows.append(row)
W = max(r.width for r in rows); H = sum(r.height for r in rows)
out = Image.new('RGB', (W, H), 'white'); y = 0
for r in rows:
    out.paste(r, (0, y)); y += r.height
path = f'/tmp/sheet_{course}_{only[0] if only else "all"}.png'
out.save(path)
print(path, out.size)
