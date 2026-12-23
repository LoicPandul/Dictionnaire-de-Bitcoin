# Traduction et synchro français / anglais

Le dictionnaire est écrit en français ; la version anglaise traduit toutes les parties, la
chronologie et les résumés de spécifications (périmètre fixé dans `templates/languages.yaml`). Ce document explique comment une
traduction garde la trace de sa source, comment le script repère ce qui est à refaire, et ce
que fait un contributeur qui modifie l'une ou l'autre langue. La règle courte est aussi dans
[CONTRIBUTING.md](../CONTRIBUTING.md).

## La trace de la source

Les deux versions d'une entrée partagent le même UUID. La version traduite note dans son
`metadata.yaml` l'état de la source qu'elle traduit :

```yaml
uuid: "0cda73d6-8c4a-4d18-bd03-1d56a12154dd"   # le même que l'entrée française
title: "BEARER ASSET"
slug: "bearer-asset"
source_lang: "fr"                               # langue de la version d'origine
source_slug: "actif-au-porteur"                 # dossier de la source, pour s'y retrouver
source_hash: "4be1f0c29a7d3e85"                 # empreinte de la source à la dernière synchro
source_commit: "0589898a"                       # dernier commit de la source à ce moment
translation_hash: "93c0d1aa5e6b2f47"            # empreinte de la traduction à la dernière synchro
```

L'empreinte est un SHA-256 tronqué du titre, de `definition.md` et de `courte.md` (espaces de fin
de ligne ignorés). Elle ne dépend pas de git : elle survit aux rebases, aux fusions écrasées
(squash) et aux copies du dépôt. Le commit sert seulement d'indice pour afficher le `git diff`.

Tout ce qui ne se traduit pas reste dans la version d'origine : catégorie, renvois, images
déclarées. Une traduction n'a donc rien à mettre à jour quand on change une catégorie ou un
renvoi en français.

La chronologie et les résumés de spécifications vivent dans des fichiers YAML par langue
(`chronologie/<langue>/`, `specifications/<langue>/`). Le fichier anglais ne garde que ce qui se
traduit : la date, le titre et le texte d'un événement, l'identifiant et le résumé d'une
spécification. Le reste (renvois, sources, statuts) se lit dans le fichier français. Chaque élément
porte son `source_hash` et son `translation_hash`, et `sync` le suit comme une entrée ; on le marque
par sa date ou son identifiant (`sync --mark BIP-0032`, ou le libellé complet
`sync --mark "chronologie/2009.yaml 2009-01-03"`).

## Les statuts

`python3 scripts/main.py sync` compare chaque paire et lui donne un statut :

| Statut | Ce qui s'est passé | À faire |
|---|---|---|
| à jour | rien n'a changé depuis la dernière synchro | rien |
| manquante | l'entrée française n'a pas de traduction | traduire (si elle est dans le périmètre) |
| en retard | le français a changé, pas l'anglais | reporter la modification en anglais |
| à reporter | l'anglais a changé, pas le français | reporter la modification en français |
| conflit | les deux ont changé | fusionner à la main, puis marquer |
| à marquer | la traduction existe, la synchro n'a jamais été enregistrée | relire, puis marquer |
| absente de la langue d'origine | entrée écrite d'abord en anglais | la traduire en français |
| orpheline | l'entrée source a été supprimée | supprimer ou rattacher la traduction |
| exclue | l'entrée n'a pas de sens dans la langue cible (`exclude` dans `templates/languages.yaml`) | rien |

Les statuts se lisent dans les deux sens : « en retard » signale une traduction anglaise à
mettre à jour, « à reporter » une modification anglaise que le français n'a pas encore.

## Les commandes

```bash
python3 scripts/main.py sync                      # tableau par partie : traduites, manquantes, en retard…
python3 scripts/main.py sync --list               # le détail, entrée par entrée (sauf les manquantes)
python3 scripts/main.py sync --list manquante     # les entrées à traduire
python3 scripts/main.py sync --list "en retard"   # un seul statut
python3 scripts/main.py sync --diff coinjoin      # ce qui a changé des deux côtés depuis la synchro
python3 scripts/main.py sync --new adresse-de-reception --title "RECEIVING ADDRESS"
python3 scripts/main.py sync --mark coinjoin      # enregistrer que la paire est à jour
python3 scripts/main.py sync --strict             # échoue s'il reste du travail dans le périmètre
```

`--mark`, `--diff` et `--new` acceptent le slug français, le slug anglais ou l'UUID.

`python3 scripts/main.py check` valide aussi la structure des traductions (métadonnées, version
courte, markdown, images) et affiche une ligne d'état. Une traduction en retard ou manquante ne
fait pas échouer `check` : le français doit pouvoir avancer sans attendre l'anglais. `sync
--strict` sert à vérifier qu'une branche ne laisse rien derrière elle.

## Ce que fait un contributeur

**Je modifie une définition française.**

1. Je modifie `definitions/fr/…`.
2. Si l'entrée a une traduction, `sync` la montre « en retard ». Deux possibilités :
   - je reporte la modification en anglais dans la même pull request, puis
     `sync --mark <slug>` ;
   - ou je laisse la traduction en retard et je le signale dans la pull request. Le statut reste
     visible jusqu'à ce que quelqu'un la mette à jour.
3. Je ne lance jamais `--mark` sur une traduction que je n'ai pas relue : l'empreinte
   affirmerait qu'elle est à jour.

**Je modifie une définition anglaise.**

1. Je modifie `definitions/en/…`.
2. `sync` la montre « à reporter ». Si la modification touche au fond (un fait, un chiffre, une
   explication), je la reporte en français dans la même pull request, ou j'ouvre une issue qui
   la décrit. Si elle ne touche qu'à l'anglais (tournure, coquille), le français n'a rien à
   changer.
3. `sync --mark <slug>` une fois les deux versions d'accord.

**J'ajoute une entrée.** Je la crée en français (voir le README) ; la traduction viendra
ensuite et `sync` la compte comme manquante. Une entrée peut aussi naître en anglais : son
`metadata.yaml` porte alors catégorie et renvois, sans `source_lang`, et `sync` signale qu'elle
manque en français.

**Je supprime ou je fusionne une entrée.** Je supprime aussi sa traduction, dans la même pull
request : une traduction orpheline fait échouer `check`.

**Je traduis une entrée.**

1. `python3 scripts/main.py sync --new <slug-fr> --title "TITRE ANGLAIS"` crée le dossier et son
   `metadata.yaml`.
2. J'écris `definition.md` et `courte.md` en suivant les conventions ci-dessous.
3. `python3 scripts/main.py check`, puis `sync --mark <slug>`.

## Conventions de la version anglaise

- **Terminologie** : celle de Bitcoin Core, des BIP et de Bitcoin Optech. Le
  [glossaire](./glossaire-fr-en.md) fixe les équivalences ; un terme qui n'y est pas se vérifie
  dans ces sources avant d'être employé.
- **Titre et slug** : titre en MAJUSCULES, mêmes formats qu'en français (`RBF - REPLACE-BY-FEE`) ;
  slug tiré du titre anglais, un nombre initial écrit en toutes lettres
  (`fifty-one-percent-attack`). Le dossier de lettre est la première lettre du slug.
- **Registre** : celui du dictionnaire français (phrase d'attaque sans sujet, voix impersonnelle,
  Alice et Bob), en anglais technique naturel, orthographe américaine. Pas de tiret cadratin ni
  demi-cadratin, pas de gras, guillemets droits doubles, séparateur de milliers en virgule dès
  quatre chiffres, hauteurs de bloc comprises (`block 709,632`). Pas de virgule dans une année, un
  numéro (BIP, RFC, port, version), une valeur entre accents graves, du code ou une formule.
- **Ponctuation et guillemets** : la virgule et le point se placent après le guillemet fermant
  (`known as the "dust limit".`, `in "Smart Contracts", he…`), comme les deux-points et le
  point-virgule. Le point reste à l'intérieur quand la citation est une phrase entière
  (`"Lost coins only make everyone else's coins worth slightly more."`).
- **Statut d'une spécification** : en code, avec la majuscule de l'en-tête du BIP ou du bLIP
  (`` has `Draft` status ``, `` its status is `Deployed` ``), jamais en romain, en italique ou entre
  guillemets. Le titre d'un événement de la chronologie, qui n'a pas de code, l'écrit en romain.
- **Italique** : il marquait en français les termes anglais (*wallet*, *output*) ; en anglais,
  ces termes s'écrivent en romain. L'italique reste pour la note finale et les mots étrangers.
- **Note finale** : elle se réécrit pour un lecteur anglophone (synonymes, confusions
  fréquentes) ; ce qui ne servait qu'au lecteur français (« en anglais, on dit… ») disparaît.
- **Images** : un schéma a sa version anglaise dans `assets/` du dossier anglais, sous le même
  nom de fichier (`![Alt text in English.](./assets/image-1.png)`) ; ses libellés suivent les
  termes de la définition anglaise. Quand le schéma français change, l'anglais change avec lui.
  Une image sans texte à traduire (un logo) réutilise l'image française avec un chemin relatif
  (`../../../fr/b/bch-bitcoin-cash/assets/image-1.png`). Le texte alternatif est toujours traduit.
  Le crédit d'une image de tiers se traduit dans le `metadata.yaml` français, champ `credit_en`
  sous `credit` ; `check` signale une image créditée dont l'entrée est traduite sans ce champ.
- **Version courte** : mêmes règles qu'en français (une ou deux phrases, 45 mots au plus, sans
  liste, lien, image, formule, gras ni titre).
