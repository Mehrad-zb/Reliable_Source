from playwright.sync_api import sync_playwright
from PIL import Image
B='http://127.0.0.1:8765'
pages=['/','/services/','/services/drain-snaking-repairs/','/services/emergency-plumber/','/services/custom-home-plumbing/','/plumber-etobicoke/','/about-us/','/certifications/','/contact/','/estimate/','/blogs/','/toronto-basement-flooding-subsidy-2026/','/404.html']
def full(pg,path,name,w):
    pg.goto(B+path); pg.wait_for_timeout(700)
    # reveal everything for a full-page capture
    pg.evaluate("document.querySelectorAll('.rv,[data-split],.rule').forEach(e=>e.classList.add('in'))")
    h=pg.evaluate("document.documentElement.scrollHeight")
    pg.wait_for_timeout(900)
    pg.screenshot(path=f'/home/claude/shots/{name}.png',full_page=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for tag,(w,h) in {'m':(390,800),'d':(1360,768)}.items():
        pg=b.new_page(viewport={'width':w,'height':h}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: errs.append('console:'+m.text) if m.type=='error' and 'fonts.g' not in m.text and 'ERR_' not in m.text else None)
        for path in pages:
            pg.goto(B+path); pg.wait_for_timeout(500)
            ov=pg.evaluate("(()=>{const W=innerWidth;const bad=[...document.querySelectorAll('main *,header *,footer *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.right>W+2&&!e.closest('.stage')&&!e.closest('.sub')&&getComputedStyle(e).position!=='fixed'}).slice(0,3).map(e=>e.tagName+'.'+e.className+':'+Math.round(e.getBoundingClientRect().right));return [document.documentElement.scrollWidth,W,bad]})()")
            flag='' if ov[0]<=ov[1]+1 and not ov[2] else '  <-- OVERFLOW'
            print(tag,path,ov[0],ov[1],ov[2],flag)
        print(tag,'errors',errs[:6])
        if tag=='m':
            for path,name in [('/services/drain-snaking-repairs/','m-service'),('/toronto-basement-flooding-subsidy-2026/','m-post'),('/blogs/','m-blog'),('/contact/','m-contact'),('/plumber-etobicoke/','m-loc')]:
                full(pg,path,name,w)
            # estimator flow
            pg.goto(B+'/estimate/'); pg.wait_for_timeout(800)
            pg.click('#est-services label:nth-child(1)'); pg.click('#next-0'); pg.wait_for_timeout(300)
            pg.click('#est-details label:nth-child(5)'); pg.click('#est-details .opt.check'); pg.click('#next-1'); pg.wait_for_timeout(300)
            pg.click('input[name=timing][value=after]',force=True); pg.click('#first-time',force=True)
            print('estimate:',pg.inner_text('#sum-range').replace('\n',' | '), '||', pg.inner_text('#sum-lines').replace('\n',' / '))
            pg.evaluate("document.querySelectorAll('.rv,[data-split]').forEach(e=>e.classList.add('in'))")
            pg.screenshot(path='/home/claude/shots/m-est.png',full_page=True)
            pg.click('.est-panel.on [data-go="3"]'); pg.wait_for_timeout(200)
            pg.fill('#f-name','Test Person'); pg.fill('#f-phone','416-555-0100'); pg.wait_for_timeout(2600)
            pg.click('.est-panel.on button[type=submit]'); pg.wait_for_timeout(900)
            print('submit msg:',pg.inner_text('.est-panel.on .msg'))
        else:
            for path,name in [('/services/drain-snaking-repairs/','d-service'),('/estimate/?service=rough','d-est'),('/blogs/','d-blog'),('/toronto-basement-flooding-subsidy-2026/','d-post'),('/about-us/','d-about')]:
                full(pg,path,name,w)
            pg.goto(B+'/'); pg.wait_for_timeout(600)
            pg.evaluate("document.querySelector('.slider').scrollIntoView({block:'center'})"); pg.wait_for_timeout(5200)
            print('slider:',pg.evaluate("[document.querySelector('.slider .count').textContent, document.querySelectorAll('.slider .slide').length, [...document.querySelectorAll('.slider .slide')].findIndex(s=>s.classList.contains('on'))]"))
            pg.screenshot(path='/home/claude/shots/d-slider.png')
            pg.hover('nav.main li:first-child'); pg.wait_for_timeout(300); 
    b.close()
import glob
for f in glob.glob('/home/claude/shots/m-*.png')+glob.glob('/home/claude/shots/d-*.png'):
    im=Image.open(f); w,h=im.size
    if h>6000: im=im.crop((0,0,w,6000)); h=6000
    # split tall captures into side-by-side columns
    n=max(1,-(-h//2000)); cols=[im.crop((0,i*2000,w,min(h,(i+1)*2000))) for i in range(n)]
    S=Image.new('RGB',(w*n+10*(n-1),2000),'white')
    for i,c in enumerate(cols): S.paste(c,(i*(w+10),0))
    sc=min(1,1900/S.size[0]); S=S.resize((int(S.size[0]*sc),int(S.size[1]*sc))); S.save(f.replace('.png','-sheet.png'))
