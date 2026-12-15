"""Usage: python3 sync_dispo.py plats.json planning.json [YYYY-MM-DD]
plats.json    = lignes Notion cochées « Disponible aujourd'hui » : [{"Plat","Catégorie","Région"}]
planning.json = lignes Notion « Où trouver le camion » avec Statut = Publié :
                [{"Lieu","date:Date:start","Début","Fin","Adresse","Ville","Lien Maps","Notes"}]"""
import json,sys,datetime,subprocess,os
H=os.path.dirname(os.path.abspath(__file__))
X=json.loads(subprocess.check_output(['node',os.path.join(H,'extract.js')]))
D,CA=X['D'],X['CA']; R={r[1]:r[0] for r in X['R']}
rows=json.load(open(sys.argv[1],encoding='utf-8'))
plan=json.load(open(sys.argv[2],encoding='utf-8')) if len(sys.argv)>2 else []
date=sys.argv[3] if len(sys.argv)>3 else datetime.date.today().isoformat()
d,c,miss=[],[],[]
for r in rows:
    reg=R.get(r.get('Région'))
    if r.get('Catégorie')=='Street food':
        k=next((i for i,x in enumerate(D) if x[1]==r['Plat'] and (not reg or x[0]==reg)),None); (d if k is not None else miss).append(k if k is not None else r['Plat'])
    else:
        k=next((i for i,x in enumerate(CA) if x[2]==r['Plat'] and (not reg or x[0]==reg)),None); (c if k is not None else miss).append(k if k is not None else r['Plat'])
out={'date':date if (d or c) else '','d':sorted(d),'c':sorted(c),'s':[],'b':[],'note':''}
P=[{'date':(p.get('date:Date:start') or '')[:10],'debut':p.get('Début') or '','fin':p.get('Fin') or '','lieu':p.get('Lieu') or '','adresse':p.get('Adresse') or '','ville':p.get('Ville') or '','maps':p.get('Lien Maps') or '','note':p.get('Notes') or ''} for p in plan if p.get('date:Date:start')]
open(os.path.join(H,'..','dispo.js'),'w',encoding='utf-8').write("/* Généré depuis Notion : plats « Disponible aujourd'hui » et planning « Où trouver le camion » (Publié). */\nwindow.DISPO="+json.dumps(out,ensure_ascii=False)+";\nwindow.PLANNING="+json.dumps(P,ensure_ascii=False)+";\n")
print('ok',out,len(P),'dates','introuvables:',miss)
