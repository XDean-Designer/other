from PIL import Image
import os

d = os.path.dirname(os.path.abspath(__file__))

# Red ref is 390x173 canvas; card frame is 366x141 centered with shadow
red = Image.open(os.path.join(d, "ref-red.png")).convert("RGBA")
print("red canvas", red.size)
# Prefer exact design size crop from known Figma frame padding in this export
left = (red.size[0] - 366) // 2
top = (red.size[1] - 141) // 2
# If shadow makes vertical larger, search opaque red-ish pixels for content box
px = red.load()
xs, ys = [], []
for y in range(red.size[1]):
    for x in range(red.size[0]):
        r, g, b, a = px[x, y]
        # strong red/coral card fill (not pale shadow)
        if a > 220 and r > 180 and g < 180 and b < 180:
            xs.append(x); ys.append(y)
if xs:
    box = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
    print("red content bbox", box, box[2]-box[0], box[3]-box[1])
    # Expand slightly to include soft edge of rounded rect, then fit 366x141
    pad = 2
    box2 = (
        max(0, box[0] - pad),
        max(0, box[1] - pad),
        min(red.size[0], box[2] + pad),
        min(red.size[1], box[3] + pad),
    )
    cropped = red.crop(box2)
else:
    cropped = red.crop((left, top, left + 366, top + 141))
today = cropped.resize((366, 141), Image.Resampling.LANCZOS)
today.save(os.path.join(d, "card-today.png"))
print("today saved", today.size, "sample", today.getpixel((30, 30)), today.getpixel((180, 100)))

white = Image.open(os.path.join(d, "ref-white.png")).convert("RGBA")
store = white if white.size == (366, 141) else white.resize((366, 141), Image.Resampling.LANCZOS)
store.save(os.path.join(d, "card-store.png"))
print("store saved", store.size, "sample", store.getpixel((30, 30)), store.getpixel((180, 100)))
