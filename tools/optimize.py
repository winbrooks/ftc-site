import os,json,subprocess,glob,tempfile
R=os.path.expanduser('~/ftc-site'); out=[]
log=json.load(open(R+'/tools/download-log.json'))
tmp=tempfile.mkdtemp()
def dims(p):
    o=subprocess.run(['sips','-g','pixelWidth','-g','pixelHeight',p],capture_output=True,text=True).stdout.split()
    return int(o[o.index('pixelWidth:')+1]),int(o[o.index('pixelHeight:')+1])
mapping={}; fails=[]
for e in log:
    src=f"{R}/originals/{e['slug']}/{e['file']}"; base=os.path.splitext(e['file'])[0]; d=f"{R}/assets/img/{e['slug']}"; os.makedirs(d,exist_ok=True)
    try:
        w,h=dims(src); rec={'old':e['old'],'orig_dims':[w,h],'orig_bytes':os.path.getsize(src)}
        if e['file'].startswith('favicon'): continue
        sizes=[('',2000),('-800',800)]
        if e['file']=='logo.png': sizes=[('',720),('-360',360)]
        for suf,mx in sizes:
            t=f"{tmp}/{e['slug']}-{base}{suf}.jpg"
            args=['sips','-s','format','jpeg','-s','formatOptions','82']
            if max(w,h)>mx: args+=['--resampleHeightWidthMax',str(mx)]
            subprocess.run(args+[src,'--out',t],check=True,capture_output=True)
            if e['file']!='logo.png':
                jm=1400 if suf=='' else 800
                a2=['sips','-s','format','jpeg','-s','formatOptions','74']+(['--resampleHeightWidthMax',str(jm)] if max(w,h)>jm else [])
                subprocess.run(a2+[src,'--out',f"{d}/{base}{suf}.jpg"],check=True,capture_output=True)
            subprocess.run(['cwebp','-q','80','-m','5','-quiet',t,'-o',f"{d}/{base}{suf}.webp"],check=True)
        if e['file']=='logo.png':
            for suf,mx in [('',720),('-360',360)]:  # keep PNG for transparency
                subprocess.run(['sips','--resampleWidth',str(mx),src,'--out',f"{d}/logo{suf}.png"],check=True,capture_output=True)
        rec['new']=f"assets/img/{e['slug']}/{base}"
        mapping[e['old']]=rec
    except Exception as ex: fails.append((e['file'],str(ex)))
json.dump(mapping,open(R+'/tools/image-map.json','w'),indent=1)
print('mapped',len(mapping),'fails',fails)
