"""Usage: python3 sync_dispo.py plats.json planning.json [YYYY-MM-DD] [--pdj pdj.json] [--epicerie epicerie.json]
plats.json    = plats Il Borgo cochés « Disponible aujourd'hui » : [{"Plat","Catégorie","Région"}]
planning.json = « Où trouver le camion » avec Statut = Publié :
                [{"Lieu","date:Date:start","Début","Fin","Adresse","Ville","Lien Maps","Notes"}]
pdj.json      = « Plats du jour – menu de la semaine », Statut Confirmé ou Publié sur le site, dates d'aujourd'hui à +6 jours :
                [{"Plat","date:Date:start","Prix","Notes","Allergènes"}]
epicerie.json = « Épicerie italienne – prix au kilo » avec Statut = En rayon : [{"Produit"}]"""
import json,sys,datetime,subprocess,os,re,unicodedata
H=os.path.dirname(os.path.abspath(__file__))
args=sys.argv[1:];opt={}
for k in ('--pdj','--epicerie'):
    if k in args:
        i=args.index(k);opt[k]=args[i+1];del args[i:i+2]
X=json.loads(subprocess.check_output(['node',os.path.join(H,'extract.js')]))
D,CA,EP=X['D'],X['CA'],X.get('EP',[]); R={r[1]:r[0] for r in X['R']}
rows=json.load(open(args[0],encoding='utf-8'))
plan=json.load(open(args[1],encoding='utf-8')) if len(args)>1 else []
date=args[2] if len(args)>2 else datetime.date.today().isoformat()
d,c,miss=[],[],[]
for r in rows:
    reg=R.get(r.get('Région'))
    if r.get('Catégorie')=='Street food':
        k=next((i for i,x in enumerate(D) if x[1]==r['Plat'] and (not reg or x[0]==reg)),None); (d if k is not None else miss).append(k if k is not None else r['Plat'])
    else:
        k=next((i for i,x in enumerate(CA) if x[2]==r['Plat'] and (not reg or x[0]==reg)),None); (c if k is not None else miss).append(k if k is not None else r['Plat'])
def al(v):
    if isinstance(v,str):
        try: v=json.loads(v)
        except Exception: v=[x.strip() for x in v.split(',') if x.strip()]
    return [x for x in (v or []) if x!='Aucun allergène'] if v else []
pdj=[]
if '--pdj' in opt:
    for p in json.load(open(opt['--pdj'],encoding='utf-8')):
        dt=(p.get('date:Date:start') or '')[:10]
        if not dt or dt<date: continue
        pdj.append({'date':dt,'plat':p.get('Plat') or '','prix':p.get('Prix'),'note':p.get('Notes') or '','al':al(p.get('Allergènes'))})
    pdj.sort(key=lambda x:x['date'])
def norm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=re.sub(r'\b\d+([,.]\d+)?\s*(cl|l|g|kg)\b','',s)
    return re.sub(r'[^a-z0-9]+',' ',s).strip()
ep=[]
if '--epicerie' in opt:
    names=[norm(r.get('Produit') or '') for r in json.load(open(opt['--epicerie'],encoding='utf-8'))]
    for i,x in enumerate(EP):
        n=norm(x[1])
        if any(n==m or m.startswith(n+' ') or n.startswith(m+' ') for m in names if m): ep.append(i)
out={'date':date if (d or c) else '','d':sorted(d),'c':sorted(c),'s':[],'b':[],'note':'','pdj':pdj,'ep':ep}
P=[{'date':(p.get('date:Date:start') or '')[:10],'debut':p.get('Début') or '','fin':p.get('Fin') or '','lieu':p.get('Lieu') or '','adresse':p.get('Adresse') or '','ville':p.get('Ville') or '','maps':p.get('Lien Maps') or '','note':p.get('Notes') or ''} for p in plan if p.get('date:Date:start')]
open(os.path.join(H,'..','dispo.js'),'w',encoding='utf-8').write("/* Généré depuis Notion : plats du jour, plats Il Borgo « Disponible aujourd'hui », épicerie « En rayon » et planning du camion. */\nwindow.DISPO="+json.dumps(out,ensure_ascii=False)+";\nwindow.PLANNING="+json.dumps(P,ensure_ascii=False)+";\n")
print('ok','plats',len(d)+len(c),'pdj',len(pdj),'epicerie en stock',len(ep),'dates',len(P),'introuvables:',miss)
