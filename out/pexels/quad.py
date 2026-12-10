import os, sys
from PIL import Image, ImageDraw
slug = sys.argv[1]; ids = sys.argv[2].split(','); out = sys.argv[3]
d = f'out/pexels/{slug}/preview'
W,H = 640, 480
sheet = Image.new('RGB',(2*W, 2*H),(245,245,245)); dr=ImageDraw.Draw(sheet)
for i,pid in enumerate(ids[:4]):
    p=os.path.join(d,pid+'.jpg')
    if not os.path.exists(p):
        dr.text(((i%2)*W+6,(i//2)*H+6), pid+' MISSING', fill=(200,0,0)); continue
    im=Image.open(p).convert('RGB'); im.thumbnail((W-10,H-32))
    sheet.paste(im,((i%2)*W+(W-im.width)//2,(i//2)*H+28))
    dr.text(((i%2)*W+6,(i//2)*H+6),pid,fill=(0,0,0))
sheet.save(out,quality=88); print(out)
