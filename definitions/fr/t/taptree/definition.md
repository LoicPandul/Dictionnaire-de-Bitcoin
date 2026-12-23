Arbre de Merkle qui réunit les scripts alternatifs d'une sortie Taproot (P2TR) et dont la racine est engagée dans la clé de sortie. C'est la forme que prend l'idée de MAST dans BIP-0341.

Chaque feuille (*tapleaf*) associe un script à une version de feuille, un octet qui désigne les règles à lui appliquer. En décembre 2026, la seule version en vigueur est `0xc0`, celle de Tapscript. Les autres sont réservées à de futurs soft forks.

Le portefeuille calcule d'abord le haché étiqueté `TapLeaf` de chaque feuille, à partir de sa version et de son script. Il réunit ensuite les hachés par paires avec le haché `TapBranch`, après avoir trié les deux hachés de chaque paire, jusqu'à obtenir la racine. Grâce à ce tri, la preuve d'une feuille n'a pas à indiquer de quel côté se trouve chaque nœud frère.

Prenons 3 scripts, A, B et C. Alice pense utiliser A le plus souvent : elle le place à la profondeur 1, puis B et C à la profondeur 2, sous un même nœud. Dépenser avec A demande de fournir un seul haché de 32 octets, contre 2 pour B ou C. L'arbre n'a donc pas à être équilibré, et BIP-0341 suggère un arbre de Huffman quand les probabilités sont connues. La profondeur est limitée à 128.

![Dans ce taptree déséquilibré, la preuve du script A, à la profondeur 1, tient en un haché de 32 octets, contre deux hachés, soit 64 octets, pour B et C, à la profondeur 2.](./assets/image-1.png)

La blockchain ne montre que la feuille utilisée et les hachés nécessaires à sa preuve. Le portefeuille doit donc conserver l'arbre, par exemple dans un descripteur `tr()`, pour construire ces preuves. La proposition P2MR (BIP-0360) reprend le même arbre, sans clé interne.

*On écrit aussi TapTree. En français, on parle d'arbre de scripts.*
