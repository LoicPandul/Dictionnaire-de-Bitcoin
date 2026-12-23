# Fiche KDP — Bitcoin Dictionary, édition 2027 (livre anglais)

Valeurs à saisir dans KDP pour la traduction anglaise : deux livres imprimés (le complet et le poche « essentiel ») et leurs deux ebooks. Les nombres d'entrées et de pages sont ceux des fichiers construits le 23 décembre 2026 : les mettre à jour après toute nouvelle construction. La marche à suivre, commune aux deux langues, est dans [README.md](README.md) ; la fiche du livre français est dans [fiche.md](fiche.md).

## Métadonnées

| Champ KDP | Valeur |
|---|---|
| Langue | English |
| Titre | Bitcoin Dictionary |
| Sous-titre | complet : The complete technical vocabulary of Bitcoin ; poche : The essentials in short definitions (les mêmes que sur les couvertures, KDP l'exige) |
| Numéro d'édition | 1 (première édition en anglais ; KDP demande 1 quand d'autres éditions doivent suivre, [règle](https://kdp.amazon.com/en_US/help/topic/GW7J4WEKBVU25YEC)) |
| Auteur | Loïc Morel |
| Traducteur | à renseigner dans les contributeurs : KDP demande de citer le traducteur et l'auteur d'une traduction ([règle](https://kdp.amazon.com/en_US/help/topic/G201097560)). Question ouverte, plus bas |
| Public | adulte : non ; « contenu pour un public adulte » : non |
| Marché principal | Amazon.com |
| ISBN | l'ISBN gratuit de KDP, un par livre imprimé, distinct de ceux du livre français. Il ne sert que chez KDP, et l'éditeur affiché est « Independently published » ([règle](https://kdp.amazon.com/en_US/help/topic/G201834170)). La page légale n'imprime aucun ISBN pour l'instant ; pour l'y mettre une fois attribué, le reporter dans `templates/en/legal.yaml` (`isbn_paperback`, `isbn_pocket`) et reconstruire les livres. Ebooks : pas d'ISBN |
| Date de publication | celle de la mise en ligne (ne pas en saisir une à l'avance) |

## Description (4 000 caractères au plus ; saisie en texte simple, KDP accepte quelques balises HTML)

### Broché complet (7 × 10 po, couleur standard, 538 pages)

> Bitcoin has its own vocabulary: UTXO, mempool, Taproot, HTLC, proof of work, seed, Lightning. This dictionary defines it, term by term, without needless jargon or marketing promises.
>
> Each technical term has a full definition that explains how it works step by step, with concrete examples, color diagrams, and the history behind each mechanism.
>
> The book brings together five parts:
>
> - the technical dictionary, 1,090 entries: protocol, transactions, mempool, mining, wallets and keys, cryptography, privacy, Lightning Network, Ark, Liquid, RGB, ecash, quantum computing;
> - the companies, applications, and software of the ecosystem, 200 entries;
> - 48 people who made Bitcoin and what came before it: cypherpunks, cryptographers, economists, developers;
> - a timeline of 163 events, from the public-key cryptography of 1976 to today;
> - the specifications: 220 BIPs, 13 BOLTs, and 15 bLIPs, each with its status and a summary.
>
> The definitions are based on primary sources: the Bitcoin Core code, the BIPs, the protocol specifications, and the discussions of the developers. The general index lists the English terms and their French equivalents.
>
> The dictionary is an open project, freely available on GitHub under the CC BY-NC-SA 4.0 license (third-party logos are excluded from it and carry their own credit). It was first written in French, as *Dictionnaire de Bitcoin*. Buying the printed book supports its author, Loïc Morel (pandul.fr), and the continuation of this work.

### Poche « essentiel » (5 × 8 po, noir et blanc, 264 pages)

> Bitcoin has its own vocabulary: UTXO, mempool, Taproot, HTLC, proof of work, seed, Lightning. This pocket edition sums it up in short definitions, one or two sentences per term, so you can understand quickly and keep the book within reach.
>
> It brings together the 1,090 terms of the technical dictionary and the 200 entries on the companies, applications, and software of the ecosystem. The full definitions, the people, the timeline, and the specifications are in the complete edition.
>
> The dictionary is an open project, freely available on GitHub under the CC BY-NC-SA 4.0 license (third-party logos are excluded from it and carry their own credit). It was first written in French, as *Dictionnaire de Bitcoin*. Buying the printed book supports its author, Loïc Morel (pandul.fr), and the continuation of this work.

Les ebooks reprennent la description de leur édition.

## Mots-clés (7 cases, 50 caractères chacune)

1. cryptocurrency glossary
2. blockchain terminology reference
3. lightning network explained
4. private keys and wallets guide
5. proof of work mining basics
6. cypherpunk history and cryptography
7. learn how digital money works

KDP demande de ne pas répéter les mots du titre, et refuse les marques de tiers et les mots trompeurs (« free », « best-seller ») ([règle](https://kdp.amazon.com/en_US/help/topic/G201298500)). D'où l'absence de « bitcoin » et de « dictionary », déjà dans le titre.

## Catégories (3 au plus, à choisir dans l'arborescence KDP d'Amazon.com)

Les libellés exacts dépendent de l'arborescence affichée par KDP ; viser, par ordre de préférence :

1. Computers & Technology › Security & Encryption › Cryptography
2. Business & Money › Economics › Money & Monetary Policy (ou Finance › Digital Currencies, si KDP la propose)
3. Reference › Dictionaries & Thesauruses (ou Computers & Technology › Reference › Dictionaries)

## Prix conseillés

### Règles et barèmes (aide KDP, lue le 23 décembre 2026)

- **Coûts d'impression** ([barème](https://kdp.amazon.com/en_US/help/topic/G201834340)), par livre puis par page :

| Marché | Part fixe | Page du complet (couleur standard, grand format) | Page du poche (noir, papier blanc, format standard) |
|---|---|---|---|
| Amazon.com | 1,00 $ | 0,0402 $ | 0,012 $ |
| Amazon.co.uk | 0,85 £ | 0,027 £ | 0,010 £ |
| Amazon.ca | 1,26 $ CA | 0,052 $ CA | 0,016 $ CA |
| Amazon.com.au | 2,42 $ AU | pas de couleur standard | 0,022 $ AU |
| zone euro | 0,75 € | 0,035 € | 0,012 € |

- **Redevance papier** ([barème](https://kdp.amazon.com/en_US/help/topic/G201834330)) : (taux × prix public hors taxe) − coût d'impression. Le taux est de 60 % à partir de 9,99 $, 7,99 £, 13,99 $ CA, 13,99 $ AU ou 9,99 €, de 50 % en dessous, de 40 % en distribution étendue.
- **Taxes papier** : le prix saisi est hors taxe partout ([prix du papier](https://kdp.amazon.com/en_US/help/topic/G8BKPU9AGVZSF9QF)). Au Royaume-Uni et en Irlande, le livre imprimé est à 0 % ([TVA](https://kdp.amazon.com/en_US/help/topic/GPQL5W3J6WNRCZTV)).
- **Ebook** : l'option 70 % demande un prix de 2,99 à 12,99 $, 1,77 à 12,99 £, 2,99 à 12,99 $ CA, 3,99 à 15,99 $ AU ou 2,69 à 12,99 € ([prix des ebooks](https://kdp.amazon.com/en_US/help/topic/G200634560)), et au moins 20 % sous le prix du livre imprimé. Redevance : 70 % × (prix hors taxe − livraison), avec 0,15 $, 0,10 £, 0,15 $ CA ou 0,15 $ AU par Mo ([barème des ebooks](https://kdp.amazon.com/en_US/help/topic/G200634500)). Le prix saisi pour l'Australie comprend la GST de 10 % ([GST](https://kdp.amazon.com/en_US/help/topic/G202169970)).

### Coût d'impression et prix plancher

| Livre | Marché | Coût d'impression | Prix minimum hors taxe (KDP) |
|---|---|---|---|
| Complet (538 pages) | Amazon.com | 1,00 + 0,0402 × 538 = 22,63 $ | 37,72 $ |
| Complet (538 pages) | Amazon.co.uk | 0,85 + 0,027 × 538 = 15,38 £ | 25,63 £ |
| Complet (538 pages) | Amazon.ca | 1,26 + 0,052 × 538 = 29,24 $ CA | 48,73 $ CA |
| Complet (538 pages) | zone euro | 0,75 + 0,035 × 538 = 19,58 € | 32,64 € |
| Essentiel (264 pages) | Amazon.com | 1,00 + 0,012 × 264 = 4,17 $ | 8,34 $ |
| Essentiel (264 pages) | Amazon.co.uk | 0,85 + 0,010 × 264 = 3,49 £ | 6,98 £ |
| Essentiel (264 pages) | Amazon.ca | 1,26 + 0,016 × 264 = 5,48 $ CA | 10,97 $ CA |
| Essentiel (264 pages) | Amazon.com.au | 2,42 + 0,022 × 264 = 8,23 $ AU | 13,99 $ AU |
| Essentiel (264 pages) | zone euro | 0,75 + 0,012 × 264 = 3,92 € | 7,84 € |

### Propositions de prix et redevance

Trois niveaux par marché ; la ligne en gras est la proposition, dans la même gamme que le livre français (49 € et 14,90 €). Ce sont des propositions : Loïc fixe les prix à l'envoi.

| Livre | Marché | Prix bas | **Prix proposé** | Prix haut |
|---|---|---|---|---|
| Complet | Amazon.com | 49,99 $ : redevance 7,37 $ | **54,99 $ : redevance 10,37 $** | 59,99 $ : redevance 13,37 $ |
| Complet | Amazon.co.uk | 36,99 £ : redevance 6,82 £ | **39,99 £ : redevance 8,62 £** | 44,99 £ : redevance 11,62 £ |
| Complet | Amazon.ca | 64,99 $ CA : redevance 9,76 $ CA | **69,99 $ CA : redevance 12,76 $ CA** | 79,99 $ CA : redevance 18,76 $ CA |
| Essentiel | Amazon.com | 12,99 $ : redevance 3,63 $ | **14,99 $ : redevance 4,83 $** | 16,99 $ : redevance 6,03 $ |
| Essentiel | Amazon.co.uk | 9,99 £ : redevance 2,50 £ | **11,99 £ : redevance 3,70 £** | 12,99 £ : redevance 4,30 £ |
| Essentiel | Amazon.ca | 17,99 $ CA : redevance 5,31 $ CA | **19,99 $ CA : redevance 6,51 $ CA** | 22,99 $ CA : redevance 8,31 $ CA |
| Essentiel | Amazon.com.au | 19,99 $ AU : redevance 3,77 $ AU | **22,99 $ AU : redevance 5,57 $ AU** | 24,99 $ AU : redevance 6,77 $ AU |

| Marché | Ebook complet : prix proposé et redevance (option 70 %) | Ebook essentiel : prix proposé et redevance |
|---|---|---|
| Amazon.com | 9,99 $ : 6,16 $ | 4,99 $ : 3,43 $ |
| Amazon.co.uk | 7,99 £ : 5,04 £ | 3,99 £ : 2,75 £ |
| Amazon.ca | 12,99 $ CA : 8,26 $ CA | 6,99 $ CA : 4,83 $ CA |
| Amazon.com.au | 14,99 $ AU : 8,71 $ AU | 7,99 $ AU : 5,02 $ AU |

Le poids de l'ebook est celui de l'EPUB (7,9 Mo et 0,6 Mo) : KDP affiche le sien après conversion.

- **Distribution étendue** (40 %) : elle passe par des distributeurs des États-Unis et du Royaume-Uni ([conditions](https://kdp.amazon.com/en_US/help/topic/GQTT4W3T5AYK7L45)), et les deux formats y sont admis. Le prix doit couvrir le coût d'impression : au moins 56,57 $ ou 38,44 £ pour le complet, 10,42 $ ou 8,73 £ pour le poche. Aux prix proposés, elle est fermée au complet et ouverte au poche.
- **Marchés sans couleur standard** : l'aide KDP ne donne aucun barème pour Amazon.com.au et la dit indisponible sur Amazon.co.jp. Le complet n'y serait pas vendu en papier.
- **Titre voisin** : *The Bitcoin Dictionary* d'Ansel Lindner (2020) est déjà en vente sur [Amazon.com](https://www.amazon.com/Bitcoin-Dictionary-Reference-Primer-ebook/dp/B08B4Y4DHD). Le sous-titre et l'auteur distinguent les deux livres.

## Question ouverte pour Loïc

- Nom à inscrire comme traducteur dans KDP.
