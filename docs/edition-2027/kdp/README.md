# Publication Amazon KDP — édition 2027

Dossier de publication du *Dictionnaire de Bitcoin*, édition 2027, pour Kindle (ebook) et broché. Deux livres imprimés : le complet (broché en couleur standard) et le poche « essentiel » (broché en noir et blanc). Loïc publie lui-même : rien n'est envoyé à Amazon depuis ce dépôt.

Fiche des livres (titre, description, mots-clés, catégories, prix) : [fiche.md](fiche.md) pour le français, [fiche-en.md](fiche-en.md) pour l'anglais. Les fichiers et les réglages propres au livre anglais sont dans la partie 7.

Les règles et barèmes KDP cités ici ont été lus sur les pages d'aide de KDP le 23 décembre 2026 ; ces pages ne sont pas datées. **Le calculateur de redevances et l'onglet « Droits et tarification » de KDP font foi** : vérifier chaque prix dans l'interface avant de publier.

## 1. Fichiers à produire

```bash
python3 scripts/main.py check                                       # zéro erreur avant tout
python3 scripts/main.py build --edition complete                    # imprimé, écran et EPUB
python3 scripts/main.py build --edition essentiel --format pdf,epub
uv run design/couverture/build.py                                   # couvertures, tranche au nombre de pages réel
```

| Fichier | Usage KDP |
|---|---|
| `build/complete/dictionnaire-de-bitcoin.pdf` | intérieur du broché complet (7 × 10 po, fond perdu, couleur standard, PDF CMJN, 571 pages, comptées 572 : KDP arrondit au nombre pair) |
| `design/couverture/export/couverture-2027-complet-cmjn.pdf` | sa couverture (tranche de 1,288 po, soit 32,7 mm) |
| `build/essentiel/dictionnaire-de-bitcoin-essentiel.pdf` | intérieur du poche « essentiel » (5 × 8 po, fond perdu, noir et blanc, 276 pages) |
| `design/couverture/export/couverture-2027-essentiel-cmjn.pdf` | sa couverture (tranche de 0,622 po, soit 15,8 mm) |
| `build/complete/dictionnaire-de-bitcoin.epub` | ebook Kindle du complet (8,1 Mo) |
| `build/essentiel/dictionnaire-de-bitcoin-essentiel.epub` | ebook Kindle de l'essentiel (0,7 Mo) |
| `design/couverture/export/couverture-2027-<livre>-kindle.jpg` | couverture de chaque ebook (1 600 × 2 560 px) |

`build/complete/dictionnaire-de-bitcoin-ecran.pdf` est le PDF à lire à l'écran : il ne va pas chez KDP. Les couvertures `-licence-ouverte-` sont une variante du pied de quatrième (voir [`design/couverture/README.md`](../../../design/couverture/README.md)).

## 2. Règles KDP et état des fichiers

| Règle KDP | Source | Complet | Essentiel |
|---|---|---|---|
| Pages : 72 à 600 en couleur standard, 24 à 828 en noir sur papier blanc | [formats](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6) | 572 | 276 |
| Fond perdu : page de 0,125 po plus large et de 0,25 po plus haute que la coupe | [formats](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6) | 7,125 × 10,25 po | 5,125 × 8,25 po |
| Marge intérieure minimale selon les pages | [formats](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6) | 19,1 mm (501 à 700 pages) : 20 mm | 12,7 mm (151 à 300 pages) : 16,2 mm |
| Marges extérieures : 0,375 po (9,6 mm) au moins avec fond perdu | [formats](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6) | contrôlé à la construction | contrôlé à la construction |
| Polices intégrées | [manuscrit](https://kdp.amazon.com/en_US/help/topic/G201857950) | toutes | toutes |
| Texte à 7 pt au moins | [manuscrit](https://kdp.amazon.com/en_US/help/topic/G201857950) | texte à 7 pt au moins ; seuls des exposants et des indices (« 1er », formules) sont plus petits | texte courant à 9 pt ; seuls des exposants (« 1er ») sont plus petits |
| Images à 300 ppp au moins | [manuscrit](https://kdp.amazon.com/en_US/help/topic/G201857950) | schémas vectoriels ; 6 logos à 592 ppp au moins | aucune image matricielle |
| Ni signet, ni annotation, ni métadonnée, ni transparence, ni protection | [manuscrit](https://kdp.amazon.com/en_US/help/topic/G201857950) | retirés à la construction | retirés à la construction |
| Moins de 650 Mo | [manuscrit](https://kdp.amazon.com/en_US/help/topic/G201857950) | 8,1 Mo | 1 Mo |
| Couverture : un PDF d'une page, tranche de pages × 0,002252 po | [couverture](https://kdp.amazon.com/en_US/help/topic/G201953020), [calculateur](https://kdp.amazon.com/cover-calculator) | 15,538 × 10,25 po | 10,872 × 8,25 po |
| Couverture d'ebook : JPEG RVB, 1 600 × 2 560 px, moins de 50 Mo | [ebook](https://kdp.amazon.com/en_US/help/topic/G200645690) | conforme | conforme |
| EPUB valide | epubcheck 5.4.0 | 0 erreur | 0 erreur |

Un changement de contenu qui fait varier le nombre de pages change la tranche et le coût d'impression : reconstruire les couvertures et refaire le tableau de la fiche.

Avant l'envoi des ebooks, ouvrir chaque EPUB dans **Kindle Previewer** (gratuit, Amazon) et contrôler une page avec formules, une avec tableau, une avec schéma, et la table des matières.

## 3. Ebooks Kindle

Deux ebooks, un par édition (complet et essentiel). Pour chacun :

1. Bibliothèque KDP → Créer → eBook Kindle.
2. Détails : reprendre [fiche.md](fiche.md) (langue français, titre, sous-titre, édition, auteur, description, mots-clés, catégories). « Numéro d'édition » : voir la fiche.
3. Droits de publication : « Je détiens les droits d'auteur ». Le texte est sous licence CC BY-NC-SA 4.0 et Loïc en est l'auteur : il peut le vendre lui-même. Les 6 logos de tiers du livre sont conservés : chacun porte un crédit sous l'image et est exclu de la licence dans `LICENSE.md` (voir PLAN.md, « Droits sur les logos et les captures d'écran »).
4. **KDP Select : ne pas s'inscrire.** Select exige l'exclusivité de l'ebook sur Amazon, alors que le PDF et l'EPUB sont gratuits sur GitHub. Pour la même raison, Amazon peut aligner le prix de l'ebook sur la version gratuite ([barème des ebooks](https://kdp.amazon.com/en_US/help/topic/G200634500)).
5. Contenu : DRM non (cohérent avec la licence ouverte), fichier EPUB de l'édition, couverture 1 600 × 2 560 px. Lancer l'aperçu en ligne.
6. Tarification : voir la fiche (option 70 %, prix entre 2,69 € et 12,99 € pour la zone euro).
7. Publier. Délai de mise en ligne annoncé par KDP : jusqu'à 72 heures.

## 4. Broché complet

1. Créer → Livre broché, ou « Associer » à la fiche ebook pour partager titre et description.
2. ISBN : KDP n'accepte pas le même ISBN pour une nouvelle édition au contenu très changé ([règle](https://kdp.amazon.com/en_US/help/topic/G201834170)). Prendre l'ISBN gratuit de KDP ou un ISBN propre (question ouverte dans la fiche), le reporter dans `templates/fr/legal.yaml` (`isbn_paperback`) et reconstruire le livre. Tant que le champ est vide, la page légale n'imprime aucun ISBN.
3. Impression : **couleur standard**, papier blanc, format 7 × 10 po (17,78 × 25,4 cm), **avec fond perdu**. Le type d'encre ne se change plus après la publication. Couverture brillante.
4. Intérieur : `build/complete/dictionnaire-de-bitcoin.pdf`. Couverture : `couverture-2027-complet-cmjn.pdf`, sans code-barres : KDP pose le sien dans la place réservée.
5. Lancer le vérificateur en ligne, puis commander **une épreuve** avant de publier : la Mandarine de l'écran sort de la gamme CMJN, et le rendu des schémas en couleur standard se juge sur le papier.
6. Tarification et distribution étendue : voir la fiche.

## 5. Poche « essentiel »

Même procédure que le broché complet, avec `build/essentiel/dictionnaire-de-bitcoin-essentiel.pdf`, `couverture-2027-essentiel-cmjn.pdf`, son propre ISBN (`isbn_pocket`) et ces réglages d'impression : **noir et blanc**, papier blanc, format 5 × 8 po (12,7 × 20,32 cm), **avec fond perdu**.

## 6. Après publication

- Mettre à jour les liens d'achat du `README.md` et le badge de version.
- Remplacer, si Loïc le décide, les PDF de la racine du dépôt par les PDF 2027 et publier une *release* GitHub avec PDF et EPUB.
- Vérifier chaque fiche Amazon (aperçu « Feuilleter », catégories retenues, prix dans chaque marché).

## 7. Livre anglais

*Bitcoin Dictionary*, première édition en anglais : les mêmes deux livres imprimés et les mêmes deux ebooks, avec les mêmes formats et les mêmes réglages d'impression. Les parties 3 à 6 valent aussi pour lui, avec la fiche [fiche-en.md](fiche-en.md).

```bash
python3 scripts/main.py sync --strict                               # aucune traduction en retard
python3 scripts/main.py build --lang en                             # les deux livres, dans build/en/
uv run design/couverture/build.py --lang en                         # couvertures, tranche au nombre de pages réel
```

| Fichier | Usage KDP |
|---|---|
| `build/en/complete/bitcoin-dictionary.pdf` | intérieur du broché complet (537 pages, comptées 538 : KDP arrondit au nombre pair) |
| `design/couverture/export/en/couverture-2027-en-complet-cmjn.pdf` | sa couverture (tranche de 1,212 po, soit 30,8 mm) |
| `build/en/essentiel/bitcoin-dictionary-essentials.pdf` | intérieur du poche « essentiel » (264 pages) |
| `design/couverture/export/en/couverture-2027-en-essentiel-cmjn.pdf` | sa couverture (tranche de 0,595 po, soit 15,1 mm) |
| `build/en/complete/bitcoin-dictionary.epub` | ebook Kindle du complet (7,9 Mo) |
| `build/en/essentiel/bitcoin-dictionary-essentials.epub` | ebook Kindle de l'essentiel (0,6 Mo) |
| `design/couverture/export/en/couverture-2027-en-<livre>-kindle.jpg` | couverture de chaque ebook (1 600 × 2 560 px) |

`build/en/complete/bitcoin-dictionary-ecran.pdf` est le PDF à lire à l'écran.

| Règle KDP (sources : partie 2) | Complet | Essentiel |
|---|---|---|
| Pages : 72 à 600 en couleur standard, 24 à 828 en noir sur papier blanc | 538 | 264 |
| Page avec fond perdu | 7,125 × 10,25 po | 5,125 × 8,25 po |
| Marge intérieure minimale selon les pages | 19,1 mm (501 à 700 pages) : 20 mm | 12,7 mm (151 à 300 pages) : 16,2 mm |
| Texte à 0,375 po (27 pt) au moins de la coupe | 27,4 pt au plus près | 27,2 pt au plus près |
| Polices intégrées | toutes | toutes |
| Texte à 7 pt au moins | seuls des exposants et des indices sont plus petits | aucun caractère plus petit |
| Images à 300 ppp au moins | schémas vectoriels ; logos à 592 ppp au moins | aucune image matricielle |
| Ni signet, ni annotation, ni métadonnée, ni transparence, ni protection | retirés à la construction | retirés à la construction |
| Moins de 650 Mo | 7,9 Mo | 0,7 Mo |
| Couverture : un PDF d'une page, tranche de pages × 0,002252 po | 15,462 × 10,25 po | 10,845 × 8,25 po |
| Couverture d'ebook : JPEG RVB, 1 600 × 2 560 px, moins de 50 Mo | conforme | conforme |
| EPUB valide (epubcheck 5.4.0) | 0 erreur | 0 erreur |

Dans KDP, trois réglages changent :

- **Langue** : English. **Marché principal** : Amazon.com.
- **ISBN** : les ISBN gratuits de KDP, un par livre imprimé, distincts de ceux du livre français. La page légale n'en imprime aucun pour l'instant. KDP les attribue à la création de chaque livre ; pour les imprimer, les reporter ensuite dans `templates/en/legal.yaml` et reconstruire les livres.
- **Traduction** : KDP demande l'auteur et le traducteur dans les contributeurs ([règle](https://kdp.amazon.com/en_US/help/topic/G201097560)).
