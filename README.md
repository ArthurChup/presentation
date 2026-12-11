# Qu'est-ce qu'on regarde ce soir ? — présentation (reveal.js, hors ligne)

Projet Data Films (Le Wagon, décembre 2026).

## Format
Slides en **16:10 (1920 × 1200)**, pour les écrans de l'oral : la hauteur gagnée sur le 16:9 est répartie entre les espaces vides de chaque slide (`js/hauteur.js`), sans changer la taille des éléments. Sur un écran 16:9, des bandes blanches apparaissent sur les côtés.
La version 16:9 validée le 10/12 est conservée dans la branche `version-16x9-10dec`.

## Ouvrir
Double-cliquer sur `index.html` (Chrome conseillé), puis **F** pour le plein écran.
Aucune connexion internet n'est nécessaire. Garder le dossier entier (ne pas déplacer `index.html` seul).

## Clavier
| Touche | Effet |
|---|---|
| Flèche droite / Espace | élément suivant (apparition) ou slide suivante |
| Flèche gauche | retour |
| S | vue orateur (notes, minuteur, slide suivante) |
| F | plein écran |
| Échap | vue d'ensemble des slides |
| B | écran noir (pause) |

## Slides interactives
- **Slide 5** : une ligne par appui, puis la conclusion.
- **Slide 9** : rappel de la slide 3 « Nos données », tout apparaît d'un coup.
- **Slide 11** : nuage 3D (1er appui : un spectateur, 2e appui : le nuage complet, 3e appui : la légende des 5 profils). Il tourne seul ; glisser à la souris pour le tourner, molette pour zoomer.
- **Slide 12** : les 3 curseurs sont réels. Après avoir lâché un curseur, les flèches font de nouveau avancer la présentation.
- **Slides 13 et 14** : arrivée sur la trame et les profils, 1er appui = logos, 2e appui = matrice.
- **Slide 15** : le vrai moteur (copie de [arthurchup.github.io/recommandations](https://arthurchup.github.io/recommandations/)) en mode diapo. Même calcul, mêmes films ; les flèches font avancer la présentation une fois le curseur lâché.

## Structure
- `index.html` : les 16 slides (fichier généré, ne pas modifier à la main)
- `moteur/` : la page du moteur (`index.html`, copie conforme de la page en ligne) et son mode diapo (`diapo.js`, `diapo.css`)
- `css/`, `js/`, `img/`, `fonts/` : styles, scripts, images, police Roboto
- `lib/` : reveal.js 6 et Plotly (copies locales)
- `outils/` : `build.py` et l'export du deck Claude Slides (`src/`) dont `index.html` est généré

## Mise à jour
Les textes et positions se modifient dans le deck Claude Slides ; `outils/build.py` régénère `index.html`
et recopie la page du moteur, puis `outils/hauteur.py` recalcule la répartition en 16:10. Pour récupérer la dernière version : `git pull`.

À tester la veille sur l'ordinateur de la présentation, en plein écran.

Sources : TMDB (this product uses the TMDB API but is not endorsed or certified by TMDB), IMDb (information courtesy of IMDb, used with permission), MovieLens 32M (GroupLens, usage non commercial), SensCritique, AlloCiné, Letterboxd, disponibilités JustWatch.
