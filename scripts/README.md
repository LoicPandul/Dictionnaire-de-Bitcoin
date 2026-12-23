# Scripts et génération

Les scripts Python valident le contenu du dépôt et génèrent le livre, en PDF à imprimer et en
EPUB, en français ou en anglais, pour deux éditions décrites dans `templates/editions.yaml` :

| Édition | Contenu | PDF imprimé (Amazon KDP, broché) |
|---|---|---|
| `complete` | définitions développées, personnes, chronologie, BIP, BOLT et bLIP | 7 × 10 po, intérieur couleur, fond perdu, papier blanc |
| `essentiel` | définitions courtes des parties technique et écosystème | 5 × 8 po (poche), intérieur noir et blanc, fond perdu |

Chaque édition sort en trois formats, à choisir avec `--format` :

| Format | Fichier | Usage |
|---|---|---|
| `pdf` | `<nom>.pdf` | impression : pages au format fini plus le fond perdu, marges alternées, sans couverture |
| `ecran` | `<nom>-ecran.pdf` | lecture à l'écran : couverture, format fini, marges égales, retour au sommaire et à l'index sur chaque page |
| `epub` | `<nom>.epub` | liseuses et téléphones |

## Mise en page

Le format vient de la clé `format` de l'édition (`couleur` par défaut, ou `poche`), le millésime de
`year`, la première de couverture des versions numériques de `cover`. Les réglages communs (polices,
couleurs, intervalles, en-têtes) sont dans `templates/livre/preambule.tex` pour les PDF et dans
`templates/livre/epub.css` pour l'EPUB ; les dimensions de chaque format sont en tête de
`generators/pdf_generator.py`.

- **Trouver un terme** : les mots vedettes de la page en titre courant, un onglet au bord de chaque
  page (lettre, année ou numéro de BIP), un sommaire d'une page en tête, un index général et un
  index par catégorie en fin de volume. Les titres anglais des définitions entrent dans l'index
  général, les renvois « Voir aussi » donnent la page. Le PDF à lire à l'écran a des signets
  jusqu'à l'entrée ; celui à imprimer n'a ni signet, ni lien, ni métadonnée, que KDP refuse.
- **EPUB** : la même matière sans numéros de page. La table des matières descend jusqu'à l'entrée,
  chaque lettre s'ouvre sur une barre alphabétique et une ligne « Cité par » donne les renvois
  inverses. La feuille de style n'impose ni couleur de texte ni fond : la liseuse garde les siens.
- **Charte 2027** : polices Archivo et Atkinson Hyperlegible Mono (`assets/fonts/`), couleurs en
  recettes CMJN dans le livre couleur (Forêt pour les titres, les mots vedettes et les renvois,
  Mandarine pour les filets et les onglets, texte courant en noir).
- **Schémas** : le livre couleur prend le SVG de chaque schéma, converti en PDF vectoriel par Chrome
  sans interface et ramené aux encres de la charte (cache dans `build/cache/schemas/`), à défaut le
  PNG couleur ; le poche prend les versions noir et blanc (`image-N-nb.pdf`).
- **Seuils KDP** : la marge intérieure est relevée si le nombre de pages le demande (19,1 mm de 501
  à 700 pages, 22,3 mm de 701 à 828), et `build` signale un livre hors des 24 à 828 pages acceptées.
  Le papier couleur standard, moins cher que le premium, s'arrête à 600 pages.
- **Marges** : `build` mesure chaque PDF page par page et échoue, sans livrer le fichier, si un texte,
  une image ou un trait se trouve à moins de 0,375 po (27 pt) de la coupe. Seuls passent les aplats à
  fond perdu, la couverture et, dans le PDF à lire à l'écran, la navigation de la marge. Le même
  contrôle se lance sur un PDF déjà construit :
  `python3 -m scripts.generators.marges build/complete/dictionnaire-de-bitcoin.pdf`.

Dans `templates/<langue>/introduction.md`, un passage placé entre `<!-- pour: … -->` et
`<!-- fin -->` ne sort que dans l'édition (`complete`, `essentiel`) et le support (`pdf`, `epub`)
nommés ; deux étiquettes séparées par une espace doivent être vraies ensemble.

## Langues

`build --lang en` construit le livre anglais dans `build/en/<édition>/` ; sans l'option, c'est le
livre français. La mise en page est la même. Changent avec la langue :

- **les textes que les générateurs impriment** (« Voir aussi », « Sommaire », mois, statuts des BIP) :
  `templates/<langue>/textes.yaml`, mêmes clés et mêmes champs entre accolades dans chaque langue ;
- **les noms des parties, des catégories et des éditions** : `templates/en/book.yaml`, dont le
  français est dans `templates/parts.yaml`, `categories.yaml` et `editions.yaml` ;
- **la note de l'auteur, les remerciements et les mentions légales** : `introduction.md`,
  `contributors.md` et `legal.yaml` de `templates/<langue>/` ;
- **le contenu** : `definitions/<langue>/`, `chronologie/<langue>/` et `specifications/<langue>/`.
  La catégorie, les renvois et les crédits viennent de l'entrée française ;
- **la typographie** : césure, guillemets, espaces devant la ponctuation, séparateur des milliers,
  ordre des dates. Les sources anglaises gardent des guillemets et des apostrophes droits, le livre
  les imprime courbes.

L'index général réunit les titres anglais et leurs équivalents français, dans les deux livres. Une
entrée sans traduction ne sort pas dans le livre anglais ; `build` les énumère. `check` refuse un
texte présent dans une langue et absent de l'autre.

## Prérequis

- Python 3.10 ou plus récent, et les dépendances : `pip install -r scripts/requirements.txt`
- Un moteur LaTeX pour les PDF, au choix :
  - `xelatex` (TeX Live ou MiKTeX), utilisé en priorité s'il est installé ;
  - [Tectonic](https://tectonic-typesetting.github.io/), un moteur XeTeX autonome qui s'installe
    sans droits administrateur : déposez le binaire dans `.tools/bin/tectonic` (dossier ignoré par git).
- Chrome ou Chromium (facultatif) pour les schémas vectoriels du livre couleur : commande
  `google-chrome` ou `chromium`, Chromium de Playwright, ou chemin donné par `CHROME_PATH`.
  Sans lui, le livre couleur prend les PNG couleur des schémas.
- [epubcheck](https://github.com/w3c/epubcheck) pour valider l'EPUB (Java) : décompressez l'archive
  dans `.tools/` (`.tools/epubcheck-5.4.0/epubcheck.jar`), ou installez la commande `epubcheck`.

`python3 scripts/main.py info` indique les outils trouvés.

## Commandes

```bash
python3 scripts/main.py check                     # tout valider, sans rien modifier
python3 scripts/main.py fix                       # corrections automatiques (listes, renvois invalides)
python3 scripts/main.py build                     # toutes les éditions, tous les formats
python3 scripts/main.py build --edition complete --format pdf,ecran,epub
python3 scripts/main.py build --lang en           # le livre anglais, dans build/en/
python3 scripts/main.py index                     # INDEX.md
python3 scripts/main.py stats                     # stats.md et badge du README
python3 scripts/main.py sync                      # état de la traduction anglaise (voir docs/traduction.md)
python3 scripts/main.py sync --list "en retard"   # traductions à mettre à jour
python3 scripts/main.py sync --mark <slug>        # enregistrer qu'une traduction est à jour
```

Sans argument, `python3 scripts/main.py` ouvre un menu.

`build` lance d'abord `check` et s'arrête en cas d'erreur (`--force` pour passer outre). Les
fichiers sortent dans `build/<édition>/` (ignoré par git), ou `build/en/<édition>/` pour l'anglais,
avec les sources LaTeX dans `tex/` et le rapport d'epubcheck à côté de chaque EPUB.

## Ce que vérifie `check`

- **Métadonnées** : UUID et slugs uniques, dossier = slug, titres en majuscules, catégorie connue,
  renvois vers des UUID existants, images déclarées et présentes. Une image de `assets:` n'a que
  trois champs : `filename`, et pour une image de tiers (logo, capture) `credit` et sa traduction
  `credit_en`, chacun sur une ligne de 200 caractères au plus ; ce crédit s'imprime en petit sous
  l'image, dans le PDF et l'EPUB.
- **Versions courtes** : chaque `definition.md` a sa `courte.md` (et inversement), qui tient en une
  ou deux phrases et 45 mots au plus, sans liste, image, formule, lien, gras ni titre.
- **Markdown** : listes et citations au format du dépôt.
- **Spécifications** (`specifications/fr/*.yaml`) : champs obligatoires, résumés de 60 mots au plus,
  liens vers des entrées existantes.
- **Chronologie** (`chronologie/fr/*.yaml`) : dates ISO, au moins deux sources par événement,
  renvois existants, un fichier par année.
- **Écriture des nombres** (textes français, schémas compris) : une espace avant `%`, et une espace
  des milliers devant une unité (« 2 016 blocs »). Un nombre collé sans unité n'est pas signalé :
  rien ne le distingue d'une année ou d'un numéro.
- **Traductions** (`definitions/en/`) : métadonnées et trace de la source (`source_*`), version
  courte, markdown, images ; une traduction dont la source a disparu est une erreur. Une ligne
  `[INFO]` donne l'état de la synchro ; une traduction en retard n'est pas une erreur (`sync
  --strict` pour l'exiger).
- **Textes du livre dans chaque langue** (`templates/<langue>/`) : mêmes clés, mêmes champs, et un nom
  pour chaque partie, catégorie et édition.

## Organisation

| Dossier | Rôle |
|---|---|
| `core/` | modèle : définitions, taxonomie (parties et catégories), spécifications, chronologie, livre |
| `generators/` | PDF (`pdf_generator.py`, conversion markdown dans `latex.py`), EPUB (`epub_generator.py`), INDEX.md, stats.md |
| `generators/reperes.py` | ce qui sert à s'y retrouver, commun au PDF et à l'EPUB : onglets, entrées d'index, renvois inverses, dates |
| `generators/typographie.py` | espaces insécables, apostrophes et guillemets, communs au PDF et à l'EPUB |
| `generators/images.py` | images recadrées, converties et mises en cache pour chaque format |
| `validators/` | métadonnées, versions courtes, markdown, spécifications, chronologie, nombres et traductions |
| `core/langue.py` | langue du livre : textes, dates, nombres, mentions légales |
| `core/translations.py` | empreintes, paires français / anglais, statuts de synchro |
| `migrations/` | scripts de rangement à usage unique (`structure_bilingue.py`, voir docs/structure.md) |
