#!/usr/bin/env python3
"""Build the GitHub Pages preview into ./docs from the production files in the repo root.

Usage (from the repo root):   python3 project-docs/make-preview.py /pixora https://pixorago.github.io
  1st argument: URL path GitHub Pages serves the repo under (/<repo-name>).
  2nd argument (optional): the Pages origin. When given, canonical / og:url / og:image /
  twitter:image / JSON-LD are pointed at the preview, so a shared preview link shows its image.

Why: the production site uses root paths (/assets/...). Under github.io/<org>/<repo>/ those
break, so this copies the site and prefixes every root path. Production files are never touched.
Left out on purpose: PHP, admin, CMS, .htaccess, internal docs (Pages cannot run them and the
repo is public). Every page gets noindex so the preview never competes with the real site.
Then in GitHub: Settings > Pages > Deploy from a branch > main > /docs.
"""
import os, re, shutil, sys
prefix=sys.argv[1].rstrip('/') if len(sys.argv)>1 else '/pixora'
origin=sys.argv[2].rstrip('/') if len(sys.argv)>2 else ''
if not prefix.startswith('/'): prefix='/'+prefix
SKIP_DIRS={'docs','project-docs','admin','_lib','_leads','cms','.git'}
SKIP_FILES={'.htaccess','.gitignore','.gitattributes','README.md','lead.php','robots.txt','sitemap.xml'}
out='docs'
if os.path.isdir(out): shutil.rmtree(out)
def fix_url(u):
    if not u.startswith('/') or u.startswith('//'): return u
    # /work is both work.html and the work/ folder: point at the file so Pages never guesses
    if re.match(r'^/work(?=$|[?#])',u): u='/work.html'+u[len('/work'):]
    return prefix+u
ATTR=re.compile(r'\b(href|src|poster|action|data-film-[a-z0-9]+)="(/[^"]*)"')
SRCSET=re.compile(r'\b((?:image)?srcset)="([^"]*)"')
def fix_html(s):
    if origin:
        m=re.search(r'<link rel="canonical" href="(https?://[^/"]+)',s)
        if m: s=s.replace(m.group(1),origin+prefix)
    s=ATTR.sub(lambda m:f'{m.group(1)}="{fix_url(m.group(2))}"',s)
    s=SRCSET.sub(lambda m:m.group(1)+'="'+', '.join(' '.join([fix_url(p.split()[0])]+p.split()[1:]) for p in m.group(2).split(','))+'"',s)
    if 'name="robots"' not in s:
        s=s.replace('<head>','<head>\n    <meta name="robots" content="noindex, nofollow" />',1)
    return s
def fix_css(s): return s.replace('url(/','url('+prefix+'/')
def fix_js(s):
    s=re.sub(r"(href: ')(/[a-z][^']*)'",lambda m:m.group(1)+fix_url(m.group(2))+"'",s)
    return s.replace("const HOME = document.getElementById('home') ? '' : '/';",f"const HOME = document.getElementById('home') ? '' : '{prefix}/';")
n=0
for root,dirs,files in os.walk('.'):
    dirs[:]=[d for d in dirs if not (root=='.' and d in SKIP_DIRS)]
    for f in files:
        src=os.path.join(root,f); rel=os.path.relpath(src,'.')
        if f in SKIP_FILES: continue
        dst=os.path.join(out,rel); os.makedirs(os.path.dirname(dst),exist_ok=True)
        if f.endswith('.html'): open(dst,'w',encoding='utf-8').write(fix_html(open(src,encoding='utf-8').read()))
        elif f.endswith('.css'): open(dst,'w',encoding='utf-8').write(fix_css(open(src,encoding='utf-8').read()))
        elif f.endswith('.js') and 'site.' in f: open(dst,'w',encoding='utf-8').write(fix_js(open(src,encoding='utf-8').read()))
        else: shutil.copy2(src,dst)
        n+=1
open(os.path.join(out,'.nojekyll'),'w').write('')
open(os.path.join(out,'robots.txt'),'w').write('User-agent: *\nDisallow: /\n')
print(f'preview built in ./docs ({n} files) with prefix {prefix}')
