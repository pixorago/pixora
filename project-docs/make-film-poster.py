#!/usr/bin/env python3
"""Render the 16:9 film posters (Arabic + English) from the brand elements of the 9:16 cover.
Output: assets/film/poster-ar.webp and poster-en.webp (1920x1080). Needs: playwright + chromium.
Run from the repo root: python3 project-docs/make-film-poster.py
"""
import glob, os, base64
from playwright.sync_api import sync_playwright
def b64(path): return 'data:font/woff2;base64,'+base64.b64encode(open(glob.glob(path)[0],'rb').read()).decode()
FONT_P=b64('assets/fonts/poppins-latin-700.woff2'); FONT_C=b64('assets/fonts/cairo-arabic-var.woff2')
def page(lang):
    ar=lang=='ar'
    label='الفيلم التعريفي' if ar else 'BRAND FILM'
    l1,l2=('علامتك. حضورك الرقمي.','شريك واحد.') if ar else ('Your Brand.<br>Your Digital Presence.','One Partner.')
    return f'''<html lang="{lang}" dir="{'rtl' if ar else 'ltr'}"><head><meta charset="utf-8"><style>
@font-face{{font-family:P;src:url("{FONT_P}");font-weight:700}}
@font-face{{font-family:C;src:url("{FONT_C}");font-weight:200 900}}
*{{box-sizing:border-box;margin:0}}
body{{width:1280px;height:720px;background:#141414;position:relative;overflow:hidden;font-family:{'C' if ar else 'P'},sans-serif}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:80px 80px;background-position:center}}
.glow{{position:absolute;inset:0;background:radial-gradient(circle at {'27%' if ar else '73%'} 46%,rgba(244,209,63,.16),transparent 46%)}}
.sym{{position:absolute;top:30px;{'left' if ar else 'right'}:110px;width:560px;height:560px}}
.sym i{{position:absolute;border-radius:50%;inset:0}}
.d{{border:2.5px dashed rgba(244,209,63,.5)}} .s{{inset:62px!important;border:2px solid rgba(255,255,255,.1)}}
.x{{position:absolute;inset:0;display:grid;place-items:center;font:700 330px/1 P;color:#F4D13F;padding-bottom:20px}}
.txt{{position:absolute;top:0;bottom:90px;{"right" if ar else "left"}:96px;width:{620 if ar else 560}px;display:flex;flex-direction:column;justify-content:center;gap:0;text-align:{'right' if ar else 'left'}}}
.lab{{color:#F4D13F;font-weight:{600 if ar else 700};font-size:{30 if ar else 22}px;letter-spacing:{0 if ar else 5}px;padding-bottom:16px;border-bottom:4px solid #F4D13F;align-self:{'flex-start' if not ar else 'flex-start'};width:fit-content;margin-bottom:46px}}
h1{{white-space:nowrap;font-weight:{800 if ar else 700};font-size:{50 if ar else 46}px;line-height:{1.35 if ar else 1.22};color:#fff}}
h1 span{{color:#F4D13F;display:block}}
.wm{{margin-top:54px;font:700 34px/1 P;letter-spacing:1px;color:#fff;direction:ltr;text-align:{'right' if ar else 'left'}}}
.wm b{{color:#F4D13F}}
</style></head><body><div class="grid"></div><div class="glow"></div>
<div class="sym"><i class="d"></i><i class="s"></i><div class="x">X</div></div>
<div class="txt"><div class="lab">{label}</div><h1>{l1}<span>{l2}</span></h1><div class="wm">PI<b>X</b>ORA</div></div></body></html>'''
with sync_playwright() as p:
    b=p.chromium.launch(); 
    for lang in ('ar','en'):
        pg=b.new_page(viewport={'width':1280,'height':720},device_scale_factor=1.5)
        pg.set_content(page(lang)); pg.wait_for_timeout(600)
        pg.screenshot(path=f'/tmp/poster-{lang}.png')
    b.close()
from PIL import Image
for lang in ('ar','en'):
    Image.open(f'/tmp/poster-{lang}.png').convert('RGB').save(f'assets/film/poster-{lang}.webp','WEBP',quality=86,method=6); print('wrote poster',lang)
