"""thumbnail 640x336 webp من غلاف المقال: python3 tools/content/thumbs.py slug [slug...]"""
import os, sys
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
for s in sys.argv[1:]:
    im = Image.open(f'{ROOT}/static/images/blog/{s}.jpg').convert('RGB')
    im.resize((640, 336), Image.LANCZOS).save(f'{ROOT}/static/images/blog/thumbs/{s}.webp', 'WEBP', quality=80)
    print(s)
