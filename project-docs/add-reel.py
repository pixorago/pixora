#!/usr/bin/env python3
"""Add a vertical service reel to its service page, in the Pixora film-poster identity.

Usage (repo root):  python3 project-docs/add-reel.py <service> <reel.mp4>
  <service> = branding | websites | social | marketing | integrated

What it does (the reel's own pixels are never cropped, stretched or re-animated):
  1. compresses the vertical reel to 720x1280 H.264 (assets/reels/<service>.mp4)
  2. renders the cover, Arabic + English, in the same identity as the brand-film poster
     (assets/reels/<service>-poster-ar.webp / -en.webp)
  3. inserts a section after the page lead-in: phone-shaped frame on mobile, and on desktop the
     same vertical video centred on a 16:9 branded stage (CSS only, no second video file)
Re-running replaces the previous reel. Needs ffmpeg + playwright + pillow.
"""
import sys, os, re, glob, base64, subprocess
from playwright.sync_api import sync_playwright
from PIL import Image
SERV={ # label EN/AR, headline EN (2 lines), headline AR (2 lines)
 'branding':('Branding & Design','الهوية والتصميم',('Every brand','starts with a dot.'),('كل علامة','تبدأ بنقطة.')),
 'websites':('Websites','المواقع الإلكترونية',('From a line of code','to a site that works.'),('من سطر كود','إلى موقع يعمل.')),
 'social':('Social Media Management','إدارة وسائل التواصل',('A constant presence,','connected to your audience.'),('حضور مستمر','ومتّصل بجمهورك.')),
 'marketing':('Digital Marketing & Ads','التسويق الرقمي والإعلانات',('The right audience.','At the right moment.'),('الجمهور الصحيح.','في اللحظة الصحيحة.')),
 'integrated':('One Digital Partner','شريك رقمي واحد',('Everything your business needs.','Connected in one system.'),('كل ما يحتاجه عملك.','متصل في نظام واحد.')),
}
if len(sys.argv)<3 or sys.argv[1] not in SERV: sys.exit(__doc__)
slug,src=sys.argv[1],sys.argv[2]; lab_en,lab_ar,h_en,h_ar=SERV[slug]
os.makedirs('assets/reels',exist_ok=True)
# 1) video
subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-vf','scale=720:1280:force_original_aspect_ratio=decrease:flags=lanczos,pad=720:1280:(ow-iw)/2:(oh-ih)/2:color=0x141414,format=yuv420p',
  '-c:v','libx264','-preset','slow','-crf','26','-profile:v','main','-movflags','+faststart','-c:a','aac','-b:a','96k',f'assets/reels/{slug}.mp4'],check=True)
# 2) covers
def b64(p): return 'data:font/woff2;base64,'+base64.b64encode(open(glob.glob(p)[0],'rb').read()).decode()
FP=b64('assets/fonts/poppins-latin-700.woff2'); FC=b64('assets/fonts/cairo-arabic-var.woff2')
def cover(lang):
    ar=lang=='ar'; lab=(lab_ar if ar else lab_en.upper()); l1,l2=(h_ar if ar else h_en); fam='C' if ar else 'P'
    return f'''<html lang="{lang}"><head><meta charset="utf-8"><style>
@font-face{{font-family:P;src:url("{FP}");font-weight:700}}@font-face{{font-family:C;src:url("{FC}");font-weight:200 900}}
*{{box-sizing:border-box;margin:0}}body{{width:720px;height:1280px;background:#141414;position:relative;overflow:hidden;font-family:{fam},sans-serif;text-align:center}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:53px 53px;background-position:center}}
.glow{{position:absolute;inset:0;background:radial-gradient(circle at 50% 41%,rgba(244,209,63,.16),transparent 50%)}}
.lab{{position:absolute;top:226px;left:0;right:0;color:#F4D13F;font-weight:{600 if ar else 700};font-size:{27 if ar else 19}px;letter-spacing:{0 if ar else 4}px}}
.bar{{position:absolute;top:276px;left:330px;width:60px;height:3px;background:#F4D13F}}
.ring{{position:absolute;left:140px;top:307px;width:440px;height:440px;border-radius:50%;border:2.5px dashed rgba(244,209,63,.5)}}
.ring2{{position:absolute;left:193px;top:360px;width:333px;height:333px;border-radius:50%;border:2px solid rgba(255,255,255,.1)}}
.x{{position:absolute;left:0;right:0;top:307px;height:440px;display:grid;place-items:center;font:700 375px/1 P;color:#F4D13F;padding-bottom:28px}}
.l1,.l2{{position:absolute;left:50%;transform:translateX(-50%);width:max-content;white-space:nowrap;font-weight:{800 if ar else 700}}}.l1{{top:{775 if ar else 780}px;color:#fff}}.l2{{top:{855 if ar else 850}px;color:#F4D13F}}
.wm{{position:absolute;top:995px;left:0;right:0;font:700 40px/1 P;letter-spacing:1px;color:#fff}}.wm b{{color:#F4D13F}}
</style></head><body><div class="grid"></div><div class="glow"></div><div class="lab">{lab}</div><div class="bar"></div>
<div class="ring"></div><div class="ring2"></div><div class="x">X</div>
<div class="l1" id="a">{l1}</div><div class="l2" id="b">{l2}</div><div class="wm">PI<b>X</b>ORA</div>
<script>for(const id of ['a','b']){{const e=document.getElementById(id);let s={54 if ar else 46};e.style.fontSize=s+'px';e.style.lineHeight='1.3';while(e.getBoundingClientRect().width>640&&s>24){{s-=1;e.style.fontSize=s+'px'}}}}</script></body></html>'''
with sync_playwright() as p:
    b=p.chromium.launch()
    for lang in ('ar','en'):
        pg=b.new_page(viewport={'width':720,'height':1280}); pg.set_content(cover(lang)); pg.wait_for_timeout(500)
        pg.screenshot(path=f'/tmp/_cover-{lang}.png')
        Image.open(f'/tmp/_cover-{lang}.png').convert('RGB').save(f'assets/reels/{slug}-poster-{lang}.webp','WEBP',quality=86,method=6)
    b.close()
# 3) page section
def sp(en,ar): return f'<span data-lang-copy="en">{en}</span><span data-lang-copy="ar" lang="ar">{ar}</span>'
def vid(lang,label):
    return f'<div data-lang-copy="{lang}"{" lang=\"ar\"" if lang=="ar" else ""}><video class="c-reel__video" controls preload="none" playsinline width="720" height="1280" poster="/assets/reels/{slug}-poster-{lang}.webp" aria-label="{label}"><source src="/assets/reels/{slug}.mp4" type="video/mp4" /></video></div>'
SECTION=f'''<section class="l-section l-section--tight c-reel" aria-labelledby="reel-title">
      <div class="l-container">
        <div class="c-reel__head">
          <p class="t-label c-detail__eyebrow">{sp("Reel","ريل")}</p>
          <h2 class="c-svc__h2" id="reel-title">{sp("See it in motion.","شاهدها في حركة.")}</h2>
        </div>
        <figure class="c-reel__stage"><div class="c-reel__phone">
          {vid("en",lab_en.replace("&","&amp;")+" reel")}
          {vid("ar",lab_ar+" — ريل")}
        </div></figure>
      </div>
    </section>'''
page=f'services/{slug}.html'; s=open(page,encoding='utf-8').read()
s=re.sub(r'\n?[ \t]*<section class="l-section l-section--tight c-reel".*?</section>\n?','\n',s,flags=re.S)
i=s.index('c-svc__lead-in'); e=s.index('</section>',i)+len('</section>')
s=s[:e]+'\n\n    '+SECTION+s[e:]
open(page,'w',encoding='utf-8').write(s); print('reel added to',page,'|',os.path.getsize(f'assets/reels/{slug}.mp4')//1024,'KB')
