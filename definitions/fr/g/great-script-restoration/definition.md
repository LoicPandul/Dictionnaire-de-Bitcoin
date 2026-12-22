Proposition de soft fork portée par Rusty Russell, qui vise à rendre à Script les opcodes désactivés en 2010 et à relever ses limites, dans une nouvelle version de Tapscript. On l'abrège GSR.

En août 2010, la version 0.3.10 de Bitcoin a désactivé 15 opcodes pour écarter des risques de calcul et de mémoire excessifs : `OP_CAT`, `OP_SUBSTR`, `OP_LEFT`, `OP_RIGHT`, `OP_INVERT`, `OP_AND`, `OP_OR`, `OP_XOR`, `OP_2MUL`, `OP_2DIV`, `OP_MUL`, `OP_DIV`, `OP_MOD`, `OP_LSHIFT` et `OP_RSHIFT`.

BIP-0441 les rétablit sous la version de feuille `0xc2`, sans toucher aux scripts existants. Un élément de la pile pourrait y atteindre 4 000 000 octets au lieu de 520, et les nombres ne seraient plus limités à 32 bits.

Ces libertés exigent de borner autrement le travail des nœuds. BIP-0440 définit pour cela un budget de *varops* : chaque opcode consomme des unités selon la taille des données qu'il traite, et une transaction qui dépasse son budget est invalide. Dans sa version 0.2.1, ce budget vaut le poids de la transaction multiplié par 10 000.

Russell expose l'idée sur son blog en janvier 2024. BIP-0440 et BIP-0441, cosignés par Julian Moik, reçoivent leur numéro en mars 2026. En novembre 2026, les deux auteurs présentent un ensemble élargi à 5 documents, avec notamment `OP_CHECKSIGFROMSTACK` et un opcode d'introspection, `OP_TX`, à activer en un seul soft fork. Ils rangent la MEV parmi les risques encore ouverts. En décembre 2026, il s'agit toujours d'une proposition au statut de brouillon.

*En français, on peut parler de restauration de Script.*
