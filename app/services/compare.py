from pathlib import Path
from PIL import Image, ImageChops, ImageEnhance, ImageStat, ImageDraw, ImageFilter

def _pad(img, size):
    if img.size == size:
        return img
    canvas = Image.new("RGB", size, "white")
    canvas.paste(img, (0, 0))
    return canvas

def compare_images(old_path: Path, new_path: Path, diff_path: Path, threshold=0):
    old = Image.open(old_path).convert("RGB")
    new = Image.open(new_path).convert("RGB")
    size = (max(old.width, new.width), max(old.height, new.height))
    old = _pad(old, size)
    new = _pad(new, size)
    diff = ImageChops.difference(old, new)

    if not diff.getbbox():
        return False, 0.0

    total = sum(ImageStat.Stat(diff).sum)
    maximum = size[0] * size[1] * 255 * 3
    percent = round((total / maximum) * 100, 4)

    if percent < threshold:
        return True, percent
    diff_path.parent.mkdir(parents=True, exist_ok=True)
    annotated(old, new).save(diff_path)
    return True, percent


def annotated(old, new):
    size = (max(old.width, new.width), max(old.height, new.height))
    old, new = _pad(old.convert("RGB"), size), _pad(new.convert("RGB"), size)
    delta = ImageChops.difference(old, new)
    r,g,b = delta.split()
    mask = ImageChops.lighter(ImageChops.lighter(r,g),b)
    # Group adjacent changed tiles into readable horizontal regions.
    draw = ImageDraw.Draw(new)
    tile = 32
    for y in range(0, size[1], tile):
        start = None
        for x in range(0, size[0]+tile, tile):
            active = x < size[0] and bool(mask.crop((x,y,min(x+tile,size[0]),min(y+tile,size[1]))).getbbox())
            if active and start is None: start = x
            if not active and start is not None:
                draw.rectangle((start,y,min(x-1,size[0]-1),min(y+tile-1,size[1]-1)),outline="#e11d48",width=2)
                start = None
    return new
