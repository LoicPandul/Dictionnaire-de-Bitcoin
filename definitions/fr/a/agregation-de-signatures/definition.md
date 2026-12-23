Procédé qui remplace plusieurs signatures, portant sur des clés et des messages qui peuvent différer, par une signature plus courte, dont la vérification vaut celle d'une signature par clé et par message. La linéarité des signatures de Schnorr le rend possible.

Il ne faut pas la confondre avec l'agrégation de clés de MuSig2, où des signataires réunissent leurs clés en une seule pour signer un même message. Ici, chacun garde sa clé, et la vérification porte sur la liste des clés publiques et des messages.

Il en existe 2 formes, spécifiées pour les clés publiques du BIP-0340. La demi-agrégation (BIP-0458) ne demande aucune interaction : n'importe qui peut combiner des signatures déjà produites, et $n$ signatures passent de $64n$ à $32n + 32$ octets. L'agrégation complète (BIP-0459, schéma DahLIAS) produit directement une signature de 64 octets quel que soit $n$, mais exige que tous les signataires coopèrent en 2 tours d'échanges. Pour une transaction de 10 entrées, 640 octets de signatures tombent ainsi à 352 avec la première, à 64 avec la seconde.

![À la même échelle, 10 signatures occupent 640 octets, leur demi-agrégation 352 (les 10 r et un seul s) et l'agrégation complète 64 (un seul r et un seul s).](./assets/image-1.png)

Appliquée aux entrées d'une même transaction, l'agrégation porte le nom de CISA. Sur Bitcoin, elle demande un soft fork. Le BIP-0460 en propose un, avec une nouvelle version de témoin SegWit, la 2, pour les dépenses par chemin de clé de type Taproot. Il offre les deux formes et permet à une entrée de s'en exclure, ce dont ont besoin certains protocoles à signatures adaptatrices, qui doivent voir une signature précise sur la chaîne.

En décembre 2026, ces 3 BIP, publiés en novembre, sont des brouillons (*Draft*), et Bitcoin n'agrège pas les signatures de ses entrées. La vérification par lots décrite dans le BIP-0340 est une autre technique : elle contrôle plusieurs signatures ensemble pour gagner du temps, sans réduire leur taille.
