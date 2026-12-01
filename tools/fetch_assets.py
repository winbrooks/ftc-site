import json,re,os,sys,urllib.request,hashlib
from concurrent.futures import ThreadPoolExecutor
R=os.path.expanduser('~/ftc-site'); UA={'User-Agent':'Mozilla/5.0'}
jobs=[]  # (old_url, slug, local filename)
for p in json.load(open(R+'/products.json'))['products']:
    for n,i in enumerate(p['images'],1):
        ext=os.path.splitext(i['src'].split('?')[0])[1].lower() or '.jpg'
        jobs.append((i['src'],p['handle'],f"{n:02d}{ext}"))
lb=re.search(r'<main.*?</main>',open(R+'/raw/lookbook-page.html').read(),re.S).group(0)
seen=[]
for f in re.findall(r'cdn/shop/files/([^"?\s]+)(\?v=\d+)?',lb):
    if f[0] not in seen: seen.append(f[0])
for n,f in enumerate(seen,1):
    jobs.append((f"https://fearthecowboyusa.com/cdn/shop/files/{f}",'lookbook',f"{n:02d}{os.path.splitext(f)[1].lower()}"))
jobs.append(("https://fearthecowboyusa.com/cdn/shop/files/New_Logo.png?v=1614917041",'site','logo.png'))
jobs.append(("https://fearthecowboyusa.com/cdn/shop/files/Browser_Icon_32x32.jpg?v=1614917041",'site','favicon-live.jpg'))
def go(j):
    url,slug,name=j; d=f"{R}/originals/{slug}"; os.makedirs(d,exist_ok=True); path=f"{d}/{name}"
    if os.path.exists(path) and os.path.getsize(path)>0: return (j,'cached',os.path.getsize(path))
    for a in range(3):
        try:
            u=url if url.startswith('http') else 'https:'+url
            data=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
            open(path,'wb').write(data); return (j,'ok',len(data))
        except Exception as e: err=str(e)
    return (j,'FAIL '+err,0)
with ThreadPoolExecutor(6) as ex: res=list(ex.map(go,jobs))
json.dump([{'old':j[0],'slug':j[1],'file':j[2],'status':s,'bytes':b} for j,s,b in res],open(R+'/tools/download-log.json','w'),indent=1)
print(len(res),'jobs;',sum(1 for r in res if r[1].startswith('FAIL')),'failed;',sum(r[2] for r in res)/1e6,'MB')
