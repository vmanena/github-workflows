import json, os, re, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sites = dict(zip(['hesla','platby','zivatabule-blog','zivatabule-tipy','prvnimobil'],
                 ['Hesla','Platby','Blog Živé tabule','Tipy Živé tabule','První mobil']))
now = datetime.now(timezone.utc)
def date(s):
    return datetime.fromisoformat(s.replace('Z','+00:00'))
def fmt(t):
    return t.astimezone(ZoneInfo('Europe/Prague')).strftime('%d. %m. %Y %H:%M')
def request(url, headers):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers),timeout=25) as f:
        return json.load(f)
def version(v):
    if not re.fullmatch(r'\d+\.\d+\.\d+',v):
        raise ValueError()
    return v

def collect(repo):
    private = repo == 'prvnimobil'
    token = os.environ.get('MOBILE_TOKEN' if private else 'GH_TOKEN')
    if not token:
        return '—','—','🔒 Čeká na přístup',[]
    base = 'https://github.com/vmanena/'+repo
    def api(path):
        return request('https://api.github.com/repos/vmanena/'+repo+'/'+path,
                       {'Authorization':'Bearer '+token,'Accept':'application/vnd.github.raw+json' if path.startswith('contents/') else 'application/vnd.github+json'})
    try:
        v = version(api('contents/package-lock.json?ref=main')['packages']['node_modules/astro']['version'])
    except urllib.error.HTTPError as e:
        if e.code != 404: raise
        v = version(api('contents/package.json?ref=main')['dependencies']['astro'])
    runs = api('actions/workflows/astro-updates.yml/runs?per_page=30')['workflow_runs']
    runs = [r for r in runs if r['head_branch']=='main' and r['status']=='completed']
    last = fmt(date(runs[0]['updated_at'])) if runs else '—'
    state = 'Bez dokončeného běhu' if not runs else '🟢 Kontrola proběhla'
    events = []
    def link(label,path):
        return label if private else f'[{label}]({base}/{path})'
    def add(key,t,change,status,pr=None,run=None):
        refs = []
        if not private and pr: refs.append(link('#'+str(pr),'pull/'+str(pr)))
        if not private and run: refs.append(link('Běh','actions/runs/'+str(run)))
        events.append((repo+'-'+key,t,change,status,' · '.join(refs) or '—'))
    if runs:
        last = link(last,'actions/runs/'+str(int(runs[0]['id'])))
        if now-date(runs[0]['updated_at'])>timedelta(hours=36): state='⚠️ Kontrola je starší než 36 h'
    for i,r in enumerate(runs[:7]):
        if r['conclusion']=='success': continue
        rid=int(r['id'])
        jobs=api(f'actions/runs/{rid}/jobs')['jobs']
        reason='Kontrola nedokončena'
        for j in jobs:
            if j['conclusion']=='failure':
                reason={'inspect':'Výběr PR','test':'Sestavení nebo testy','merge':'Sloučení','verify':'Kontrola webu','deploy':'Nasazení nebo kontrola webu'}.get(j['name'].split('/')[-1].strip(),'Kontrola')
                break
        status='❌ '+reason
        if not i: state=status
        add('run'+str(rid),date(r['updated_at']),'—',status,run=rid)
    for p in api('pulls?state=all&base=main&sort=updated&direction=desc&per_page=100'):
        if p['user']['login']!='dependabot[bot]': continue
        m=re.search(r'\bbump astro from (\d+\.\d+\.\d+) to (\d+\.\d+\.\d+)(?=\s|$)',p['title'],re.I)
        if not m: continue
        a,b=m.groups()
        n=int(p['number'])
        change=a+' → '+b
        if p['merged_at']:
            t=date(p['merged_at'])
            rid=next((int(r['id']) for r in runs if date(r['created_at'])<=t<=date(r['updated_at'])),None)
            add(str(n)+'merged',t,change,'✅ Sloučeno',n,rid)
        elif p['state']=='open':
            if a.split('.')[:2]!=b.split('.')[:2]:
                key,status='manual','🟡 Ruční posouzení'
            else:
                times=request('https://registry.npmjs.org/astro',{})['time']
                if now-date(times[b])<timedelta(hours=48):
                    key,status='wait','⏳ Čeká na uplynutí 48 h'
                else:
                    key,status='open','🟡 Čeká na sloučení'
            if not state.startswith('❌'): state=status
            add(str(n)+key,now,change,status,n)
    return v,last,state,events

def main():
    readme=Path('README.md')
    log=Path('LOG.md')
    history=log.read_text()
    rows=[]
    entries=[]
    failed=False
    for repo,name in sites.items():
        try:
            v,last,state,events=collect(repo)
        except Exception as e:
            print(repo,type(e).__name__,getattr(e,'code',''))
            failed=True
            v,last,state,events='—','—','⚠️ Data nedostupná',[]
        rows.append(f'| {name} | {v} | {last} | {state} |')
        for key,t,change,status,refs in events:
            marker=f'<!-- {key} -->'
            if marker not in history:
                entries.append((t,f'| {fmt(t)} | {name} | {change} | {status} | {refs} {marker} |'))
    if entries:
        history=history.replace('|---|---|---|---|---|','|---|---|---|---|---|\n'+'\n'.join(row for _,row in sorted(entries,reverse=True)),1)
        log.write_text(history)
    before,rest=readme.read_text().split('<!-- sites -->')
    _,after=rest.split('<!-- endsites -->')
    readme.write_text(before+'<!-- sites -->\n| Projekt | Astro v main | Poslední běh | Stav |\n|---|---|---|---|\n'+'\n'.join(rows)+'\n<!-- endsites -->'+after)
    if failed: Path(os.environ['RUNNER_TEMP'],'astro-error').touch()

if __name__=='__main__': main()
