import sys, glob
from PIL import Image
prefix, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(prefix + "-*.jpg"))
for k in range(0, len(fs), 4):
    ims = [Image.open(f) for f in fs[k:k+4]]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w*2+10, h*2+10), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i%2)*(w+10), (i//2)*(h+10)))
    p = f"{out}_{k//4+1}.jpg"; sheet.save(p, quality=85); Image.open(p).verify(); print(p)
