import os, sys
from PIL import Image, ImageDraw
slug = sys.argv[1]; ids = sys.argv[2].split(',')
out = sys.argv[3]
d = f'out/pexels/{slug}/preview'
W, H = 700, 520
sheet = Image.new('RGB', (W*len(ids), H), (245,245,245))
dr = ImageDraw.Draw(sheet)
for i,pid in enumerate(ids):
    im = Image.open(os.path.join(d,pid+'.jpg')).convert('RGB')
    im.thumbnail((W-10, H-34))
    sheet.paste(im, (i*W+(W-im.width)//2, 28))
    dr.text((i*W+6, 6), f'{pid}', fill=(0,0,0))
sheet.save(out, quality=88)
print(out, sheet.size)
