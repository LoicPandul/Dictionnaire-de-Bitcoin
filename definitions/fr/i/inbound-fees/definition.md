Frais qu'un nœud de routage Lightning applique à un paiement selon le canal par lequel celui-ci lui arrive, en plus des frais habituels qui dépendent du canal de sortie. Négatifs, ils servent de remise.

Les frais annoncés par `channel_update` portent sur le canal sortant : Carol demande le même prix pour transmettre vers Dave, que le paiement vienne d'Alice ou de Bob. Or ces deux arrivées ne déplacent pas sa liquidité au même endroit. Les *inbound fees* lui permettent d'ajouter, pour chaque canal, une part fixe et une part proportionnelle appliquées à l'entrée.

Supposons que Carol facture 500 ppm vers Dave et accorde une remise de 200 ppm aux paiements qui arrivent par Bob, parce qu'elle souhaite ramener de la liquidité de son côté de ce canal. Pour 100 000 sats relayés depuis Bob, elle prélève environ 30 sats au lieu de 50. Le total ne descend jamais sous zéro.

Une remise reste compatible avec les nœuds qui ignorent ce champ : ils paient le plein tarif et leur paiement passe. Un supplément, au contraire, les ferait payer trop peu et échouer. LND refuse donc par défaut les valeurs positives, sauf activation de `accept-positive-inbound-fees`.

LND propose ces frais à titre expérimental depuis sa version 0.18, de mai 2024. Leur spécification fait l'objet d'une proposition de bLIP (PR 18 du dépôt des bLIP), ouverte depuis août 2022 et non fusionnée. En décembre 2026, Core Lightning, Eclair et LDK ne les prennent pas en compte.

*En français, on parle de « frais entrants ».*
