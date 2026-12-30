"""Pobiera surowe wyniki i kursy do katalogu _zrodla/ (nie trafia do repozytorium)."""
import os,io,json,tarfile,time,datetime as dt,urllib.request
Z=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','_zrodla'); LOG=[]
dzis=dt.date.today(); ROK=dzis.year if dzis.month>=7 else dzis.year-1
def pob(url,nagl={},proby=3):
    for i in range(proby):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'przed-meczem',**nagl}),timeout=60) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code in(400,401,403,404): raise
            blad=e
        except Exception as e: blad=e
        time.sleep(5*(i+1))
    raise blad
def zap(p,b): p=os.path.join(Z,p); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(b)
def main():
    G='https://raw.githubusercontent.com'
    for r in range(2018,ROK+1):
        s=f'{r}-{(r+1)%100:02d}'
        for l in 'en.1 es.1 it.1 de.1 fr.1 pt.1 nl.1'.split():
            try: zap(f'data/{s}.{l}.json',pob(f'{G}/openfootball/football.json/master/{s}/{l}.json'))
            except Exception as e: LOG.append(f'openfootball {s} {l}: {e}')
    zap('data/intl.csv',pob(f'{G}/martj42/international_results/master/results.csv'))
    t=tarfile.open(fileobj=io.BytesIO(pob('https://codeload.github.com/openfootball/champions-league/tar.gz/refs/heads/master')))
    for m in t.getmembers():
        q=m.name.split('/')
        if m.isfile() and len(q)==3 and q[1][:2]=='20' and q[2].endswith('.txt') and '..' not in q: zap(f'cl/{q[1]}/{q[2]}',t.extractfile(m).read())
    F='https://www.football-data.co.uk'
    for r in range(2023,ROK+1):
        for l in 'E0 SP1 I1 D1'.split():
            s=f'{r%100:02d}{(r+1)%100:02d}'
            try: zap(f'kursy/{s}.{l}.csv',pob(f'{F}/mmz4281/{s}/{l}.csv'))
            except Exception as e: LOG.append(f'football-data.co.uk {s} {l}: {e}')
    try: zap('fixtures.csv',pob(F+'/fixtures.csv'))
    except Exception as e: LOG.append(f'terminarz z kursami: {e}')
    k=os.environ.get('FOOTBALL_DATA_KEY','').strip()
    if not k: LOG.append('football-data.org: brak klucza FOOTBALL_DATA_KEY')
    else:
        for c in 'PL PD SA BL1 FL1 PPL DED CL'.split():
            try: zap(f'fdorg/{c}.json',pob(f'https://api.football-data.org/v4/competitions/{c}/matches?season={ROK}',{'X-Auth-Token':k})); LOG.append(f'football-data.org {c}: ok')
            except Exception as e: LOG.append(f'football-data.org {c}: {e}')
            time.sleep(7)     # limit: 10 zapytań na minutę
    zap('log.json',json.dumps(LOG,ensure_ascii=False).encode()); print('\n'.join(LOG))
if __name__=='__main__': main()
