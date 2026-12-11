"""Passage du 16:9 (1920 x 1080) au 16:10 (1920 x 1200) : calcule js/hauteur.js.

Principe, slide par slide (mesures dans le navigateur) :
- les éléments sont regroupés en bandes horizontales (éléments qui se chevauchent en hauteur = même bande,
  qui bouge d'un bloc : les alignements internes ne changent pas) ;
- l'en-tête (surtitre + titre) reste à sa place, la ligne de sources reste collée en bas ;
- les 120 px gagnés sont répartis entre les espaces vides du milieu, au prorata de leur taille
  (les écarts choisis dans le deck sont agrandis dans les mêmes proportions, rien n'est recentré).
Usage : python3 outils/hauteur.py   (après outils/build.py)
"""
import json, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H0, H1 = 1080, 1200
SANS_DECALAGE = {'moteur-v3'}  # éléments déjà placés en coordonnées 16:10 dans build.py
URL = 'file://' + ROOT + '/index.html?mesure=1'

MESURE = r"""(h) => {
  const sec = Reveal.getCurrentSlide(), r0 = sec.getBoundingClientRect(), k = r0.height / h;
  const out = [];
  [...sec.children].forEach((el, j) => {
    if (el.tagName === 'ASIDE') return;
    if (el.classList.contains('connectors')) {
      out.push({j, lignes: [...el.querySelectorAll('line')].map(l => [+l.getAttribute('y1'), +l.getAttribute('y2')])}); return;
    }
    // emprise visible : textes, images, cadres colorés (pas les boîtes vides qui les contiennent)
    let t = 1e9, b = -1e9;
    const ajoute = r => { if (r.width >= 1 && r.height >= 1) { t = Math.min(t, r.top); b = Math.max(b, r.bottom); } };
    for (const e of [el, ...el.querySelectorAll('*')]) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none') continue;
      const plein = /^(IMG|SVG|CANVAS|IFRAME|INPUT|VIDEO)$/i.test(e.tagName) || e.id === 'nuage3d' || e.id === 'moteur'
        || !/^(rgba\(0, 0, 0, 0\)|transparent)$/.test(cs.backgroundColor) || cs.backgroundImage !== 'none' || cs.boxShadow !== 'none'
        || parseFloat(cs.borderTopWidth) + parseFloat(cs.borderBottomWidth) + parseFloat(cs.borderLeftWidth) > 0;
      if (plein) ajoute(e.getBoundingClientRect());
      for (const n of e.childNodes) if (n.nodeType === 3 && n.textContent.trim()) {
        const rg = document.createRange(); rg.selectNodeContents(n); for (const x of rg.getClientRects()) ajoute(x);
      }
    }
    if (t > b) return;
    const y = (t - r0.top) / k, tete = (el.matches('p.eyebrow, h1, h2') && y < 300) || y < 130;
    out.push({j, t: (t - r0.top) / k, b: (b - r0.top) / k, tete, pied: el.matches('p.source') || (t - r0.top) / k > 960});
  });
  return out;
}"""

def mesurer(h):
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = b.new_page(viewport={'width': 1920, 'height': h})
        pg.goto(URL); pg.wait_for_timeout(1500)
        if h == H0:
            pg.evaluate("""Reveal.configure({height:1080});
              document.querySelectorAll('.reveal .slides>section').forEach(s=>s.style.height='1080px');
              document.querySelectorAll('.connectors').forEach(s=>{s.setAttribute('viewBox','0 0 1920 1080');s.style.height='1080px'});""")
            pg.wait_for_timeout(500)
        n = pg.evaluate('Reveal.getTotalSlides()'); res = []
        for i in range(n):
            pg.evaluate(f'Reveal.slide({i},0,99)'); pg.wait_for_timeout(700)
            res.append({'id': pg.evaluate('Reveal.getCurrentSlide().id'), 'el': pg.evaluate(MESURE, h)})
        b.close(); return res

A, B = mesurer(H0), mesurer(H1)
E = H1 - H0
D = {}
for sa, sb in zip(A, B):
    assert sa['id'] == sb['id']
    els = [e for e in sa['el'] if 'lignes' not in e]
    pos_b = {e['j']: e for e in sb['el'] if 'lignes' not in e}
    # l'en-tête (surtitre, titre) reste en place ; les autres éléments sont groupés en bandes
    tete_els = [e for e in els if e['tete']]
    haut = max([e['b'] for e in tete_els], default=0.0)
    bandes = [{'t': e['t'], 'b': e['b'], 'els': [e], 'tete': True, 'pied': False, 'dy': 0.0} for e in tete_els]
    autres = []
    for e in sorted([e for e in els if not e['tete']], key=lambda e: e['t']):
        if autres and e['t'] < autres[-1]['b'] - 1:
            bd = autres[-1]; bd['b'] = max(bd['b'], e['b']); bd['els'].append(e)
        else:
            autres.append({'t': e['t'], 'b': e['b'], 'els': [e], 'tete': False})
    for bd in autres:
        bd['pied'] = any(e['pied'] for e in bd['els']); bd['dy'] = E if bd['pied'] else 0.0
    bandes += autres
    pied = [bd for bd in autres if bd['pied']]
    milieu = [bd for bd in autres if not bd['pied']]
    bas = min([bd['t'] for bd in pied], default=float(H0))
    if milieu:
        bords = [haut] + [x for bd in milieu for x in (bd['t'], bd['b'])] + [bas]
        vides = [max(0.0, bords[2 * k + 1] - bords[2 * k]) for k in range(len(milieu) + 1)]
        vides = [v if v > 6 else 0.0 for v in vides]       # éléments accolés : on ne les écarte pas
        vides[0] = max(vides[0], 30.0)                      # sous le titre, toujours un peu d'air
        if not pied:  # sans ligne de sources, la marge du bas ne prend pas plus que le plus grand écart du dessus
            vides[-1] = min(vides[-1], max(vides[:-1]))
        G = sum(vides) or 1.0
        cumul = 0.0
        for k, bd in enumerate(milieu):
            cumul += vides[k] * E / G
            bd['dy'] = cumul
    trad = []
    for bd in bandes:
        for e in bd['els']:
            eb = pos_b[e['j']]
            d = round(e['t'] + bd['dy'] - eb['t'], 1)
            if abs(d) >= 0.5: trad.append([e['j'], d])
    # connecteurs : chaque extrémité suit la bande où elle se trouve
    def dy_de(y):
        return min(bandes, key=lambda bd: 0 if bd['t'] <= y <= bd['b'] else min(abs(y - bd['t']), abs(y - bd['b'])))['dy']
    lignes = []
    for e in sa['el']:
        if 'lignes' in e:
            lignes.append([e['j'], [[round(dy_de(y1), 1), round(dy_de(y2), 1)] for y1, y2 in e['lignes']]])
    if sa['id'] in SANS_DECALAGE: trad, lignes = [], []
    D[sa['id']] = {'el': trad, 'lignes': lignes}
    print(sa['id'], 'bandes', len(bandes), 'décalages', sorted({round(bd['dy']) for bd in bandes}))

js = """// Généré par outils/hauteur.py : répartit les 120 px du format 16:10 (ne pas modifier à la main).
(function () {
  if (/[?&]mesure/.test(location.search)) return;
  const D = %s;
  document.querySelectorAll('.reveal .slides>section').forEach(sec => {
    const d = D[sec.id]; if (!d) return;
    d.el.forEach(([j, dy]) => { const el = sec.children[j]; if (el) el.style.translate = '0 ' + dy + 'px'; });
    d.lignes.forEach(([j, ls]) => {
      const lignes = sec.children[j].querySelectorAll('line');
      ls.forEach(([d1, d2], k) => { const l = lignes[k];
        l.setAttribute('y1', +l.getAttribute('y1') + d1); l.setAttribute('y2', +l.getAttribute('y2') + d2); });
    });
  });
})();
""" % json.dumps(D, ensure_ascii=False)
open(ROOT + '/js/hauteur.js', 'w', encoding='utf-8').write(js)
print('js/hauteur.js écrit')
