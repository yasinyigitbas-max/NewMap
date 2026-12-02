"""assetgen fonts: the tool carries its own (fonts/, DejaVu: free to pass on, see fonts/DEJAVU_LICENSE.txt), so signs
and sheets come out the same on Windows and Linux. font(name, size) -> a PIL font; a name the folder does not hold falls
back to the same family's system file if one is found, else to DejaVu Sans Bold."""
import os
from PIL import ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OWN = {'sans': 'DejaVuSans-Bold.ttf', 'sansr': 'DejaVuSans.ttf', 'serif': 'DejaVuSerif-Bold.ttf', 'mono': 'DejaVuSansMono-Bold.ttf'}
SYSTEM = {   # (only the old texture maker's extra faces: optional)
    'italic': ['/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf', 'C:/Windows/Fonts/georgiaz.ttf'],
    'cond': ['/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf', 'C:/Windows/Fonts/arialnb.ttf'],
    'free': ['/usr/share/fonts/truetype/freefont/FreeSansBold.ttf', 'C:/Windows/Fonts/arialbd.ttf'],
    'round': [os.path.join(HERE, '..', '..', 'ui', 'fonts', 'Nunito.ttf')]}
_cache = {}


def path(name):
    if name in OWN: return os.path.join(HERE, 'fonts', OWN[name])
    for p in SYSTEM.get(name, []):
        if os.path.exists(p): return p
    return os.path.join(HERE, 'fonts', OWN['sans'])


def font(name, size):
    k = (name, int(size))
    if k not in _cache: _cache[k] = ImageFont.truetype(path(name), int(size))
    return _cache[k]
