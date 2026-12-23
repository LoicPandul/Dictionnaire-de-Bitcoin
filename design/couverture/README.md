# Couvertures de l'édition 2027

Un script génère la couverture des deux livres imprimés et de leurs ebooks. Le dessin est le même partout : sur fond Mandarine, l'Allée des baobabs au couchant, dessinée d'après photos en style plat. Devant, un grand baobab de Grandidier (*Adansonia grandidieri*) : un fût lisse en colonne avec sa face éclairée, et une couronne plate de branches en candélabre portant des touffes plates. Derrière lui, trois baobabs plus petits et un soleil Crête ; titre et textes en Encre. Seuls changent le format, le sous-titre, la quatrième et la tranche.

| Livre | Format | Papier | Sous-titre | Quatrième |
|---|---|---|---|---|
| `complet` | 7 × 10 po | couleur standard | Tout le vocabulaire technique de Bitcoin | `quatrieme-complet.md` |
| `essentiel` | 5 × 8 po | blanc, intérieur noir | L'essentiel en définitions courtes | `quatrieme-essentiel.md` |
| `complet`, en anglais | 7 × 10 po | couleur standard | The complete technical vocabulary of Bitcoin | `quatrieme-complet-en.md` |
| `essentiel`, en anglais | 5 × 8 po | blanc, intérieur noir | The essentials in short definitions | `quatrieme-essentiel-en.md` |

## Régénérer

```bash
python3 scripts/main.py build --edition complete --format pdf
python3 scripts/main.py build --edition essentiel --format pdf
uv run design/couverture/build.py

python3 scripts/main.py build --lang en --format pdf
uv run design/couverture/build.py --lang en
```

Le nombre de pages fixe la largeur de la tranche. Le script le lit dans les livres construits (`build/`) et l'arrondit au nombre pair supérieur, comme KDP. À relancer après chaque construction qui change le nombre de pages.

- `--pages-complet`, `--pages-essentiel` : nombre de pages donné à la main.
- `--lang fr|en` : langue des textes (`TEXTES` dans `build.py`, et `quatrieme-*.md`). Le dessin ne change pas : le titre anglais garde le corps du titre français, et sa chasse s'élargit pour occuper la même largeur, sur la première comme sur la tranche du complet.
- `--sortie DOSSIER` : dossier de sortie (par défaut `export/`, ou `export/en/` pour l'anglais).
- `--arbre allee|grandidieri|digitata|d|a|b|c|merkle` : l'arbre de la première. `allee` est celui de l'édition 2027 ; les autres sont des essais.

Dépendances : [uv](https://docs.astral.sh/uv/) (il installe `uharfbuzz`, `pillow` et `numpy` à la volée), `pdftoppm` et `pdfinfo` (poppler). Aucune police installée n'est nécessaire : les textes sont convertis en tracés depuis `assets/fonts/Archivo-*.ttf`. Le hasard de l'arbre est initialisé avec l'empreinte du bloc de genèse : la même commande redonne exactement la même couverture.

## Règles KDP appliquées

Lues le 23 décembre 2026 sur la page [Create a Paperback Cover](https://kdp.amazon.com/en_US/help/topic/G201953020) et dans le [calculateur de couverture](https://kdp.amazon.com/cover-calculator).

| Règle | Valeur |
|---|---|
| Taille du fichier | fond perdu + quatrième + tranche + première + fond perdu ; 0,125 po de fond perdu sur les quatre côtés |
| Tranche | pages × 0,002252 po, en couleur standard comme en noir sur papier blanc (0,002347 en couleur premium, 0,0025 sur papier crème) |
| Texte de la première et de la quatrième | à 0,125 po au moins de la coupe et du pli ; ici 0,38 po au moins |
| Texte de la tranche | à partir de 79 pages, à 0,0625 po au moins de chaque pli |
| Code-barres | posé par KDP en bas à droite de la quatrième, 2 × 1,2 po, à 0,25 po de la coupe et du pli : la place reste vide |
| Image | 300 ppp au moins, CMJN, sans profil de couleur |
| Fichier | un seul PDF d'une page, sans transparence, repère de coupe ni métadonnée |

La page d'aide sur le [manuscrit](https://kdp.amazon.com/en_US/help/topic/G201857950) donne 0,002347 po par page pour tout le papier couleur. Le calculateur tranche : 1,351 po pour 600 pages en couleur standard, soit 0,002252.

## Sorties (`export/`)

`<livre>` vaut `complet` ou `essentiel`.

| Fichier | Usage |
|---|---|
| `couverture-2027-<livre>-cmjn.pdf` | À déposer chez KDP (CMJN, recettes exactes de la charte) |
| `couverture-2027-<livre>-licence-ouverte-cmjn.pdf`, `.png` | Variante : « Un projet sous licence ouverte » au lieu de « Un projet ouvert sous licence », au pied de la quatrième |
| `couverture-2027-<livre>.pdf`, `.png` | Même couverture en RVB, et son aperçu à 150 ppp |
| `couverture-2027-<livre>-gabarit.png` | Contrôle : coupe et plis (cyan), zones sûres (jaune), zones de texte (vert), code-barres (blanc) |
| `couverture-2027-<livre>-kindle.jpg` | Première de l'EPUB, du PDF à lire à l'écran et de l'ebook Kindle, 1 600 × 2 560 px |
| `couverture-2027-partage.png` | Image de partage du site (Open Graph), 1 200 × 630 px |
| `favicon.svg`, `favicon-32.png`, `-180.png`, `-512.png` | Favicon du site : le baobab en silhouette Encre sur un carré Mandarine |
| `apercus/` | Première, vignette de 160 px, tranche, et quatrième avec un faux code-barres |
| `dimensions.json` | Dimensions et paramètres de chaque fichier |
| `en/` | Les mêmes fichiers pour les livres anglais, nommés `couverture-2027-en-<livre>…`, sans la variante du pied de quatrième, l'image de partage ni le favicon |

## Avant de publier chez KDP

1. Relancer le script après la dernière construction des livres.
2. Comparer la taille de `dimensions.json` (`taille_fichier_po`) avec celle du calculateur de KDP.
3. Déposer le PDF CMJN, finition brillante, et commander une épreuve : la Mandarine de l'écran sort de la gamme CMJN, l'écart se juge sur le papier.

## Fichiers

- `build.py` : formats KDP, mise en page des faces (première, quatrième, tranche), assemblage, exports.
- `baobab.py` : les baobabs (`allee`, `grandidieri`, `digitata`) : fût, face éclairée, branches, touffes, soleil et sol. Le grand baobab seul sert aussi au pictogramme de la tranche et au favicon.
- `banian_reel.py` : le banian d'après photos (variante `d`) : tronc cannelé, branches, racines aériennes, touffes.
- `arbres.py` : les arbres `a`, `b` et `c` (tronc, branches, racines aériennes, piliers).
- `crown.py` : la couronne (silhouette, feuilles de bord) et les arbres de Merkle de la version 1.
- `banyan.py` : outils de dessin partagés (bruit lisse, branche effilée, feuille) et graine du bloc de genèse.
- `typeset.py` : composition des textes en tracés avec HarfBuzz.
- `pdfwriter.py` : écriture du PDF en RVB ou en CMJN, taille de page exacte, tracés de détourage, images (le portrait, en CMJN dans le PDF d'impression).
- `auteur.jpg` : portrait de l'auteur (1 024 px). Le script le recadre en carré sur le visage (819 px : 678 ppp sur le complet, 878 ppp sur le poche). Il garde les vraies couleurs de la photo et ne remplace que le fond bleu, détouré, par un aplat Forêt. Près du fond, en haut des cheveux et sur le t-shirt, les pixels plus bleus que rouges reprennent le brun des cheveux, ou un gris neutre s'ils sont clairs, à luminosité égale : les reflets bleus du fond d'origine disparaissent, le visage et les yeux ne changent pas. Dans le PDF d'impression, le portrait passe en CMJN avec le profil FOGRA39, limité à 240 % d'encre.
- `quatrieme-complet.md`, `quatrieme-essentiel.md`, et les mêmes en `-en.md` : texte des quatrièmes de couverture.

## Syntaxe des quatrièmes

| Ligne | Rôle |
|---|---|
| `# …` | Accroche, en tête |
| `> ## …` puis `> - …` | Carte Crête : intitulé et puces en Forêt, texte en Encre |
| `> TERME \| Catégorie` puis `>> …` | Carte Crête d'une entrée : terme, catégorie, version courte de la définition (non utilisée en 2027) |
| `## …` | Intertitre |
| `- …` | Puce |
| `![](auteur.jpg) …` | Bloc auteur : portrait carré, texte à sa droite, puis pandul.fr |
| paragraphe contenant « GitHub » | Suivi de l'adresse du dépôt en gras |
| dernier paragraphe | Pied, à gauche du code-barres : la licence, puis l'adresse du site (`site` dans `TEXTES`, `build.py`) et celle du dépôt (coupée sur ses « / » si besoin) |
