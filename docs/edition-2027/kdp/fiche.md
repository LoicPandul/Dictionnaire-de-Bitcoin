# Fiche KDP — Dictionnaire de Bitcoin, édition 2027

Valeurs à saisir dans KDP, pour deux livres imprimés (le complet et le poche « essentiel ») et leurs deux ebooks. Les nombres d'entrées et de pages sont ceux des fichiers construits le 23 décembre 2026 : les mettre à jour après toute nouvelle construction.

## Métadonnées

| Champ KDP | Valeur |
|---|---|
| Langue | Français |
| Titre | Dictionnaire de Bitcoin |
| Sous-titre | complet : Tout le vocabulaire technique de Bitcoin ; poche : L'essentiel en définitions courtes (les mêmes que sur les couvertures, KDP l'exige) |
| Numéro d'édition | 2 (la première édition est celle de 2026) |
| Auteur | Loïc Morel |
| Contributeurs | aucun (les contributeurs GitHub sont remerciés dans le livre) |
| Public | adulte : non ; « contenu pour un public adulte » : non |
| ISBN | un par livre imprimé, à attribuer : ceux de l'édition 2026 ne resservent pas ([règle KDP](https://kdp.amazon.com/en_US/help/topic/G201834170)). Une fois connus, les reporter dans `templates/fr/legal.yaml` (`isbn_paperback`, `isbn_pocket`) et reconstruire les livres pour les imprimer dans la page légale. Ebooks : pas d'ISBN |
| Date de publication | celle de la mise en ligne (ne pas en saisir une à l'avance) |

## Description (4 000 caractères au plus ; saisie en texte simple, KDP accepte quelques balises HTML)

### Broché complet (7 × 10 po, couleur standard, 572 pages)

> Bitcoin a son vocabulaire : UTXO, mempool, Taproot, HTLC, preuve de travail, *seed*, Lightning. Ce dictionnaire le définit, terme par terme, sans jargon inutile et sans promesse marketing.
>
> Chaque terme technique a une définition développée, qui explique le fonctionnement pas à pas avec des exemples concrets, des schémas en couleur et l'histoire de chaque mécanisme.
>
> Le livre réunit cinq parties :
>
> - le dictionnaire technique, 1 092 entrées : protocole, transactions, mempool, minage, portefeuilles et clés, cryptographie, confidentialité, Lightning Network, Ark, Liquid, RGB, ecash, informatique quantique ;
> - les entreprises, applications et logiciels de l'écosystème, 200 entrées ;
> - 48 personnes qui ont fait Bitcoin et ses précurseurs : cypherpunks, cryptographes, économistes, développeurs ;
> - une chronologie de 163 événements, de la cryptographie à clé publique de 1976 à aujourd'hui ;
> - les spécifications : 220 BIP, 13 BOLT et 15 bLIP, avec leur statut et un résumé en français.
>
> Les définitions s'appuient sur les sources primaires : le code de Bitcoin Core, les BIP, les spécifications des protocoles et les discussions des développeurs.
>
> Le dictionnaire est un projet ouvert, publié en accès libre sur GitHub sous licence CC BY-NC-SA 4.0 (les logos de tiers en sont exclus et portent leur crédit). Acheter le livre imprimé, c'est soutenir son auteur, Loïc Morel (pandul.fr), et la suite de ce travail.

### Poche « essentiel » (5 × 8 po, noir et blanc, 276 pages)

> Bitcoin a son vocabulaire : UTXO, mempool, Taproot, HTLC, preuve de travail, *seed*, Lightning. Cette édition de poche le résume en définitions courtes, une ou deux phrases par terme, pour comprendre vite et garder le livre sous la main.
>
> Elle réunit les 1 092 termes du dictionnaire technique et les 200 entrées des entreprises, applications et logiciels de l'écosystème. Les définitions développées, les personnes, la chronologie et les spécifications se trouvent dans l'édition complète.
>
> Le dictionnaire est un projet ouvert, publié en accès libre sur GitHub sous licence CC BY-NC-SA 4.0 (les logos de tiers en sont exclus et portent leur crédit). Acheter le livre imprimé, c'est soutenir son auteur, Loïc Morel (pandul.fr), et la suite de ce travail.

Les ebooks reprennent la description de leur édition.

## Mots-clés (7 cases, 50 caractères chacune)

1. dictionnaire bitcoin français
2. lexique bitcoin blockchain
3. vocabulaire technique bitcoin
4. lightning network explication
5. portefeuille bitcoin clé privée
6. minage et preuve de travail
7. comprendre bitcoin débutant

Pas de nom de marque tierce ni de mot trompeur (« gratuit », « best-seller ») : KDP les refuse.

## Catégories (3 au plus, à choisir dans l'arborescence KDP d'Amazon.fr)

Les libellés exacts dépendent de l'arborescence affichée par KDP ; viser, par ordre de préférence :

1. Informatique et Internet › Sécurité informatique › Cryptographie
2. Économie et finance › Monnaie (ou Banque, monnaie et finance)
3. Dictionnaires et encyclopédies › Dictionnaires techniques et spécialisés

## Prix conseillés

### Règles et barèmes (aide KDP, lue le 23 décembre 2026)

- **Coût d'impression du complet**, couleur standard, grand format (plus de 6,12 × 9 po), marchés en euros : 0,75 € par livre + 0,035 € par page, de 72 à 600 pages ([coûts d'impression](https://kdp.amazon.com/fr_FR/help/topic/G201834340)). Le fond perdu et la finition de la couverture ne changent rien au coût.
- **Coût d'impression du poche**, noir et blanc, papier blanc, format standard, marchés en euros : 0,75 € par livre + 0,012 € par page, de 110 à 828 pages (même page).
- **Redevance papier** : (taux × prix public hors taxe) − coût d'impression. Le taux est de 60 % à partir de 9,99 € hors taxe, de 50 % en dessous, de 40 % en distribution étendue ([redevances](https://kdp.amazon.com/en_US/help/topic/G201834330)).
- **TVA papier** : le prix saisi dans KDP est hors taxe. Amazon ajoute la TVA du pays, 5,5 % en France, et la redevance se calcule sur le prix hors taxe ([TVA et prix du papier](https://kdp.amazon.com/en_US/help/topic/GPQL5W3J6WNRCZTV)).
- **Ebook** : le prix saisi comprend la TVA (5,5 % en France). L'option 70 % demande un prix de 2,69 € à 12,99 € ([prix des ebooks](https://kdp.amazon.com/en_US/help/topic/G200634560)). Redevance : 70 % × (prix hors taxe − frais de livraison), avec 0,12 € par Mo sur Amazon.fr ([barème des ebooks](https://kdp.amazon.com/en_US/help/topic/G200634500)).

### Coût d'impression et prix plancher

| Livre | Pages | Coût d'impression | Prix minimum hors taxe (KDP) | Avec la TVA à 5,5 % |
|---|---|---|---|---|
| Complet (couleur standard, 7 × 10 po) | 572 | 0,75 + 0,035 × 572 = 20,77 € | 20,770 ÷ 0,60, arrondi au centime supérieur : 34,62 € | 36,52 € |
| Essentiel (noir et blanc, 5 × 8 po) | 276 | 0,75 + 0,012 × 276 = 4,06 € | 4,062 ÷ 0,50, arrondi au centime supérieur : 8,13 € | 8,58 € |

La couleur premium, au même nombre de pages, coûterait 41,65 € par exemplaire.

### Propositions de prix et redevance (Amazon.fr)

| Livre | Prix public, TVA comprise | Prix hors taxe à saisir | Redevance par exemplaire |
|---|---|---|---|
| Complet | 45,00 € | 42,65 € | 0,60 × 42,65 − 20,77 = 4,82 € |
| **Complet** | **49,00 €** | 46,45 € | 0,60 × 46,45 − 20,77 = **7,10 €** |
| Complet | 55,00 € | 52,13 € | 0,60 × 52,13 − 20,77 = 10,51 € |
| Essentiel | 12,90 € | 12,23 € | 0,60 × 12,23 − 4,06 = 3,28 € |
| **Essentiel** | **14,90 €** | 14,12 € | 0,60 × 14,12 − 4,06 = **4,41 €** |
| Essentiel | 16,90 € | 16,02 € | 0,60 × 16,02 − 4,06 = 5,55 € |

| Ebook | Prix public à saisir, TVA comprise | Prix hors taxe | Redevance (option 70 %) |
|---|---|---|---|
| **Complet (8,1 Mo)** | **9,99 €** | 9,47 € | 0,70 × (9,47 − 0,97) = **5,95 €** |
| Complet (8,1 Mo) | 12,99 € | 12,31 € | 0,70 × (12,31 − 0,97) = 7,94 € |
| **Essentiel (0,7 Mo)** | **4,99 €** | 4,73 € | 0,70 × (4,73 − 0,08) = **3,26 €** |

Les lignes en gras sont une proposition ; le prix reste à décider. Le poids de l'ebook est celui de l'EPUB : KDP affiche le sien après conversion.

- **Distribution étendue** (40 %) : le prix hors taxe doit couvrir le coût d'impression, soit au moins 51,93 € pour le complet (54,79 € avec la TVA) et 10,16 € pour l'essentiel (10,72 €). Aux prix proposés, elle est fermée au complet et rapporterait 1,59 € par poche.
- **Marchés sans couleur standard** : l'aide KDP ne donne aucun barème pour Amazon.com.au et la dit indisponible sur Amazon.co.jp. Le complet n'y serait pas vendu en papier.
- **Prix unique du livre** : en France, le prix public est le même chez tous les libraires ; celui du complet vaut aussi pour la vente hors d'Amazon.

## Questions ouvertes pour Loïc

- ISBN 2027 : deux, un par livre imprimé. Gratuits chez KDP (utilisables sur Amazon seulement, éditeur « Independently published ») ou propres.
- Prix définitifs des deux livres imprimés et des deux ebooks.
