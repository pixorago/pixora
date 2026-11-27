#!/usr/bin/env python3
"""Pixora team-photo treatment: ONE look for every team member.

Usage:  python3 project-docs/team-photo.py INPUT.png NAME --eye-y 520
  NAME     file stem, e.g. muhalab  ->  assets/team/muhalab-400.webp and -800.webp
  --eye-x/--crop-w  optional zoom: face column and crop width, for full-body or wide photos
  --eye-y  pixel row of the eye line in the ORIGINAL photo (so every face sits at
           the same height in the 4:5 frame)

What it does (global tone only, no retouching, the face is never altered):
  1. crop 4:5 with the eye line at 38% of the frame height
  2. black-and-white, gentle contrast curve
  3. duotone: shadows -> Pixora black #141414, highlights -> warm white #F6F1E3
  4. soft vignette, then a fade to #141414 at the bottom so the photo melts into the dark cards
Requires: pip install pillow
"""
import argparse, os
from PIL import Image, ImageOps, ImageEnhance

BLACK=(0x14,0x14,0x14); LIGHT=(0xF6,0xF1,0xE3)
ap=argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('name')
ap.add_argument('--eye-y',type=int,required=True)
ap.add_argument('--eye-x',type=int,help='pixel column of the face centre (only with --crop-w)')
ap.add_argument('--crop-w',type=int,help='width in source pixels of the crop box, to zoom into full-body or wide photos')
a=ap.parse_args()
im=ImageOps.exif_transpose(Image.open(a.src)).convert('RGB')
W,H=im.size
if a.crop_w:
    W2=min(a.crop_w,W); ch=min(int(W2*1.25),H); W2=int(ch/1.25)
    cx=a.eye_x if a.eye_x is not None else W//2
    x0=max(0,min(W-W2,cx-W2//2))
elif int(W*1.25)>H: ch=H; W2=int(H/1.25); x0=(W-W2)//2
else: ch=int(W*1.25); x0=0; W2=W
top=max(0,min(H-ch,int(a.eye_y-0.38*ch)))
im=im.crop((x0,top,x0+W2,top+ch))
g=ImageOps.autocontrast(ImageOps.grayscale(im),cutoff=1)
g=ImageEnhance.Contrast(g).enhance(1.12)
duo=ImageOps.colorize(g,black=BLACK,white=LIGHT,midpoint=118)
# global vignette: darkens the edges so any wall/background settles into the dark UI
import math
vw,vh=duo.size; vig=Image.new('L',duo.size,0); px=vig.load()
for y in range(vh):
    for x in range(vw):
        d=math.hypot((x-vw*0.5)/(vw*0.62),(y-vh*0.42)/(vh*0.62))
        px[x,y]=int(255*min(1,max(0,(d-0.55)/0.75))**1.4*0.78)
duo=Image.composite(Image.new('RGB',duo.size,BLACK),duo,vig)
fade=Image.new('L',duo.size,0); h=duo.size[1]; start=int(h*0.80)
for y in range(start,h):
    fade.paste(int(255*((y-start)/(h-start))**1.6),(0,y,duo.size[0],y+1))
duo=Image.composite(Image.new('RGB',duo.size,BLACK),duo,fade)
os.makedirs('assets/team',exist_ok=True)
for w in (400,800):
    out=duo.resize((w,int(w*1.25)),Image.LANCZOS)
    out.save(f'assets/team/{a.name}-{w}.webp','WEBP',quality=82,method=6)
    print('wrote',f'assets/team/{a.name}-{w}.webp')
