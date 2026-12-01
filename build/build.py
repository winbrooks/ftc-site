#!/usr/bin/env python3
"""FTC archive builder. Standard library only.
Reads products.json, raw/pages.json, build/image-map.json; writes static HTML into the repo root.
Run: python3 build/build.py"""
import json,os,re,html,datetime,shutil
from html.parser import HTMLParser
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE='https://fearthecowboyusa.com'; NAME='Fear the Cowboy'
EMAIL='edwin.d.brooks@gmail.com'; IG='https://www.instagram.com/fear.the.cowboy/'
DESC='Fear The Cowboy: an ultra-limited, ultra-premium Los Angeles label of Acapulco shirts. An archive of every style and collection.'
TODAY=datetime.date.today().isoformat(); E=html.escape
products={p['handle']:p for p in json.load(open(R+'/products.json'))['products']}
ORDER='aloha sugar-cookie creamsicle sunset blockchain riviera jazz-cabbage lyman-zerga cactus big-picnic retro-kiwi death-toll king-me the-original lounge-lizard bacon-pinwheel big-shrimpin'.split()
assert set(ORDER)==set(products)
pj={p['handle']:p for p in json.load(open(R+'/build/pages.json'))['pages']}
imap=json.load(open(R+'/build/image-map.json'))
log=json.load(open(R+'/tools/download-log.json'))
by_file={(e['slug'],e['file']):e for e in log}
NAV=[('Archive','collections/all/'),('About','pages/about-us/'),('Story','pages/about/'),('Contact','pages/contact/'),('Lookbook','pages/lookbook-page/'),('Film','pages/film/'),None,('Sizing','pages/sizing/')]
warnings=[]
def img_rec(slug,n,ext='.jpg'):
    for e in log:
        if e['slug']==slug and e['file'].startswith(f'{n:02d}.'): return imap[e['old']]
    raise KeyError((slug,n))
def pic(rec,alt,root,sizes,eager=False,thumb=False,cls=''):
    b=rec['new']; w,h=rec['orig_dims']; s='-800' if thumb else ''
    ow,oh=(800,round(800*h/w)) if thumb else (min(w,1400),round(min(w,1400)*h/w))
    if h>w and not thumb: ow,oh=round(1400*w/h) if h>1400 else w,min(h,1400)
    load='eager" fetchpriority="high' if eager else 'lazy'
    wp=f'{root}{b}{s}.webp'; jp=f'{root}{b}{s}.jpg'
    return (f'<picture><source type="image/webp" srcset="{wp}"><img{cls and f" class=\"{cls}\""} src="{jp}" width="{ow}" height="{oh}" '
            f'alt="{E(alt,True)}" loading="{load}" decoding="async"></picture>')
def clean_body(body):
    body=re.sub(r'<img[^>]*>','',body)                      # page images are re-added explicitly
    body=re.sub(r'<p[^>]*>(?:\s|&nbsp;|\xa0|<br\s*/?>)*</p>','',body)
    body=re.sub(r'\sstyle="[^"]*"','',body)
    body=re.sub(r'\s(width|height|target|rel)="[^"]*"','',body)
    body=re.sub(r'<span[^>]*>|</span>','',body)
    body=re.sub(r'<p><em>\s*Site designed by.*?</em></p>','',body,flags=re.S)
    body=re.sub(r'<p>\s*FTC is exclusively available through this web store\.\s*</p>','',body)
    return body.strip()
def shell(root,title,desc,body,slug_path,og_img,cls='',current=''):
    nav=''
    for it in NAV:
        if it is None: nav+='<li class="gap" role="presentation"></li>'; continue
        lab,href=it; cur=' aria-current="page"' if href==current else ''
        nav+=f'<li><a href="{root}{href}"{cur}>{lab}</a></li>'
    nav+=f'<li class="gap" role="presentation"></li><li><a class="ig" href="{IG}" target="_blank" rel="noopener">Instagram</a></li>'
    url=f'{SITE}/{slug_path}'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc,True)}">
<link rel="canonical" href="{url}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title,True)}">
<meta property="og:description" content="{E(desc,True)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title,True)}">
<meta name="twitter:description" content="{E(desc,True)}">
<meta name="twitter:image" content="{SITE}/{og_img}">
<link rel="icon" href="{root}assets/img/favicon.png">
<link rel="stylesheet" href="{root}assets/css/site.css">
</head>
<body class="{cls}">
<header class="site-header">
<a class="logo" href="{root}"><picture><source type="image/webp" srcset="{root}assets/img/site/logo.webp 720w, {root}assets/img/site/logo-360.webp 360w" sizes="400px"><img src="{root}assets/img/site/logo.png" width="720" height="309" alt="Fear the Cowboy NY-LA"></picture></a>
</header>
<div class="layout">
<nav class="side" aria-label="Main">
<button class="nav-toggle" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span><span class="sr">Menu</span></button>
<ul id="site-nav">{nav}</ul>
</nav>
<main>
{body}
</main>
</div>
<script src="{root}assets/js/site.js" defer></script>
</body>
</html>
'''
def write(path,content):
    full=os.path.join(R,path); os.makedirs(os.path.dirname(full) or R,exist_ok=True); open(full,'w').write(content)
def grid():
    items=''
    for h in ORDER:
        p=products[h]; r=img_rec(h,1)
        items+=f'<li><a href="products/{h}/">{pic(r,p["title"],"",None,thumb=True)}<span class="cap">{E(p["title"])}</span></a></li>\n'
    return items
urls=[]  # (loc, priority)
# archive grid pages (home + /collections/all)
for slug,root,cur in [('','','collections/all/'),('collections/all/','../../','collections/all/')]:
    gi=grid().replace('href="products/',f'href="{root}products/').replace('src="assets',f'src="{root}assets').replace('srcset="assets',f'srcset="{root}assets')
    body=f'<h1 class="sr">Archive</h1><ul class="grid">\n{gi}</ul>'
    write(slug+'index.html',shell(root,f'{NAME} – Archive',DESC,body,slug,img_rec('aloha',1)['new']+'.jpg',cls='page-grid',current=cur))
    urls.append((slug,'1.0' if not slug else '0.8'))
# products
for h in ORDER:
    p=products[h]; root='../../'
    imgs=''.join(f'<li>{pic(img_rec(h,i+1),f"{p["title"]} – image {i+1}",root,None,eager=(i==0))}</li>' for i in range(len(p['images'])))
    text=clean_body(p['body_html'])
    desc=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',p['body_html']))).strip()[:200]
    body=f'<article class="product"><ul class="pimgs">{imgs}</ul><div class="ptext"><h1>{E(p["title"])}</h1><div class="rte">{text}</div></div></article>'
    write(f'products/{h}/index.html',shell(root,f'{p["title"]} – {NAME}',desc,body,f'products/{h}/',img_rec(h,1)['new']+'.jpg',cls='page-product',current='collections/all/'))
    urls.append((f'products/{h}/','0.6'))
# content pages
def page(slug,title,body,cls,desc,og='assets/img/lookbook/01.jpg'):
    root='../../'; write(f'pages/{slug}/index.html',shell(root,f'{title} – {NAME}',desc,body,f'pages/{slug}/',og,cls=cls,current=f'pages/{slug}/'))
    urls.append((f'pages/{slug}/','0.7'))
lb=imap_lookup=None
def lbimg(n,alt): 
    for e in log:
        if e['slug']=='lookbook' and e['file'].startswith(f'{n:02d}.'): return pic(imap[e['old']],alt,'../../',None,thumb=False)
about_us=clean_body(pj['about-us']['body_html'])
j11=[e for e in log if e['slug']=='lookbook' and e['old'].split('/')[-1].startswith('j11.jpg')][0]
about_us+=f'<p class="center">{pic(imap[j11["old"]],"Fear The Cowboy",chr(46)+chr(46)+"/"+chr(46)+chr(46)+"/",None)}</p>'
page('about-us','About',f'<div class="text"><h1 class="sr">About</h1>{about_us}</div>','page-text',DESC)
page('about','Story',f'<div class="text"><h1 class="sr">Story</h1>{clean_body(pj["about"]["body_html"])}</div>','page-text','Fear The Cowboy is a brand born of scarcity. It started with a twist of fate and an Acapulco shirt.')
page('contact','Contact',f'<div class="text"><h1 class="sr">Contact</h1><p>For all questions and enquiries please email us at <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></div>','page-text','Contact Fear The Cowboy by email.')
page('sizing','Sizing',f'<div class="text sizing"><h1 class="sr">Sizing</h1>{clean_body(pj["sizing"]["body_html"])}</div>','page-text','Fear The Cowboy sizing notes and size charts for short and long sleeve Acapulco shirts.')
lbn=sum(1 for e in log if e['slug']=='lookbook')
page('lookbook-page','Lookbook','<h1 class="sr">Lookbook</h1><ul class="look">'+''.join(f'<li>{lbimg(n,f"Lookbook {n}")}</li>' for n in range(1,lbn+1))+'</ul>','page-look','Fear The Cowboy lookbook.')
film=''.join(f'<div class="video"><iframe src="https://player.vimeo.com/video/{v}?title=0&amp;byline=0&amp;portrait=0" title="{t}" loading="lazy" allow="fullscreen; picture-in-picture" allowfullscreen></iframe></div>' for v,t in [('396835652','Riviera – SS/20'),('348916859','Wanderers – SS/20')])
page('film','Film',f'<h1 class="sr">Film</h1><div class="films">{film}</div>','page-film','Fear The Cowboy films: Riviera and Wanderers, SS/20.')
# 404
root_js='<script>document.write(\'<base href="\'+(location.hostname.indexOf("github.io")>-1?"/ftc-site/":"/")+\'">\')</script>'
nf=shell('','Page not found – '+NAME,'Page not found.','<div class="text"><h1>Page not found</h1><p><a href="./">Back to the archive</a></p></div>','404.html','assets/img/aloha/01.jpg',cls='page-text')
nf=nf.replace('<meta charset="utf-8">','<meta charset="utf-8">\n'+root_js,1).replace('<link rel="canonical" href="'+SITE+'/404.html">','<meta name="robots" content="noindex">')
write('404.html',nf)
# sitemap, robots
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{SITE}/{u}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n' for u,pr in urls)+'</urlset>\n')
write('robots.txt',f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
open(R+'/.nojekyll','w').close()
print(len(urls),'urls;',len(warnings),'warnings'); [print(w) for w in warnings]
