"""Build a compact Fastfetch-style profile using Python standard library."""
from pathlib import Path
from html import escape
import base64, json, os, urllib.request
ROOT=Path(__file__).resolve().parents[1]
c=json.loads((ROOT/'profile.json').read_text(encoding='utf-8-sig'))
u=c['username']
p=ROOT/'assets/stats.json'
stats=json.loads(p.read_text()) if p.exists() else {}
if os.environ.get('UPDATE_GITHUB_STATS')=='1':
    headers={'Accept':'application/vnd.github+json','User-Agent':'profile-card'}
    if os.environ.get('GITHUB_TOKEN'): headers['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    def api(path):
        with urllib.request.urlopen(urllib.request.Request('https://api.github.com/'+path,headers=headers),timeout=15) as r: return json.load(r)
    try:
        user=api('users/'+u)
        fresh={'repos':user['public_repos'],'followers':user['followers']}
        repos=[]
        page=1
        while True:
            batch=api(f'users/{u}/repos?type=owner&per_page=100&page={page}')
            repos.extend(batch)
            if len(batch)<100: break
            page+=1
        fresh['stars']=sum(r['stargazers_count'] for r in repos)
        stats=fresh
        p.write_text(json.dumps(stats,indent=2)+'\n')
    except Exception as exc: print('Stats unavailable; retaining previous data:',type(exc).__name__)
s=['''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="574" viewBox="0 0 1200 574" role="img" aria-labelledby="title desc">
<title id="title">Vivek_K — Fastfetch profile</title>
<desc id="desc">Pixel-art character and terminal profile for bitbyte-ai. Unknown GitHub statistics are shown as dashes.</desc>
<rect x="1" y="1" width="1198" height="572" rx="16" fill="#101018" stroke="#30313c"/>
<path d="M17 1 H1183 Q1199 1 1199 17 V39 H1 V17 Q1 1 17 1" fill="#181821"/>
<path d="M1 39 H1199" stroke="#30313c"/>
<circle cx="23" cy="20" r="5" fill="#f38ba8"/><circle cx="42" cy="20" r="5" fill="#f9e2af"/><circle cx="61" cy="20" r="5" fill="#a6e3a1"/>
<g font-family="Consolas, 'DejaVu Sans Mono', monospace" font-size="16">''']
def text(x,y,value,color='#cdd6f4',size=16,extra=''):
    s.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{escape(str(value))}</text>')
text(82,25,'~/'+u+' — fastfetch','#6c7086',13)
data=base64.b64encode((ROOT/'assets/character-pixel.png').read_bytes()).decode()
s.append(f'<image x="23" y="126" width="390" height="390" style="image-rendering:pixelated" xlink:href="data:image/png;base64,{data}"/>')
L,R=435,1153
def section(y,label,bold=False):
    text(L,y,label,extra='font-weight="bold"' if bold else '')
    start=L+len(label)*9.7+12
    s.append(f'<path d="M{start} {y-5} H{R}" stroke="#585b70" stroke-width="0.7"/>')
def row(y,label,value):
    label+=':'
    start=L+len(label)*9.65+10
    end=R-len(value)*9.65-12
    if end>start: s.append(f'<path d="M{start} {y-4} H{end}" stroke="#45475a" stroke-width="1" stroke-dasharray="1 7"/>')
    text(L,y,label,'#f2c3a7')
    text(R,y,value,'#a6bdf2',extra='text-anchor="end"')
section(68,u+'@github',True)
for y,label,value in [
    (104,'Name',c['name']),
    (126,'OS',c.get('os','Windows, Linux')),
    (148,'Host',c['university']),
    (170,'Kernel',c['role']),
    (192,'Tools',c['tools']),
    (230,'Languages.Programming',c['languages']),
    (252,'Languages.Markup','LaTeX, Markdown'),
    (274,'Languages.Real','Chinese, English'),
    (312,'Research',c['research']),
    (334,'Projects.Vision','SelectiveHR'),
    (356,'Projects.Robotics','RHex, Soft Robotic Finger')]: row(y,label,value)
section(399,'- Contact')
row(425,'GitHub','github.com/'+u)
section(472,'- GitHub Stats')
text(L,501,'Repos:','#f2c3a7'); text(505,501,stats.get('repos','--'),'#a6bdf2')
text(691,501,'Stars:','#f2c3a7'); text(760,501,stats.get('stars','--'),'#a6bdf2')
text(943,501,'Followers:','#f2c3a7'); text(R,501,stats.get('followers','--'),'#a6bdf2',extra='text-anchor="end"')
text(L,530,'Public GitHub activity · '+('synced via GitHub Actions' if stats else 'awaiting first sync'),'#6c7086',12)
s.append('</g></svg>')
(ROOT/'assets/terminal.svg').write_text('\n'.join(s),encoding='utf-8')
print('Built terminal.svg')
