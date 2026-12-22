Sigle de *Multi-Party Computation*, ou calcul multipartite sécurisé. Il désigne des protocoles cryptographiques qui permettent à plusieurs parties de calculer ensemble un résultat à partir de leurs données privées, sans se les révéler.

Andrew Yao pose le problème en 1982 avec 2 millionnaires qui veulent savoir lequel est le plus riche sans dévoiler leur fortune. Goldreich, Micali et Wigderson traitent en 1987 le cas d'un calcul quelconque, sous l'hypothèse d'une majorité de participants honnêtes.

Appliqué à la signature, le calcul porte sur une clé privée répartie en parts, et les parties signent sans avoir à la reconstituer. C'est une façon de construire une signature à seuil, employée dans la garde de fonds : on peut par exemple confier une part au client, une autre à un prestataire et une troisième à un dispositif de secours, et exiger 2 d'entre elles.

La comparaison avec un multisig porte sur l'endroit où la règle est appliquée. Avec le MPC, la chaîne ne voit qu'une signature ordinaire : le seuil n'est ni inscrit dans le script ni vérifié par les nœuds, il dépend du protocole et des logiciels des participants. Un multisig par script place au contraire les clés publiques et le seuil dans la condition de dépense. Le MPC cache cette politique et économise des frais, au prix d'une cryptographie plus complexe, en particulier avec ECDSA. En août 2023, Fireblocks publie ainsi des failles qui pouvaient permettre à un attaquant disposant d'un accès privilégié d'extraire des clés : l'une tient aux protocoles GG18 et GG20 eux-mêmes, l'autre à des implémentations qui s'écartaient de Lindell17.

*Dans le protocole RGB, le sigle MPC désigne autre chose, le Multi Protocol Commitment.*
