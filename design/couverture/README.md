# Couvertures de l'édition 2027

Les couvertures sont générées par un script : l'Allée des baobabs au couchant, en palette Mandarine, Forêt et Crête. Le soleil est bas au bout du chemin, les baobabs de Grandidier (*Adansonia grandidieri*) sont à contre-jour, et le titre se lit en Crête dans le sol sombre du premier plan. L'horizon file sans interruption de la quatrième à la première, tranche comprise.

L'édition 2027 a deux livres, et leurs premières se répondent en miroir : le grand baobab est à gauche sur le gros broché, à droite sur le poche.

| Livre | Coupe | Intérieur | Pages | Dos |
|---|---|---|---|---|
| `complet` | 7 × 10 po | couleur premium | 730 | 1,7133 po (43,52 mm) |
| `essentiel` | 5 × 8 po | noir et blanc, papier blanc | 302 | 0,6801 po (17,27 mm) |

## Régénérer

```bash
uv run design/couverture/build.py                                         # tout, dans export/
uv run design/couverture/build.py --pages-complet 744 --pages-essentiel 310
uv run design/couverture/build.py --seulement essentiel --pieces jaquette
```

- `--pages-complet`, `--pages-essentiel` : nombre de pages de l'intérieur, qui fixe la largeur du dos. Sans ces options, le script lit les PDF de `build/` s'ils existent, sinon il prend les valeurs du tableau. Il affiche toujours la source retenue.
- `--seulement complet|essentiel` : un seul livre.
- `--pieces` : `jaquette`, `premiere`, `ebook`, `site`, séparées par des virgules (tout par défaut).
- `--scene couchant|geant|gravure` : l'exécution de la première. `couchant` est celle des livres. `geant` dessine un seul baobab monumental sur un ciel Forêt ; `gravure`, la même allée en taille-douce dans un cadre.
- `--sortie DOSSIER` : dossier de sortie (`design/couverture/export/` par défaut).

Dépendances : [uv](https://docs.astral.sh/uv/), qui installe les bibliothèques Python à la volée, et `pdftoppm`, `pdfinfo` et `pdffonts` (poppler). Aucune police à installer : les textes sont convertis en tracés depuis `assets/fonts/Archivo-Variable.ttf`, donc les PDF n'en contiennent aucune. Les graines des arbres sont fixées : la même commande redonne exactement les mêmes fichiers.

## Fichiers produits (`export/`)

| Fichier | Usage |
|---|---|
| `couverture-2027-<livre>-cmjn.pdf` | Jaquette à plat pour l'imprimeur : CMJN, fond perdu de 0,125 po |
| `couverture-2027-<livre>.pdf`, `.png` | La même en RVB, pour l'écran (PNG à 150 ppp) |
| `couverture-2027-<livre>-gabarit.png` | Contrôle : coupe et plis en cyan, zones sûres en pointillé, encre des textes en rose, code-barres en blanc |
| `couverture-2027-<livre>-premiere.pdf` | La première seule, à la coupe du livre : page de couverture du PDF numérique |
| `couverture-2027-<livre>-ebook.jpg` | Couverture de l'EPUB et de l'ebook Kindle, 1 600 × 2 560 px |
| `couverture-2027-partage.png` | Image de partage du site (Open Graph), 1 200 × 630 px |
| `favicon.svg`, `favicon-32.png`, `-180.png`, `-512.png` | Icône du site |
| `dimensions.json` | Cotes, nombre de pages, papier et chiffres utilisés pour chaque jaquette |

## Contrôles

Le script s'arrête en erreur si l'un de ces points n'est pas tenu :

- chaque texte de la première et de la quatrième reste à 0,25 po de la coupe et des plis, soit deux fois le minimum de KDP ; sur la tranche, à 0,0625 po des plis au moins ;
- rien n'entre dans la zone du code-barres (2 × 1,2 po, à 0,25 po du dos et du bas). KDP y imprime l'ISBN lui-même : la couverture n'en porte aucun ;
- le fond couvre tout le fond perdu et la page a la taille calculée ;
- le PDF ne contient aucune police et le portrait fait au moins 300 ppp ;
- aucune couleur ne dépasse 240 % d'encre.

La largeur du dos suit [l'aide de KDP](https://kdp.amazon.com/en_US/help/topic/G201953020) : pages × 0,002347 po en couleur premium, × 0,002252 po en noir et blanc sur papier blanc. Sous 0,35 po, le dos reste nu : ni texte ni arbre.

## Avant de publier

1. Construire les deux intérieurs, puis relancer le script : il lit le nombre de pages définitif.
2. Comparer `fichier_po` dans `dimensions.json` avec le gabarit téléchargé chez KDP.
3. Déposer le PDF CMJN et commander une épreuve : la Mandarine à l'écran sort de la gamme CMJN, l'écart se juge sur papier.

## Couleurs

| Nom | Écran | CMJN | Rôle |
|---|---|---|---|
| Mandarine | `#FD550A` | 0 / 75 / 100 / 0 | ciel, année |
| Halo | `#FF6A20` | 0 / 64 / 92 / 0 | halo du soleil |
| Abricot | `#FF7C38` | 0 / 54 / 80 / 0 | chemin |
| Braise | `#D83C06` | 0 / 88 / 100 / 12 | lointains |
| Crête | `#E0F354` | 15 / 0 / 80 / 0 | soleil, titre, cadre des nouveautés |
| Forêt | `#015D47` | 90 / 0 / 70 / 65 | sol, face éclairée des arbres |
| Canopée | `#0B2E25` | 80 / 0 / 65 / 95 | premier plan, arbres à contre-jour |
| Brume | `#F6F9E4` | 5 / 0 / 15 / 0 | textes sur le sol |
| Encre | `#0B231D` | 0 / 0 / 0 / 100 | textes sur le ciel |

## Sources

- `build.py` : formats, mise en page, contrôles, assemblage et exports.
- `scenes.py` : les trois exécutions de l'Allée : lumière, tailles des troncs, masses de feuillage, ombres, chemin, herbes. Les arbres calculés sont gardés dans `build/cache/couverture/`, ignoré par git.
- `grandidier.py` : le baobab de Grandidier, branche par branche.
- `portrait.py`, `auteur.jpg` : le portrait de l'auteur, en couleurs naturelles, dont seul le fond est remplacé par un aplat.
- `typeset.py` : composition des textes en tracés avec HarfBuzz.
- `pdfwriter.py` : écriture du PDF en RVB ou en CMJN.
- `quatrieme-complet.md`, `quatrieme-essentiel.md` : textes des quatrièmes.

### Textes de la quatrième

| Ligne | Rôle |
|---|---|
| `# …` | Accroche |
| `> ## …` puis `> - …` | Cadre des nouveautés : intitulé et puces |
| `![](auteur.jpg) …` | Portrait et présentation de l'auteur |
| dernier paragraphe | Licence, suivie des adresses du site et du dépôt |

Les chiffres ne s'écrivent pas à la main : `{definitions}`, `{courtes}`, `{schemas}`, `{specifications}`, `{evenements}`, `{annee_debut}` et `{annee_fin}` sont comptés dans le dépôt à chaque construction, puis arrondis vers le bas. Les sous-titres viennent de `templates/editions.yaml`.

## Version précédente

La première version de la couverture 2027 (un grand baobab en aplat, titre en Encre sur fond Mandarine) reste dans l'historique, sources et exports compris, au commit `d6650f7d` :

```bash
git worktree add ../couverture-precedente d6650f7d
```
