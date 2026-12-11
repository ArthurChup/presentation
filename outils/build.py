import json, re, os, glob, shutil, html
# Régénère index.html à partir de l'export du deck Claude Slides (outils/src) et
# recopie la page du moteur (dépôt recommandations) dans moteur/index.html.
# Usage : python3 outils/build.py   (variables facultatives : IMGDIR, RECO)
H=1200  # hauteur des slides : 1080 = 16:9, 1200 = 16:10 (écrans de l'oral)
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=ROOT+'/outils/src'; OUT=ROOT
IMGDIR=os.environ.get('IMGDIR','')  # images du deck absentes de img/ (nouvelles images)
RECO=os.environ.get('RECO',os.path.join(os.path.dirname(ROOT),'recommandations','index.html'))
imgs={os.path.splitext(os.path.basename(f))[0]:f for f in glob.glob(OUT+'/img/*')}
if IMGDIR: imgs.update({os.path.splitext(os.path.basename(f))[0]:f for f in glob.glob(IMGDIR+'/*')})
deck=json.load(open(SRC+'/deck.json',encoding='utf-8'))
used=set()
def blob(m):
    i=m.group(1); f=imgs[i]; used.add(f); return 'img/'+os.path.basename(f)

def arrow_svg(color):
    return ('<svg viewBox="0 0 100 50" preserveAspectRatio="none" aria-hidden="true">'
            f'<polygon points="0,15 62,15 62,0 100,25 62,50 62,35 0,35" fill="{color}"/></svg>')

def convert_shapes(s):
    def rep(m):
        attrs=m.group(1); kind=re.search(r'kind="([^"]+)"',attrs).group(1)
        style=re.search(r'style="([^"]*)"',attrs); style=style.group(1) if style else ''
        idm=re.search(r'id="([^"]+)"',attrs); idt=f' id="{idm.group(1)}"' if idm else ''
        if kind=='arrow-right':
            col=re.search(r'background:\s*([^;]+)',style).group(1).strip()
            st=re.sub(r'background:\s*[^;]+;?','',style)
            return f'<div class="x-shape"{idt} style="{st}">{arrow_svg(col)}</div>'
        return f'<div class="x-shape"{idt} style="{style}"></div>'
    return re.sub(r'<x-shape([^>]*)></x-shape>',rep,s)

def convert_connectors(s):
    lines=[]
    def rep(m):
        a=m.group(1)
        g=lambda k: float(re.search(k+r'="([^"]+)"',a).group(1))
        col=re.search(r'color:\s*([^;"]+)',a).group(1).strip(); w=re.search(r'border-width:\s*([\d.]+)px',a); w=float(w.group(1)) if w else 4
        lines.append((g('x1'),g('y1'),g('x2'),g('y2'),col,w)); return ''
    s=re.sub(r'<x-connector([^>]*)></x-connector>',rep,s)
    if lines:
        col=lines[0][4]
        svg=(f'<svg class="connectors" viewBox="0 0 1920 {H}" aria-hidden="true"><defs><marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" '
             f'markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker></defs>'+
             ''.join(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" marker-end="url(#fl)"/>' for x1,y1,x2,y2,c,w in lines)+'</svg>')
        s=s.replace('</section>',svg+'\n</section>')
    return s

FONTFACE=open(OUT+'/css/fonts.css',encoding='utf-8').read().replace('../fonts/','fonts/')
def embed_to_iframe(s):
    def rep(m):
        attrs, body = m.group(1), m.group(2)
        style=re.search(r'style="([^"]*)"',attrs).group(1)
        body=body.replace('<style>','<style>'+FONTFACE,1)
        return f'<iframe class="embed" title="Démonstration du moteur de recommandation" style="{style}" srcdoc="{html.escape(body,quote=True)}"></iframe>'
    return re.sub(r'<x-embed([^>]*)>(.*?)</x-embed>',rep,s,flags=re.S)

def fragment(s, ident, k):
    """Ajoute class="fragment" et data-fragment-index à la balise d'id donné."""
    m=re.search(r'<(p|img|div)\b[^>]*\bid="%s"[^>]*>'%re.escape(ident), s); assert m, ident
    t=m.group(0)
    if ' class="' in t: t=t.replace(' class="',' class="fragment ',1)
    else: t=t.replace('<'+m.group(1),'<'+m.group(1)+' class="fragment"',1)
    t=t.replace(' id="',' data-fragment-index="%d" id="'%k,1)
    return s[:m.start()]+t+s[m.end():]

def fragment_motif(s, motif, k):
    """Comme fragment(), pour la balise ouvrante trouvée par le motif (regex sur la balise seule)."""
    m=re.search(motif, s); assert m, motif
    t=m.group(0)
    if ' class="' in t: t=t.replace(' class="',' class="fragment ',1)
    else: t=re.sub(r'^<(\w+)', r'<\1 class="fragment"', t)
    t=re.sub(r'^<(\w+)', r'<\1 data-fragment-index="%d"'%k, t)
    return s[:m.start()]+t+s[m.end():]

# --- slides 10-11 : liste des 8 axes dessinée en vrais axes (étiquettes aux deux bouts d'une flèche double)
AXES=[('Grand spectacle','Films confidentiels',1),('Films encensés','Films mal notés',1),
      ('Familial, Animation','Polar, Thriller',1),('Romance','Frisson (Horreur, Mystère)',1),
      ('Comédie grand public','Imaginaire',0),('Films portés par une actrice','Polar',0),
      ('Guerre et Histoire','Comédies',0),('Curiosité','Évasion romanesque',0)]
AX_X0, AX_X1, AX_Y0, AX_PAS = 1039, 1792, 250, 78
AX3_Y0, AX3_PAS = 419, 130  # slide ACP : les 3 axes principaux, centrés sur la flèche ACP
def axes_liste(classe='', n=8, x0=AX_X0, x1=AX_X1, y0=AX_Y0, pas=AX_PAS):
    AX_X0, AX_X1 = x0, x1
    lignes=[]; textes=[]
    for k,(g,d,fort) in enumerate(AXES[:n]):
        y=y0+k*pas; coul='#1F5F8B' if fort else '#14213D'; trait='#1F5F8B' if fort else '#8A94A6'; gr=700 if fort else 400
        st=f'position:absolute;top:{y}px;margin:0;font-size:33px;line-height:1.2;font-weight:{gr};color:{coul};white-space:nowrap'
        textes.append(f'<p style="{st};left:{AX_X0}px">{g}</p><p style="{st};left:{AX_X1}px;transform:translateX(-100%);text-align:right">{d}</p>')
        ly=y+48
        lignes.append(f'<line x1="{AX_X0+6}" y1="{ly}" x2="{AX_X1-6}" y2="{ly}" stroke="{trait}" stroke-width="3" marker-start="url(#axd-{"f" if fort else "l"}{n})" marker-end="url(#axf-{"f" if fort else "l"}{n})"/>'
                      f'<line x1="{(AX_X0+AX_X1)//2}" y1="{ly-7}" x2="{(AX_X0+AX_X1)//2}" y2="{ly+7}" stroke="{trait}" stroke-width="3"/>')
    marq=''.join(f'<marker id="axf-{m}{n}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
                 f'<marker id="axd-{m}{n}" viewBox="0 0 10 10" refX="2" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M10,0 L0,5 L10,10 z" fill="{c}"/></marker>' for m,c in (('f','#1F5F8B'),('l','#8A94A6')))
    svg=f'<svg style="position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:visible;pointer-events:none" viewBox="0 0 1920 1080"><defs>{marq}</defs>{"".join(lignes)}</svg>'
    return f'<div class="axes2{(" "+classe) if classe else ""}" style="position:absolute;left:0;top:0;width:0;height:0">{svg}{"".join(textes)}</div>'

# --- matrices HTML (slides 15 et 16) ---
STOPS=['#67001f','#b2182b','#d6604d','#f4a582','#fddbc7','#f7f7f7','#d1e5f0','#92c5de','#4393c3','#2166ac','#053061']
def hx(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))
def rdbu(t):  # t in [-1,1]
    x=(t+1)/2*(len(STOPS)-1); i=min(int(x),len(STOPS)-2); f=x-i
    a,b=hx(STOPS[i]),hx(STOPS[i+1]); return '#%02x%02x%02x'%tuple(round(a[k]+(b[k]-a[k])*f) for k in range(3))
def fr(v): return ('+' if v>0 else ('−' if v<0 else ''))+f'{abs(v):.2f}'.replace('.',',')
ROWS=['Art et essai','Cinéphiles du consensus','Polars et thrillers','Divertissement léger','Grand spectacle']
def matrix(vals, best, x0, y0, cw, rh, fs_lab, fs_val, vmax):
    out=['<div class="mx">']
    for r,name in enumerate(ROWS):
        y=y0+r*rh
        out.append(f'<p style="position:absolute;left:{x0-620:.1f}px;top:{y:.1f}px;width:600px;height:{rh:.1f}px;display:flex;align-items:center;justify-content:flex-end;font-size:{fs_lab}px;color:#14213D;margin:0">{name}</p>')
        for c,v in enumerate(vals[r]):
            x=x0+c*cw
            out.append(f'<div style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{cw:.1f}px;height:{rh:.1f}px;background:#F3F5F8;box-shadow:inset 0 0 0 2px #fff"></div>')
    for r in range(len(ROWS)):
        for c,v in enumerate(vals[r]):
            x=x0+c*cw; y=y0+r*rh; t=max(-1,min(1,v/vmax)); txt='#ffffff' if abs(t)>0.62 else '#14213D'
            hi=';box-shadow:inset 0 0 0 7px #14213D' if (r,c) in best else ''
            out.append(f'<div class="fragment" data-fragment-index="1" style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{cw:.1f}px;height:{rh:.1f}px;background:{rdbu(t)};display:flex;align-items:center;justify-content:center;box-sizing:border-box{hi}"><p style="font-size:{fs_val}px;color:{txt};margin:0">{fr(v)}</p></div>')
    out.append('</div>'); return '\n'.join(out)
SITES=[[.65,.40,-.41,-.39],[.28,.31,.10,-.44],[-.20,-.23,.22,.19],[-.19,.08,-.16,.09],[-.64,-.43,.29,.45]]
STREAM=[[.24,-.13,-.10,-.14,-.17],[.24,.08,0,.04,.06],[-.11,.09,.04,.07,-.03],[-.09,-.06,-.01,-.03,.01],[-.29,.02,.06,.06,.13]]

MOTEUR='''<div id="moteur" data-prevent-swipe>
<div class="m-left">
<div class="m-s"><input type="range" min="-100" max="100" step="1" value="0" aria-label="Intimiste ou blockbusters"><div class="m-b"><span>Intimiste</span><span>Blockbusters</span></div></div>
<div class="m-s"><input type="range" min="-100" max="100" step="1" value="0" aria-label="Films légers ou films encensés"><div class="m-b"><span>Films légers</span><span>Films encensés</span></div></div>
<div class="m-s"><input type="range" min="-100" max="100" step="1" value="0" aria-label="Polars ou familial"><div class="m-b"><span>Polars</span><span>Familial</span></div></div>
</div>
<div class="m-right"><div class="m-nom"></div><div class="m-cert"></div><div class="m-bars"></div></div>
</div>'''

FADE={'pop-moyens','b4cf614a'}
MOT_ECH, MOT_TOP = 1.24, 222  # slide du vrai moteur : agrandissement et haut du cadre (en 16:10)
sections=[]
ORDRE=[x for x in deck['order'] if x!='a353e631']  # slide 11 fusionnée dans la 10 (cadre rouge en dernier)
for i,sid in enumerate(ORDRE,1):
    s=open(f'{SRC}/slides/{sid}.html',encoding='utf-8').read().strip()
    s=re.sub(r'/_blob/([0-9a-f]{32})',blob,s)
    s=s.replace('<aside>','<aside class="notes">')
    s=convert_shapes(s); s=convert_connectors(s)
    if sid=='42517a2e':
        s=re.sub(r'<x-embed id="1a9cdc70" style="([^"]*)">.*?</x-embed>',
                 r'<div id="nuage3d" data-prevent-swipe style="\1"></div>',s,flags=re.S)
    if sid=='donnees':
        # apparitions : 0 colonne centrale, 1 fond gris + chiffres, 2 notes spectateurs, 3 flèches (chargement), 4 titre de droite + 4e ligne
        ETAPES={0:['df1e3a51','e2-1xvt53','36f06924','c091f433'],
                1:['6b154ba0','3188d095','83648657','d14a32a8','adb7f354','15798c73'],
                2:['6f63f934','ac1241ec','6cdc57c5','9f23d068','b0d3eb69'],
                3:[],
                4:['d272b1b8','mds-num','mds-txt']}
        for k,ids in ETAPES.items():
            for i in ids: s=fragment(s,i,k)
        s=s.replace('<svg class="connectors"','<svg class="connectors fragment chargement" data-fragment-index="3"')
        s=s.replace('id="6b154ba0" style="','id="6b154ba0" data-h0="358" data-grow-at="4" style="')
    if sid=='donnees-bis':
        # copie de la slide 3 sans apparitions : tous les éléments arrivent en même temps
        s=s.replace('<svg class="connectors"','<svg class="connectors chargement direct visible"')
    if sid in ('axes','a353e631'):
        # ancienne liste masquée (garde la mise en page du bloc 42 → 8), remplacée par les vrais axes
        s=s.replace('<div class="axes">','<div class="axes" style="visibility:hidden">',1)
        if sid=='axes':
            s=s.replace('</section>', axes_liste('fragment', n=3, y0=AX3_Y0, pas=AX3_PAS)+'\n</section>')
            s=s.replace('class="axes2 fragment"','class="axes2 fragment" data-fragment-index="3"')
            s=fragment_motif(s, r'<p class="f"[^>]*>(?=42<)', 0)
            s=fragment(s, '6d0f400d', 0)
            s=fragment(s, 'ex-variables', 0)  # exemples de variables, en colonne de table, avec « 42 variables »
            s=fragment(s, 'd8092e36', 1)
            s=fragment_motif(s, r'<p [^>]*>(?=ACP<)', 1)
            s=s.replace('</section>', '<div class="calcul fragment" data-fragment-index="1" style="position:absolute;left:663px;top:596px;transform:translateX(-50%)"></div>\n</section>')
            s=fragment_motif(s, r'<p [^>]*>(?=3<)', 2)
            s=fragment(s, 'ebcf2915', 2)
            # (cadre rouge autour des 3 premiers axes supprimé le 11/12 : seuls ces 3 axes sont affichés)
        else:
            s=s.replace('</section>', axes_liste()+'\n</section>')
            # cadre rouge recalé sur les 3 premiers axes
            s=re.sub(r'(id="29bce7fd" style=")[^"]*"', r'\1position:absolute;border-radius:24px;top:%dpx;left:%dpx;width:%dpx;height:%dpx;border:5px solid #a61414;box-sizing:border-box"'
                     % (AX_Y0-30, AX_X0-26, AX_X1-AX_X0+52, 2*AX_PAS+48+30+14), s)
    if sid=='42517a2e':
        # nuage 3D en 3 temps (gérés par js/nuage3d.js) : axes seuls, un spectateur, nuage complet
        s=s.replace('</section>','<span class="fragment etape-nuage" data-fragment-index="0"></span><span class="fragment etape-nuage" data-fragment-index="1"></span>\n</section>')
        # légende des 5 profils : apparaît en dernier
        s=fragment(s, 'legende-profils', 2)
    if sid=='moteur-v3':
        s=re.sub(r'<x-embed style="([^"]*)" id="([^"]+)">.*?</x-embed>',
                 r'<iframe class="embed" id="\2" title="Moteur de recommandation" src="moteur/index.html#diapo" style="\1"></iframe>',s,flags=re.S)
        # démonstrateur agrandi pour être lu de loin (11/12) : page diapo en 1342 x 688, agrandie 1,24 fois,
        # placée directement en coordonnées 16:10 (slide exclue de hauteur.py) entre le titre et la ligne de sources
        s=re.sub(r'(title="Moteur de recommandation" src="moteur/index.html#diapo" style=")[^"]*"',
                 r'\1position:absolute;top:%dpx;left:128px;width:%dpx;height:688px;transform:scale(%s);transform-origin:0 0;box-sizing:border-box"'
                 % (MOT_TOP, round(1664/MOT_ECH), MOT_ECH), s)
    if sid=='moteur-v1':
        s=re.sub(r'<img src="img/616c21f866604983503061c5e5608d4e\.gif"[^>]*>',MOTEUR,s)
    if sid=='moteur-v2':
        s=re.sub(r'<img src="img/2e0a4e0eaef3d236e4d89055473715bc\.webp"[^>]*>\n?','',s)
        s=re.sub(r'(<img src="img/[0-9a-f]+\.\w+" id="(f3fb247a|b6af75a4|ec600798|e7c67f1f)")',r'\1 class="fragment" data-fragment-index="0"',s)
        x0=145+(1407.09-2560*705/1414)/2+835*705/1414; sc=705/1414
        s=s.replace('</section>',matrix(SITES,{(0,0),(1,1),(2,2),(4,3)},x0,267+103*sc,416.5*sc,258.4*sc,34,40,0.65)+'\n</section>')
    if sid=='36bea390':
        s=re.sub(r'<img src="img/a6acad625d3c44eaeb6cb85f8858509b\.webp"[^>]*>\n?','',s)
        s=re.sub(r'(<img src="img/[0-9a-f]+\.\w+" id="(c06aa9a4|5d36e899|adb056ae|ff2ca3a1|46ced1fc)")',r'\1 class="fragment" data-fragment-index="0"',s)
        s=s.replace('</section>',matrix(STREAM,{(0,0),(1,0),(2,1),(4,4)},128+874*0.618,330-(1102*0.618-558)/2+106*0.618,332*0.618,(1022-106)/5*0.618,37,44,0.29)+'\n</section>')
    s=embed_to_iframe(s)
    if sid in FADE: s=s.replace('<section ','<section data-transition="fade" ',1)
    sections.append(s)

for f in used:
    if os.path.dirname(os.path.abspath(f))!=OUT+'/img': shutil.copy(f, OUT+'/img/')
# Page du moteur : copie conforme de la page en ligne + le mode diapo
if os.path.exists(RECO):
    eng=open(RECO,encoding='utf-8').read()
    assert eng.count('</body>')==1
    open(OUT+'/moteur/index.html','w',encoding='utf-8').write(eng.replace('</body>','<script src="diapo.js"></script>\n</body>'))
    print('moteur copié depuis',RECO)
else:
    print('moteur non recopié (introuvable) :',RECO)
page=f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Qu’est-ce qu’on regarde ce soir ? — Projet Data Films</title>
<link rel="stylesheet" href="lib/reveal/reveal.css">
<link rel="stylesheet" href="css/base.css">
<link rel="stylesheet" href="css/fonts.css">
<link rel="stylesheet" href="css/deck.css">
<link rel="stylesheet" href="css/adapt.css">
<link rel="stylesheet" href="css/moteur.css">
</head>
<body>
<div class="reveal"><div class="slides">
{chr(10).join(sections)}
</div></div>
<script src="lib/reveal/reveal.js"></script>
<script src="lib/reveal/plugin/notes/notes.js"></script>
<script src="lib/plotly/plotly.min.js"></script>
<script>
Reveal.initialize({{
  width:1920, height:{H}, margin:0, minScale:0.1, maxScale:3,
  center:false, hash:true, controls:false, progress:true, slideNumber:false,
  transition:'slide', transitionSpeed:'default', backgroundTransition:'none',
  autoAnimateDuration:0.8,
  plugins:[RevealNotes]
}});
</script>
<script src="js/fit.js"></script>
<script src="js/moteur.js"></script>
<script src="js/nuage3d.js"></script>
<script src="js/cadre-nav.js"></script>
<script src="js/hauteur.js"></script>\n<script src="js/animations.js"></script>
</body>
</html>
'''
open(OUT+'/index.html','w',encoding='utf-8').write(page)
print('slides',len(sections),'images',len(used), 'taille', len(page))
