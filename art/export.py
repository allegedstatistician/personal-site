"""Turn a rendered painting into the WebP the site uses.

Usage: python3 export.py out/walking-into-fog.png ../src/assets/ink/walking-into-fog.webp
Keeps it grayscale; Astro makes the smaller sizes at build time.
"""
import sys
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
Image.open(src).convert("L").save(dst, "WEBP", quality=82, method=6)
print("wrote", dst)
