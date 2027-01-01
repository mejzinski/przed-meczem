"""Wczytanie i ujednolicenie wyników lig (openfootball) i reprezentacji (martj42)."""
import json, glob, os, re
import numpy as np, pandas as pd
Z=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','_zrodla'); D=os.path.join(Z,'data')
ALIAS={'Aston Villa':'Aston Villa FC','Brighton & Hove Albion':'Brighton & Hove Albion FC','Crystal Palace':'Crystal Palace FC',
'Leicester City':'Leicester City FC','Manchester City':'Manchester City FC','Manchester United':'Manchester United FC','Newcastle United':'Newcastle United FC',
'Norwich City':'Norwich City FC','Sheffield United':'Sheffield United FC','Tottenham Hotspur':'Tottenham Hotspur FC','West Ham United':'West Ham United FC',
'Wolverhampton Wanderers':'Wolverhampton Wanderers FC','Atlético Madrid':'Club Atlético de Madrid','CD Alavés':'Deportivo Alavés','Espanyol Barcelona':'RCD Espanyol de Barcelona',
'RC Celta':'RC Celta de Vigo','Rayo Vallecano':'Rayo Vallecano de Madrid','Real Betis':'Real Betis Balompié','Real Madrid':'Real Madrid CF','Real Sociedad':'Real Sociedad de Fútbol',
'Real Valladolid':'Real Valladolid CF','Atalanta':'Atalanta BC','Bologna FC':'Bologna FC 1909','Hellas Verona':'Hellas Verona FC','Inter':'FC Internazionale Milano',
'Juventus':'Juventus FC','Lazio Roma':'SS Lazio','Sampdoria':'UC Sampdoria','Sassuolo Calcio':'US Sassuolo Calcio','1899 Hoffenheim':'TSG 1899 Hoffenheim',
'Bayer Leverkusen':'Bayer 04 Leverkusen','Bayern München':'FC Bayern München','Bor. Mönchengladbach':'Borussia Mönchengladbach','Werder Bremen':'SV Werder Bremen','LASK Linz':'LASK','PAE AEK':'AEK Athen','Vitória SC':'Vitória Guimarães','Union Saint-Gilloise':'Royale Union Saint-Gilloise',
'Olympiakos Piraeus':'PAE Olympiakos SFP','Qarabağ FK':'Qarabağ Ağdam FK','Shakhtar Donetsk':'FK Shakhtar Donetsk','Slovan Bratislava':'ŠK Slovan Bratislava','Pafos FC':'Paphos FC','Slavia Praha':'SK Slavia Praha',
'AS Monaco':'AS Monaco FC','ES Troyes AC':'ESTAC Troyes','Olympique Marseille':'Olympique de Marseille','Paris Saint-Germain':'Paris Saint-Germain FC','RC Strasbourg':'RC Strasbourg Alsace',
'RC Lens':'Racing Club de Lens','Stade Rennais':'Stade Rennais FC 1901','Boavista':'Boavista FC','GD Estoril':'GD Estoril Praia','Gil Vicente':'Gil Vicente FC','SL Benfica':'Sport Lisboa e Benfica',
'Sporting Braga':'Sporting Clube de Braga','Sporting CP':'Sporting Clube de Portugal','AZ Alkmaar':'AZ','FC Twente':"FC Twente '65",'Feyenoord':'Feyenoord Rotterdam','NEC Nijmegen':'NEC',
'PSV Eindhoven':'PSV','Vitesse':'SBV Vitesse','SC Cambuur':'SC Cambuur-Leeuwarden','Willem II':'Willem II Tilburg','sc Heerenveen':'SC Heerenveen'}
def _liga(kod):
    r=[]
    for f in sorted(glob.glob(f'{D}/*.{kod}.json')):
        for m in json.load(open(f))['matches']:
            s=m.get('score')
            if isinstance(s,list): ft=ht=s          # w źródle sama lista = 0:0
            elif s and s.get('ft'): ft=s['ft']; ht=s.get('ht') or ([0,0] if ft==[0,0] else [np.nan]*2)
            else: continue
            r.append((os.path.basename(f)[:7],m['date'],ALIAS.get(m['team1'],m['team1']),ALIAS.get(m['team2'],m['team2']),*ft,*ht,1))
    d=pd.DataFrame(r,columns='sezon data gosp gosc g1 g2 h1 h2 dom'.split()); d.data=pd.to_datetime(d.data)
    return d.sort_values('data',kind='stable').reset_index(drop=True)
FD={'en.1':'PL','es.1':'PD','it.1':'SA','de.1':'BL1','fr.1':'FL1','pt.1':'PPL','nl.1':'DED','cl':'CL'}
import unicodedata
def _n(t):
    t=unicodedata.normalize('NFD',t.lower().replace('ø','o').replace('ł','l').replace('ı','i')); t=''.join(c for c in t if not unicodedata.combining(c))
    return ' '.join(w for w in re.sub(r'[^a-z0-9 ]',' ',t).split() if w not in('fc','cf','afc','sc','ac','club','de','sk','fk','kv','calcio') and not w.isdigit())
NIEZN=set()
def nazwy(kod):
    znane={ALIAS.get(x,x) for x in pd.concat([_puchary()[['gosp','gosc']] if kod=='cl' else _liga(kod)[['gosp','gosc']]]).values.ravel()}
    if kod=='cl':
        for k in list(FD)[:7]: znane|=set(_liga(k).gosp)
    m={_n(x):x for x in sorted(znane)}
    def f(t):
        t=ALIAS.get(t,t)
        if t in znane: return t
        if _n(t) in m: return m[_n(t)]
        NIEZN.add(f'{kod}: {t}'); return t
    return f
def fdorg(kod):
    """Bieżący sezon z football-data.org: rozegrane (po 90 minutach) i zaplanowane. Puste, gdy brak pliku."""
    p=os.path.join(Z,'fdorg',FD[kod]+'.json'); r=[]; t=[]
    if os.path.exists(p):
        f=nazwy(kod)
        for m in json.load(open(p)).get('matches',[]):
            a,b=m['homeTeam'].get('name'),m['awayTeam'].get('name')
            if not a or not b: continue
            a,b=f(a),f(b); d=pd.Timestamp(m['utcDate']).tz_convert('Europe/Warsaw'); y=int(m['season']['startDate'][:4]); sez=f'{y}-{(y+1)%100:02d}'
            if m['status'] in('FINISHED','AWARDED'):
                s=m['score']; g=s.get('regularTime') or s['fullTime']; h=s.get('halfTime') or {}
                if g.get('home') is None: continue
                n=lambda v:np.nan if v is None else v
                r.append((sez,d.normalize().tz_localize(None),a,b,g['home'],g['away'],n(h.get('home')),n(h.get('away')),0 if m.get('stage')=='FINAL' else 1))
            elif m['status'] in('SCHEDULED','TIMED','IN_PLAY','PAUSED'): t.append([d.strftime('%Y-%m-%d'),a,b,kod,d.strftime('%H:%M') if m['status']!='SCHEDULED' else ''])
    return pd.DataFrame(r,columns='sezon data gosp gosc g1 g2 h1 h2 dom'.split()),t
def _dodaj(d,kod):
    n=fdorg(kod)[0]
    if n.empty: return d
    par=['sezon','gosp','gosc']; jest=set(map(tuple,d[par].values))
    n=n[[tuple(x) not in jest for x in n[par].values]]
    return pd.concat([d,n.assign(**({'turniej':'cl'} if kod=='cl' else {}))]).sort_values('data',kind='stable').reset_index(drop=True)
def liga(kod): return _dodaj(_liga2(kod),kod)
def puchary(): return _dodaj(_puchary(),'cl')
def _liga2(kod):
    """Jak _liga, ale dla czterech głównych lig od 2023-24 wyniki z football-data.co.uk (świeższe)."""
    d=_liga(kod)
    from kursy import K,kursy
    if kod not in K: return d
    q=kursy(kod); n=pd.DataFrame(dict(sezon=q.sezon,data=q.data,gosp=q.gosp,gosc=q.gosc,g1=q.FTHG.astype(int),g2=q.FTAG.astype(int),h1=q.HTHG,h2=q.HTAG,dom=1))
    m=d.merge(n,on=['sezon','gosp','gosc'],suffixes=('','_n')); roz=((m.g1!=m.g1_n)|(m.g2!=m.g2_n)).sum()
    if roz: print('różne wyniki między źródłami',kod,roz,'z',len(m))
    return pd.concat([d[d.sezon<'2023-24'],n]).sort_values('data',kind='stable').reset_index(drop=True)
def reprezentacje(od='2014-01-01'):
    d=pd.read_csv(f'{D}/intl.csv').dropna(subset=['home_score','away_score'])
    d=d[d.date>=od]
    o=pd.DataFrame(dict(sezon=d.date.str[:4],data=pd.to_datetime(d.date),gosp=d.home_team,gosc=d.away_team,g1=d.home_score.astype(int),g2=d.away_score.astype(int),
      h1=np.nan,h2=np.nan,dom=(~d.neutral.astype(str).str.upper().eq('TRUE')).astype(int),turniej=d.tournament))
    return o.sort_values('data',kind='stable').reset_index(drop=True)
MIES={m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
def _puchary():
    """Liga Mistrzów + LE + LKE z plików txt; wynik zawsze po 90 minutach."""
    r=[]; pom=0
    for f in sorted(glob.glob(os.path.join(Z,'cl','20*','*.txt'))):
        sez=f.split(os.sep)[-2]; tur=os.path.basename(f)[:-4]
        if sez<'2018-19': continue
        dt=None; final=False
        for ln in open(f,encoding='utf8'):
            if ln.lstrip().startswith(('▪','»')): final='Final' in ln and 'Quarter' not in ln and 'Semi' not in ln and ln.strip().endswith('Final')
            m=re.match(r'\s+(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\w{3}) (\d+)',ln)
            if m:
                mo=MIES[m[1]]; y=int(sez[:4])+(mo<7)
                if sez=='2019-20' and mo in(7,8) and tur in('cl','el') : y=2020
                dt=pd.Timestamp(y,mo,int(m[2])); continue
            m=re.match(r'\s+(?:\d\d:\d\d\s+)?(.+?) \((\w{3})\)\s+v\s+(.+?) \((\w{3})\)\s+(\d.*)$',ln)
            if not m or dt is None: continue
            w=m[5]; par=re.search(r'\(([^)]*)\)',w)
            if 'a.e.t' in w:
                p=re.findall(r'(\d+)-(\d+)',par[1]) if par else []
                if not p: pom+=1; continue
                ft=p[0]; ht=p[1] if len(p)>1 else (np.nan,np.nan)
            else:
                q=re.match(r'(\d+)-(\d+)',w); ft=q.groups(); h=re.match(r'(\d+)-(\d+)',par[1]) if par else None
                ht=h.groups() if h else ((0,0) if ft==('0','0') else (np.nan,np.nan))
            n=lambda t:ALIAS.get(t,t)
            r.append((sez,dt,n(m[1]),n(m[3]),int(ft[0]),int(ft[1]),float(ht[0]),float(ht[1]),0 if final else 1,tur,m[2],m[4]))
    d=pd.DataFrame(r,columns='sezon data gosp gosc g1 g2 h1 h2 dom turniej k1 k2'.split())
    return d.sort_values('data',kind='stable').reset_index(drop=True)

LIGI={'en.1':'Premier League','es.1':'La Liga','it.1':'Serie A','de.1':'Bundesliga'}
def europa():
    """Wspólny zbiór: 7 lig + puchary, żeby porównać siłę drużyn z różnych krajów."""
    return pd.concat([liga(k).assign(turniej=k) for k in [*LIGI,'fr.1','pt.1','nl.1']]+[puchary()]).sort_values('data',kind='stable').reset_index(drop=True)
