"""Generate theme-aware profile cards. Run with Python 3.11+ from repo root."""
from pathlib import Path
from collections import Counter
from datetime import date
from html import escape
import json, re, sys, urllib.request
import xml.etree.ElementTree as ET

def box(x,y,w,h,color='red',delay=None,r=2):
    attr = f' class="pop" style="animation-delay:{delay:.2f}s"' if delay != None else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"{attr}/>'

def label(x,y,s,size=18,color='ink',anchor='start',weight=400):
    return f'<text x="{x}" y="{y}" font-weight="{weight}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(str(s))}</text>'

def heading(name,cmd='',x=28):
    return box(x,25,12,12)+label(x+23,38,name,22,'ink','start',700)+label(x+44+len(name)*13,37,cmd,16,'muted')

def save(name,w,h,body):
    for mode,colors in [('dark','090809 292326 fff5f5 bcaeb2 ff443b 251518 7e191c'),('light','fffafa e7d7d7 261416 72595a c91e23 f4e6e6 e99492')]:
        svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="ui-monospace,DejaVu Sans Mono,monospace">
<style>@keyframes build{{0%,4%{{opacity:.06}}18%,90%{{opacity:1}}100%{{opacity:.06}}}}
@media (prefers-reduced-motion:no-preference){{.pop{{animation:build 10s infinite backwards}}}}</style>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="bg" stroke="edge" stroke-width="2"/>
{body}</svg>'''
        for key,c in zip('bg edge ink muted red dim mid'.split(), colors.split()):
            svg=svg.replace(f'="{key}"',f'="#{c}"')
        ET.fromstring(svg)
        Path(f'assets/{name}-{mode}.svg').write_text(svg)

def static():
    body=''
    for y,row in enumerate(Path('portrait.txt').read_text().splitlines()):
        for x,d in enumerate(row):
            if d!='0':
                body+=box(20+x*5,20+y*5,4.4,4.4,['bg','dim','mid','#b32324','#e9322b','#ff5944','#ffa08b'][int(d)],(x*37+y*17)%101/90,1)
    glyphs=['0f 10 10 0e 01 01 1e','11 11 11 11 11 11 0e','1e 11 11 1e 14 12 11','0e 11 11 1f 11 11 11','07 02 02 02 02 12 0c','1f 04 04 04 04 04 1f','1f 04 04 04 04 04 04']
    for i,g in enumerate(glyphs):
        for y,row in enumerate(g.split()):
            for x in range(5):
                if int(row,16)&(16>>x):
                    body+=box(305+(6*i+x)*16,49+y*16,14,14,'red',i*.14+(x*y%7)*.08)
    body+=label(305,204,'Full-stack developer · AI tools and browser extensions',18)
    body+=box(306,229,9,9)+label(328,239,'Surajit Das  /  @rickhub0  /  India',17,'muted')
    save('intro',1000,280,body)
    body=heading('stack','ls ~/stack | wc -l   8')
    for i,title in enumerate('JavaScript TypeScript React NodeJS Python Rust Git VSCode'.split()):
        x=80+i*120
        icon=Path('icons/'+title.lower()+'.svg').read_text()
        icon=re.sub(r'(id="|#(?=[a-d]\))|href="#)([a-d])(?=["\)])',rf'\g<1>icon{i}\2',icon)
        if title=='Rust': icon=icon.replace('<svg ','<svg fill="#cd9280" ')
        body+=f'<g class="pop" style="animation-delay:{i*.12}s">'+icon.replace('<svg ',f'<svg x="{x-23}" y="73" width="46" height="46" ',1)+label(x,151,title,16,'ink','middle')+'</g>'
    save('stack',1000,180,body)
    body=heading('about','git log --graph')
    body+=box(39,79,3,160,'mid')
    for i,(date_text,desc) in enumerate([
        ('HEAD → main','I build web apps and browser extensions in India.'),
        ('31 May 2026','Clickors Element Hider lets you hide parts of a page.'),
        ('12 Apr 2026','Clickors VPN puts proxy controls in the browser.'),
        ('10 Apr 2026','ReelSaver Pro saves videos from a link.'),
        ('07 Apr 2026','Benglishify translates Bengali typed in Latin letters.'),
        ('14 Jan 2023','Joined GitHub as @rickhub0.')]):
        y=79+i*32
        body+=f'<g class="pop" style="animation-delay:{i*.18}s">'+box(33,y-8,15,15)
        if i==0: body+=box(36,y-5,9,9,'bg')
        body+=label(68,y+5,date_text,18,'red' if not i else 'muted')+label(242,y+5,desc,19)+'</g>'
    save('about',1000,273,body)
    save('projects',1000,62,heading('projects','~/selected'))
    for key,title,line1,line2,tags in [
        ('benglishify','Benglishify','Speak or type in Benglish. Get a','natural English translation.','TypeScript   React   Web Speech API'),
        ('reelsaver','ReelSaver Pro','Paste a reel or video link to save','a copy for offline viewing.','JavaScript   Node.js   yt-dlp'),
        ('sblock','sBlock','Select distracting page elements','and hide them while you browse.','Browser extension   DOM'),
        ('vpn','Clickors VPN','Switch proxy connections from','your browser toolbar.','JavaScript   Proxy API')]:
        body=box(24,26,13,13,'red',0)+label(51,41,title,23,'red','start',700)+label(466,41,'↗',23,'muted','end')
        body+=label(24,83,line1,19)+label(24,110,line2,19)+label(24,154,tags,17,'muted')
        save(key,490,182,body)

def fetch(key,url):
    if '--cached' in sys.argv:
        return Path('/tmp/'+key).read_text()
    with urllib.request.urlopen(url,timeout=30) as response:
        return response.read().decode()

def activity():
    api='https://api.github.com/users/rickhub0'
    user=json.loads(fetch('user',api))
    repos=json.loads(fetch('repos',api+'/repos?per_page=100'))
    if len(repos)<user['public_repos']: raise ValueError('Incomplete repository page')
    own=[r for r in repos if not r['fork']]
    cal=fetch('cal','https://github.com/users/rickhub0/contributions')
    counts=dict(re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>(No|[0-9,]+) contribution',cal))
    days=[]
    for day,key,level in re.findall(r'data-date="([^"]+)" id="([^"]+)" data-level="([0-4])"',cal):
        days.append((date.fromisoformat(day),int(counts[key].replace('No','0').replace(',','')),int(level)))
    days.sort()
    if len(days)<350 or (days[-1][0]-days[0][0]).days!=len(days)-1:
        raise ValueError('Incomplete calendar')
    total=sum(n for _,n,_ in days)
    active=sum(n>0 for _,n,_ in days)
    best=run=0
    for day,n,level in days:
        run=run+1 if n else 0
        best=max(best,run)
    body=heading('stats','public GitHub')+heading('languages','primary per original repo',535)
    body+=box(508,23,1,174,'edge')
    for i,(name,n) in enumerate([('repos',len(repos)),('original',len(own)),('stars',sum(r['stargazers_count'] for r in own)),('followers',user['followers'])]):
        x=77+i*116
        bars=round(6*n/max(len(repos),n,1))
        for j in range(6):
            body+=box(x-33,151-j*12,66,9,'red' if j<bars else 'dim',j*.13+i*.09)
        body+=label(x,75,n,21,'ink','middle',700)+label(x,190,name,16,'muted','middle')
    langs=Counter(r['language'] for r in own if r['language'])
    colors=['red','mid','dim']
    start=0
    for i,(lang,n) in enumerate(langs.most_common(2)+[('Other',sum(v for k,v in langs.most_common()[2:]))]):
        if not n: continue
        end=start+n
        for j in range(round(start*100/langs.total()),round(end*100/langs.total())):
            body+=box(535+j%10*13,64+j//10*13,11,11,colors[i],j*.012)
        body+=box(697,80+i*40,12,12,colors[i])+label(721,92+i*40,lang,17)+label(970,92+i*40,f'{n/langs.total():.0%}',17,'muted','end')
        start=end
    save('stats',1000,218,body)
    body=heading('streak',f'{days[0][0]}  /  {days[-1][0]}')
    offset=(days[0][0].weekday()+1)%7
    last=-5
    for i,(day,n,level) in enumerate(days):
        col,row=divmod(i+offset,7)
        x=30+col*13
        if day.day==1 and col-last>=4:
            body+=label(x,79,day.strftime('%b'),14,'muted')
            last=col
        body+=box(x,89+row*13,11,11,['dim','mid','#bc2526','red','#ff9180'][level],col*.027)
    for i,(n,title) in enumerate([(total,'contributions'),(active,'active days'),(best,'best streak (days)')]):
        body+=label(762,84+i*45,n,21,'red','start',700)+label(762,103+i*45,title,15,'muted')
    save('calendar',1000,212,body)
    from cyber_snake import save_snake
    save_snake(days)
    print(total,active,best,langs)

if __name__=='__main__':
    static()
    activity()
