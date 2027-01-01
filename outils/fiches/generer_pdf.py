"""Fiches techniques PDF (A4, fr + ar) à partir de products.json.
Usage, depuis la racine du dépôt : python3 outils/fiches/generer_pdf.py [id ...]
Sans id : tous les produits qui ont une `fiche`. Seuls les PDF dont le contenu a changé sont refaits.
Photo : <id>.jpg à côté de ce script (sinon l'affiche img/<id>.jpg du site). Sorties : pdf/ et champ `pdf`
de products.json, avec ?v=<empreinte> pour que les navigateurs ne gardent pas l'ancien fichier."""
import sys,json,html,hashlib,pathlib,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
D=pathlib.Path(__file__).resolve().parent;R=D.parents[1];E=html.escape
MOIS={'fr':['Janvier','Février','Mars','Avril','Mai','Juin','Juillet','Août','Septembre','Octobre','Novembre','Décembre'],
'ar':['يناير','فبراير','مارس','أبريل','ماي','يونيو','يوليوز','غشت','شتنبر','أكتوبر','نونبر','دجنبر']}
T={'fr':dict(f='Fiche technique',ref='Réf.',c='Caractéristiques techniques',b='Marque',m='Modèle',imp='Importé par NATIMEX S.A.R.L',ad='7, Rue Oussama Ibnou Zaid (V.N) · B.P. 787 · Fès',tel='Tél.',w='Caractéristiques susceptibles d’évoluer sans préavis.'),
'ar':dict(f='البطاقة التقنية',ref='المرجع:',c='المواصفات التقنية',b='العلامة',m='الموديل',imp='مستوردة من طرف شركة ناتيمكس',ad='7 زنقة أسامة بن زيد · ص.ب. 787 · فاس',tel='الهاتف:',w='المواصفات قابلة للتغيير دون إشعار مسبق.')}
P={p['id']:p for p in json.loads((R/'products.json').read_text(encoding='utf-8'))}
def logo(p):
    l=D/f"logo_{p['brand'].lower()}.png"
    return l if l.exists() else D/'logo_regal.png'
def page(p,L):
    t=T[L];y,m,_=p['added'].split('-');ph=D/f"{p['id']}.jpg"
    if not ph.exists():ph=R/'img'/f"{p['id']}.jpg"
    ident=[(t['b'],p['brand']),(t['m'],p['ref'])]+[(s[L][1],s[L][0]) for s in p['specs'][:5]]
    row=lambda a,b:f'<tr><th>{E(a)}</th><td>{E(b)}</td></tr>'
    note=f"<p class=note>{E(p['ficheNote'][L])}</p>" if p.get('ficheNote') else ''
    return f'''<!doctype html><html lang={L} dir={'rtl' if L=='ar' else 'ltr'}><meta charset=utf-8><title>{E(t['f'])} {E(p['brand'])} {E(p['ref'])}</title>
<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@500;600;700;800&family=Cairo:wght@500;600;700;800&display=block">
<style>@page{{size:A4;margin:0}}*{{box-sizing:border-box}}table{{line-height:{'1.4' if L=='fr' else '1.5'}}}body{{margin:0;font-family:{'Cairo,' if L=='ar' else ''}"Hanken Grotesk",sans-serif;font-weight:500;color:#1f272d;-webkit-print-color-adjust:exact}}
.p{{width:210mm;height:296.8mm;padding:42px 54px 34px;display:flex;flex-direction:column;overflow:hidden}}
header{{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #024a9b;padding-bottom:16px}}
header img{{height:52px}}header div{{text-align:end;font-size:13px;color:#566673;line-height:1.45}}header b{{display:block;font-size:16px;font-weight:800;color:#1f272d;{'text-transform:uppercase;letter-spacing:.06em' if L=='fr' else ''}}}
h1{{font-size:29px;font-weight:800;line-height:1.2;margin:20px 0 16px}}h1 span{{color:#024a9b}}
.top{{display:grid;grid-template-columns:290px 1fr;gap:28px;align-items:center}}.top img{{width:290px;height:290px;object-fit:cover;border:1px solid #d5dde3;border-radius:6px;display:block}}
table{{width:100%;border-collapse:collapse}}th{{text-align:start;font-weight:500;color:#566673}}td{{font-weight:700}}
.id td,.id th{{padding:{'9px' if L=='fr' else '6px'} 0;border-bottom:1px solid #d5dde3;font-size:15px}}.id th{{width:42%}}
h2{{font-size:14px;font-weight:800;margin:22px 0 8px;color:#024a9b;{'text-transform:uppercase;letter-spacing:.07em' if L=='fr' else 'font-size:16px'}}}
.c{{border:1px solid #c9d2d9}}.c td,.c th{{padding:{'4px' if L=='fr' else '3.2px'} 12px;border-bottom:1px solid #dfe5ea;font-size:13.5px}}.c th{{width:34%}}.c tr:nth-child(odd){{background:#f4f7fa}}
.note{{font-size:11.5px;color:#566673;margin:10px 0 0;line-height:1.45}}
footer{{margin-top:auto;border-top:1px solid #c9d2d9;padding-top:10px;display:flex;justify-content:space-between;gap:24px;font-size:12px;color:#566673;line-height:1.5}}footer b{{color:#1f272d}}footer div:last-child{{text-align:end}}</style>
<div class=p><header><img src="{logo(p).as_uri()}"><div><b>{E(t['f'])}</b>{t['ref']} <bdi>{E(p['ref'])}</bdi> · {MOIS[L][int(m)-1]} {y}</div></header>
<h1>{E(p['name'][L])} <span><bdi>{E(p['ref'])}</bdi></span></h1>
<div class=top><img src="{ph.as_uri()}"><table class=id>{''.join(row(*i) for i in ident)}</table></div>
<h2>{t['c']}</h2><table class=c>{''.join(row(*f[L]) for f in p['fiche'])}</table>{note}
<footer><div><b>{t['imp']}</b><br>{t['ad']}</div><div>{t['tel']} <bdi dir=ltr>05 35 62 57 48</bdi><br>{t['w']}</div></footer></div></html>'''
def make(a):
    p,L=a;(R/'pdf').mkdir(exist_ok=True);src=page(p,L);ph=D/f"{p['id']}.jpg"
    if not ph.exists():ph=R/'img'/f"{p['id']}.jpg"
    v=hashlib.sha1(src.replace(R.as_uri(),'').encode()+ph.read_bytes()+logo(p).read_bytes()).hexdigest()[:8];out=R/'pdf'/f"Fiche-technique-{p['brand']}-{p['ref'].replace(' ','')}{'-AR' if L=='ar' else ''}.pdf"
    url=f"pdf/{out.name}?v={v}"
    if out.exists() and p.get('pdf',{}).get(L)==url:return p['id'],L,url,False
    with tempfile.TemporaryDirectory() as d:
        h=pathlib.Path(d)/'f.html';h.write_text(src,encoding='utf-8')
        subprocess.run(['google-chrome','--headless=new','--no-sandbox','--no-first-run',f'--user-data-dir={d}/u','--no-pdf-header-footer','--virtual-time-budget=10000',f'--print-to-pdf={out}',h.as_uri()],check=True,capture_output=True,timeout=60)
    return p['id'],L,url,True
with ThreadPoolExecutor(4) as x:
    res=list(x.map(make,[(P[i],L) for i in (sys.argv[1:] or [i for i in P if P[i].get('fiche')]) for L in('fr','ar')]))
for i,L,url,new in res:P[i].setdefault('pdf',{})[L]=url;print('refait ' if new else 'inchangé',url)
# products.json garde un produit par ligne
(R/'products.json').write_text('[\n'+',\n'.join(json.dumps(p,ensure_ascii=False) for p in P.values())+'\n]\n',encoding='utf-8')
