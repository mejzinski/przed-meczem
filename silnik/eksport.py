"""Tworzy dane.json: siły drużyn, ostatnie mecze, terminarz i szanse z kursów."""
import json,re
from dane import *; from model import *; from pobierz import ROK
SEZ=f'{ROK}-{(ROK+1)%100:02d}'; POP=f'{ROK-1}-{ROK%100:02d}'
KR={'Paris FC':'Paris FC','AEK Athen':'AEK Ateny','FK Shakhtar Donetsk':'Szachtar Donieck','ŠK Slovan Bratislava':'Slovan Bratysława','Viking FK':'Viking Stavanger','Sabah FK':'Sabah Baku','LASK':'LASK Linz','Paphos FC':'Pafos','1. FC Köln':'FC Köln','1. FC Union Berlin':'Union Berlin','1. FSV Mainz 05':'Mainz','ACF Fiorentina':'Fiorentina','AFC Ajax':'Ajax','AFC Bournemouth':'Bournemouth','AS Monaco FC':'Monaco','Atalanta BC':'Atalanta','Athletic Club':'Athletic Bilbao','AC Monza':'Monza','AZ':'AZ Alkmaar','Bayer 04 Leverkusen':'Bayer Leverkusen','Bologna FC 1909':'Bologna','Brighton & Hove Albion FC':'Brighton','CA Osasuna':'Osasuna','Cagliari Calcio':'Cagliari','Club Atlético de Madrid':'Atlético Madryt','Como 1907':'Como','Deportivo Alavés':'Alavés','FC Augsburg':'Augsburg','FC Bayern München':'Bayern Monachium','FC Internazionale Milano':'Inter Mediolan','FC Schalke 04':'Schalke 04','AC Milan':'AC Milan','Frosinone Calcio':'Frosinone','Genoa CFC':'Genoa','Hamburger SV':'Hamburger SV','Hull City AFC':'Hull City','Olympique de Marseille':'Olympique Marsylia','Olympique Lyonnais':'Olympique Lyon','PAE Olympiakos SFP':'Olympiakos','PSV':'PSV Eindhoven','Paris Saint-Germain FC':'PSG','Parma Calcio 1913':'Parma','RC Celta de Vigo':'Celta Vigo','RC Deportivo La Coruña':'Deportivo La Coruña','RC Strasbourg Alsace':'Strasbourg','RCD Espanyol de Barcelona':'Espanyol','Racing Club de Lens':'Lens','Rayo Vallecano de Madrid':'Rayo Vallecano','Real Betis Balompié':'Real Betis','Real Madrid CF':'Real Madryt','Real Racing Club de Santander':'Racing Santander','Real Sociedad de Fútbol':'Real Sociedad','SC Paderborn 07':'Paderborn','SS Lazio':'Lazio','SSC Napoli':'Napoli','SV 07 Elversberg':'Elversberg','SV Werder Bremen':'Werder Brema','Sport Lisboa e Benfica':'Benfica','Sporting Clube de Portugal':'Sporting CP','Sporting Clube de Braga':'Braga','Sunderland AFC':'Sunderland','TSG 1899 Hoffenheim':'Hoffenheim','US Lecce':'Lecce','US Sassuolo Calcio':'Sassuolo','Udinese Calcio':'Udinese','Wolverhampton Wanderers FC':'Wolverhampton','FC Barcelona':'FC Barcelona','FC Porto':'FC Porto','AS Roma':'AS Roma','Stade Rennais FC 1901':'Rennes','Stade Brestois 29':'Brest','Club Brugge KV':'Club Brugge','Galatasaray SK':'Galatasaray','FK Bodø/Glimt':'Bodø/Glimt','FC København':'FC Kopenhaga','SK Slavia Praha':'Slavia Praga','Royale Union Saint-Gilloise':'Union Saint-Gilloise','Qarabağ Ağdam FK':'Karabach Agdam','FK Kairat':'Kajrat Ałmaty',"FC Twente '65":'Twente','Lille OSC':'Lille','Toulouse FC':'Toulouse','OGC Nice':'Nice','Feyenoord Rotterdam':'Feyenoord'}
def kr(t): return KR.get(t) or re.sub(r' (FC|CF|UD|SCO|AC|SC|SK|KV)$','',t)
SZK={'PSG':'paris saint germain psg','FC Barcelona':'barca barsa','Manchester United':'man utd mu','Manchester City':'man city','Inter Mediolan':'inter milan','AC Milan':'mediolan','Tottenham Hotspur':'spurs','Bayern Monachium':'munchen','Real Madryt':'madrid','Atlético Madryt':'atletico madrid','AS Roma':'rzym','Napoli':'neapol','FC Köln':'kolonia','Juventus':'juve turyn','Torino':'turyn'}
PL=dict(l.split('=') for l in '''Spain=Hiszpania;England=Anglia;France=Francja;Germany=Niemcy;Italy=Włochy;Portugal=Portugalia;Netherlands=Holandia;Belgium=Belgia;Croatia=Chorwacja;Poland=Polska;Switzerland=Szwajcaria;Austria=Austria;Denmark=Dania;Sweden=Szwecja;Norway=Norwegia;Finland=Finlandia;Iceland=Islandia;Czech Republic=Czechy;Slovakia=Słowacja;Slovenia=Słowenia;Hungary=Węgry;Romania=Rumunia;Bulgaria=Bułgaria;Serbia=Serbia;Montenegro=Czarnogóra;North Macedonia=Macedonia Północna;Bosnia and Herzegovina=Bośnia i Hercegowina;Albania=Albania;Kosovo=Kosowo;Greece=Grecja;Turkey=Turcja;Ukraine=Ukraina;Belarus=Białoruś;Moldova=Mołdawia;Lithuania=Litwa;Latvia=Łotwa;Estonia=Estonia;Georgia=Gruzja;Armenia=Armenia;Azerbaijan=Azerbejdżan;Kazakhstan=Kazachstan;Israel=Izrael;Cyprus=Cypr;Malta=Malta;Luxembourg=Luksemburg;Scotland=Szkocja;Wales=Walia;Northern Ireland=Irlandia Północna;Republic of Ireland=Irlandia;Faroe Islands=Wyspy Owcze;Gibraltar=Gibraltar;Andorra=Andora;San Marino=San Marino;Liechtenstein=Liechtenstein;Argentina=Argentyna;Brazil=Brazylia;Uruguay=Urugwaj;Colombia=Kolumbia;Ecuador=Ekwador;Paraguay=Paragwaj;Chile=Chile;Peru=Peru;Bolivia=Boliwia;Venezuela=Wenezuela;Mexico=Meksyk;United States=USA;Canada=Kanada;Costa Rica=Kostaryka;Panama=Panama;Jamaica=Jamajka;Japan=Japonia;South Korea=Korea Południowa;Australia=Australia;Iran=Iran;Saudi Arabia=Arabia Saudyjska;Qatar=Katar;Uzbekistan=Uzbekistan;Jordan=Jordania;Iraq=Irak;Morocco=Maroko;Senegal=Senegal;Egypt=Egipt;Algeria=Algieria;Tunisia=Tunezja;Nigeria=Nigeria;Ghana=Ghana;Cameroon=Kamerun;Ivory Coast=Wybrzeże Kości Słoniowej;South Africa=RPA;Cape Verde=Republika Zielonego Przylądka;DR Congo=DR Konga;New Zealand=Nowa Zelandia'''.split(';'))
TUR={**LIGI,'fr.1':'Ligue 1','pt.1':'Liga Portugal','nl.1':'Eredivisie','cl':'Liga Mistrzów','clq':'el. Ligi Mistrzów','el':'Liga Europy','elq':'el. Ligi Europy','conf':'Liga Konferencji','confq':'el. Ligi Konferencji',
 'Friendly':'towarzyski','FIFA World Cup':'mundial','FIFA World Cup qualification':'el. mundialu','UEFA Euro':'Euro','UEFA Euro qualification':'el. Euro','UEFA Nations League':'Liga Narodów'}
dz=pd.Timestamp.today().normalize()
eu=europa(); rep=reprezentacje(); rep['waga']=np.where(rep.turniej=='Friendly',.5,1.)
def par(m,c): return dict(mu=round(m.beta[0],4),dom=round(m.beta[1],4),rho=round(float(m.rho),3),u=round(float(m.udzial),4),c=c)
def sila(m,t): i=m.idx[t]; return [round(m.beta[2+i],3),round(m.beta[2+m.k+i],3)]
M={'eu':Model(365,8.).fit(eu,dz),'rep':Model(1500,2.).fit(rep,dz)}; C={'eu':1.39,'rep':1.2}
for k in LIGI: M[k]=Model(365,10.).fit(liga(k),dz); C[k]=1.08
grupa={}
for k in LIGI:
    b=liga(k); b=b[b.sezon==SEZ]; tr=fdorg(k)[1]
    for t in [*b.gosp,*b.gosc,*[x[1] for x in tr],*[x[2] for x in tr]]: grupa[t]=k
p=eu[(eu.sezon>=POP)&(eu.turniej=='cl')]
for t in set(p.gosp)|set(p.gosc): grupa.setdefault(t,'eu')
D_=[]; 
def dodaj(t,naz,g,zb,mods):
    m=zb[(zb.gosp==t)|(zb.gosc==t)].tail(20).iloc[::-1]; o=[]
    for x in m.itertuples():
        u=x.gosp==t; h=[x.h1,x.h2] if u else [x.h2,x.h1]; h=[None if np.isnan(q) else int(q) for q in h]
        op=x.gosc if u else x.gosp
        o.append([x.data.strftime('%Y-%m-%d'),PL.get(op,op) if g=='rep' else kr(op),('N' if not x.dom else 'D') if u else ('N' if not x.dom else 'W'),TUR.get(x.turniej,x.turniej),int(x.g1 if u else x.g2),int(x.g2 if u else x.g1),*h])
    D_.append(dict(n=naz,g=g,s=SZK.get(naz,'')+' '+t.lower(),f={k:sila(M[k],t) for k in mods if t in M[k].idx},m=o))
for t,g in grupa.items(): dodaj(t,kr(t),g,eu,['eu']+([g] if g!='eu' else []))
for t,n in PL.items(): dodaj(t,n,'rep',rep,['rep'])
ter=[]; do=str((dz+pd.Timedelta(days=45)).date()); od=str(dz.date())
for k in [*LIGI,'cl']:
    t=fdorg(k)[1]; f=f'{D}/{SEZ}.{k}.json'
    if not t and os.path.exists(f): t=[[a['date'],ALIAS.get(a['team1'],a['team1']),ALIAS.get(a['team2'],a['team2']),k,''] for a in json.load(open(f))['matches']]
    ter+=[[x[0],kr(x[1]),kr(x[2]),*x[3:]] for x in t if od<=x[0]<=do]
from zkursow import *; from kursy import N,K
fp=os.path.join(Z,'fixtures.csv')
fx=pd.read_csv(fp,encoding='utf-8-sig',encoding_errors='replace') if os.path.exists(fp) else pd.DataFrame(columns=['Div','Date']); fx['d']=pd.to_datetime(fx.Date,dayfirst=True).dt.strftime('%Y-%m-%d'); RY={}; OD={v:k for k,v in K.items()}
nowe=[]
for x in fx[fx.Div.isin(OD)].to_dict('records'):
    if x['d']<str(dz.date()): continue
    k=OD[x['Div']]
    if x['HomeTeam'] not in N or x['AwayTeam'] not in N: NIEZN.add(f"kursy: {x['HomeTeam']} - {x['AwayTeam']}"); continue
    a,b=kr(N[x['HomeTeam']]),kr(N[x['AwayTeam']]); nowe.append([x['d'],a,b,k,''])
    o=[x[c] for c in('AvgH','AvgD','AvgA','Avg>2.5','Avg<2.5')]
    if not any(pd.isna(o)): l,m=lam_z_kursow(o[:3],o[3:]); RY[a+'|'+b]=dict(l=round(l,3),m=round(m,3),k=o,d=x['d'],g=k)
jest={(x[1],x[2]) for x in ter}; rozegr={(kr(x.gosp),kr(x.gosc)) for k in LIGI for x in liga(k).query('sezon==@SEZ').itertuples()}
ter=[x for x in ter+[x for x in nowe if (x[1],x[2]) not in jest] if x[3]=='cl' or (x[1],x[2]) not in rozegr]
ter.sort(key=lambda x:(x[0],x[4] or '99'))
ZN={d['n'] for d in D_}; ter=[x for x in ter if x[1] in ZN and x[2] in ZN]
def h2h(zb,ok,f):
    o={}
    q=zb[zb.gosp.isin(ok)&zb.gosc.isin(ok)]
    for x in q.itertuples():
        a,b=f(x.gosp),f(x.gosc); o.setdefault('|'.join(sorted((a,b))),[]).append([x.data.strftime('%Y-%m-%d'),a,b,int(x.g1),int(x.g2),TUR.get(x.turniej,x.turniej)])
    return {k:v[-6:][::-1] for k,v in o.items()}
H={**h2h(eu,set(grupa),kr),**h2h(rep,set(PL),PL.get)}
json.dump(dict(par={k:par(m,C[k]) for k,m in M.items()},t=D_,ter=ter,h2h=H,ryn=RY,do=dict(liga=str(min(liga(k).data.max() for k in LIGI).date()),lm=str(p.data.max().date()),rep=str(rep.data.max().date()))),open(os.path.join(Z,'..','dane.json'),'w'),ensure_ascii=False,separators=(',',':'))
log=json.load(open(os.path.join(Z,'log.json'))) if os.path.exists(os.path.join(Z,'log.json')) else []
st=[f'Odświeżono: {pd.Timestamp.now(tz="Europe/Warsaw"):%Y-%m-%d %H:%M}',f'Drużyn: {len(D_)}, meczów w terminarzu: {len(ter)}, z kursami: {len(RY)}',*[f'{LIGI[k]}: wyniki do {liga(k).data.max().date()}' for k in LIGI],f'Liga Mistrzów: wyniki do {p.data.max().date()}',f'Reprezentacje: wyniki do {rep.data.max().date()}',*log,*[f'nieznana nazwa: {x}' for x in sorted(NIEZN)]]
open(os.path.join(Z,'..','status.txt'),'w').write('\n'.join(st)+'\n'); print('\n'.join(st))
assert len(D_)>150
