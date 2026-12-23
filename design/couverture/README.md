# Couverture de l'édition 2027

La couverture est générée par un script : sur fond Mandarine, l'Allée des baobabs au couchant, dessinée d'après photos en style plat. Devant, un grand baobab de Grandidier (*Adansonia grandidieri*) : un fût lisse en colonne avec sa face éclairée, et une couronne plate de branches en candélabre portant des touffes plates. Derrière lui, trois baobabs plus petits en Forêt et un soleil Crête ; titre et textes en Encre. Charte et justification dans [`../charte-2027.md`](../charte-2027.md).

## Régénérer

```bash
uv run design/couverture/build.py --pages-broche 680 --pages-relie 520
```

- `--pages-broche`, `--pages-relie` : nombre de pages de chaque édition, qui fixe la largeur de tranche. À mettre à jour dès que les PDF intérieurs 2027 existent.
- `--papier blanc|creme` : papier du broché (0,002252 ou 0,0025 po par page).
- `--tranche-relie 1.36` : largeur de tranche du relié en pouces, lue dans le calculateur de couverture KDP ; elle remplace l'estimation (pages × 0,002252 + 0,19 po).
- `--sortie DOSSIER` : dossier de sortie (par défaut `export/`).
- `--arbre allee|grandidieri|digitata|d|a|b|c|merkle` : l'arbre de la première.
  - `allee` (défaut) : l'Allée des baobabs ;
  - `grandidieri` : un baobab de Grandidier seul sur une butte ;
  - `digitata` : le baobab africain, au fût en bouteille et aux branches nues ;
  - `d` : le banian d'après photos du tour précédent ;
  - `a`, `b`, `c` : les premiers banians ;
  - `merkle` : les trois troncs de la première version.

Dépendances : [uv](https://docs.astral.sh/uv/) (il installe `uharfbuzz`, `pillow` et `numpy` à la volée) et `pdftoppm` (poppler) pour les PNG. Aucune police installée n'est nécessaire : les textes sont convertis en tracés depuis `assets/fonts/Archivo-*.ttf`. Le hasard de l'arbre est initialisé avec l'empreinte du bloc de genèse : la même commande redonne exactement la même couverture.

## Sorties (`export/`)

| Fichier | Usage |
|---|---|
| `couverture-2027-broche-cmjn.pdf` | À déposer chez KDP pour le broché (CMJN, recettes exactes de la charte) |
| `couverture-2027-relie-cmjn.pdf` | À déposer chez KDP pour le relié |
| `couverture-2027-broche.pdf`, `-relie.pdf` | Mêmes fichiers en RVB, pour l'écran |
| `couverture-2027-broche.png`, `-relie.png` | Aperçus à 150 ppp |
| `couverture-2027-broche-gabarit.png`, `-relie-gabarit.png` | Contrôle : coupe et plis (cyan), zones sûres (jaune), zones de texte (vert), code-barres (blanc) |
| `couverture-2027-kindle.jpg` | Couverture ebook Kindle, 1 600 × 2 560 px (le PNG est le même visuel) |
| `couverture-2027-partage.png` | Image de partage du site (Open Graph), 1 200 × 630 px |
| `favicon.svg`, `favicon-32.png`, `-180.png`, `-512.png` | Favicon du site : le baobab en silhouette Encre sur un carré Mandarine |
| `apercus/` | Première, quatrième et tranche en grand, vignettes de 160 et 100 px ; `*-dos-isbn.png` : quatrième avec un faux code-barres, pour juger la mise en page ; `variante-{allee,grandidieri,digitata}-*.png` : la première avec chacun des baobabs, pour comparer |
| `dimensions.json` | Dimensions et paramètres de chaque fichier |

## Avant de publier chez KDP

1. Relancer le script avec les vrais nombres de pages ; pour le relié, passer `--tranche-relie` avec la valeur du calculateur KDP.
2. Comparer la taille de `dimensions.json` (`taille_fichier_po`) avec le gabarit téléchargé chez KDP. Le relié reprend les dimensions du gabarit 2026 (16,8 × 11,417 po pour 7 × 10 po) : c'est la valeur à vérifier en premier.
3. Déposer le PDF CMJN, finition brillante, et commander une épreuve : le fond est un grand aplat à 35 % de noir.

## Fichiers

- `build.py` : formats KDP, mise en page des faces (première, quatrième, tranche), assemblage, exports.
- `baobab.py` : les baobabs (`allee`, `grandidieri`, `digitata`) : fût, face éclairée, branches, touffes, soleil et sol. Le grand baobab seul sert aussi au pictogramme de la tranche et au favicon.
- `banian_reel.py` : le banian d'après photos (variante `d`) : tronc cannelé, branches, racines aériennes, touffes.
- `arbres.py` : les arbres `a`, `b` et `c` (tronc, branches, racines aériennes, piliers).
- `crown.py` : la couronne (silhouette, feuilles de bord) et les arbres de Merkle de la version 1.
- `banyan.py` : outils de dessin partagés (bruit lisse, branche effilée, feuille) et graine du bloc de genèse.
- `typeset.py` : composition des textes en tracés avec HarfBuzz.
- `pdfwriter.py` : écriture du PDF en RVB ou en CMJN, taille de page exacte, tracés de détourage, images (le portrait, en CMJN dans le PDF d'impression).
- `auteur.jpg` : portrait de l'auteur (1 024 px). Le script le recadre en carré sur le visage (819 px : 798 ppp sur le broché, 603 ppp sur le relié). Il garde les vraies couleurs de la photo et ne remplace que le fond bleu, détouré, par un aplat Forêt. Près du fond, en haut des cheveux et sur le t-shirt, les pixels plus bleus que rouges reprennent le brun des cheveux, ou un gris neutre s'ils sont clairs, à luminosité égale : les reflets bleus du fond d'origine disparaissent, le visage et les yeux ne changent pas. Dans le PDF d'impression, le portrait passe en CMJN avec le profil FOGRA39, limité à 240 % d'encre.
- `quatrieme.md` : texte de la quatrième de couverture.

## Syntaxe de `quatrieme.md`

| Ligne | Rôle |
|---|---|
| `# …` | Accroche, en tête |
| `> ## …` puis `> - …` | Carte Crête : intitulé et puces en Forêt, texte en Encre |
| `> TERME \| Catégorie` puis `>> …` | Carte Crête d'une entrée : terme, catégorie, version courte de la définition (non utilisée en 2027) |
| `## …` | Intertitre |
| `- …` | Puce |
| `![](auteur.jpg) …` | Bloc auteur : portrait carré, texte à sa droite, puis pandul.fr |
| paragraphe contenant « GitHub » | Suivi de l'adresse du dépôt en gras |
| dernier paragraphe | Pied, à gauche du code-barres : la licence, puis l'adresse du site (`SITE` dans `build.py`) et celle du dépôt (coupée sur ses « / » si besoin) |
