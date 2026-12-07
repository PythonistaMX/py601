#!/bin/bash
# render.sh A01 -> /tmp/py601-render/m_A01_*.png (mosaico de las diapositivas)
# Requiere LibreOffice (soffice), poppler (pdftoppm) y Pillow.
set -e
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p /tmp/py601-render
cd /tmp/py601-render
f=$(ls "$RAIZ"/presentaciones/autoestudio/py601_$1_*.pptx)
b=$(basename "$f" .pptx)
timeout 180 soffice --headless --convert-to pdf --outdir . "$f" >/dev/null 2>&1
rm -f $1-*.png
pdftoppm -r 45 -png $b.pdf $1
"${PYTHON:-python3}" - "$1" <<'PY'
import sys,glob
from PIL import Image
k=sys.argv[1]; fs=sorted(glob.glob(f'{k}-*.png')); ims=[Image.open(f) for f in fs]; w,h=ims[0].size
for part in range(0,len(ims),12):
    sub=ims[part:part+12]; c=3; r=(len(sub)+c-1)//c
    M=Image.new('RGB',(c*w,r*h),'white')
    for i,im in enumerate(sub): M.paste(im,((i%c)*w,(i//c)*h))
    M.save(f'm_{k}_{part//12}.png')
print(len(ims))
PY
