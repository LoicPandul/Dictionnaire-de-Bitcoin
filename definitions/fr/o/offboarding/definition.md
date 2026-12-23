Retrait coopératif de bitcoins d'Ark vers une adresse on-chain : l'utilisateur cède des VTXO au serveur Ark, qui lui verse la somme correspondante, moins les frais, dans une transaction Bitcoin. C'est la voie normale pour quitter Ark.

Alice indique l'adresse de destination. Le serveur construit une transaction qui paie cette adresse et comporte une sortie *connector*. Alice vérifie le paiement, puis signe pour chaque VTXO une forfeit transaction qui le dépense avec un *connector* tiré de cette sortie. Ces transactions ne sont donc valides que si la transaction de paiement existe sur la blockchain : le serveur ne peut pas prendre ses VTXO sans lui verser les fonds. Il diffuse ensuite la transaction.

Le moment diffère selon l'implémentation. Arkade, qui parle aussi de *collaborative exit*, inscrit le retrait dans un *batch swap* : la transaction on-chain de ce *batch* paie l'adresse. Depuis l'adoption de hArk, Bark construit une transaction propre au retrait, sans attendre de round. Le même mécanisme permet de payer l'adresse d'un tiers.

L'offboarding ne se confond pas avec la sortie unilatérale. Il demande la coopération du serveur et tient en une transaction on-chain. La sortie unilatérale se passe du serveur, mais oblige à publier une chaîne de transactions, à en payer les frais et à attendre un verrou temporel.

*En français, on parle aussi de « retrait coopératif ».*
