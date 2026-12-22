Dans le cadre du protocole RGB, un *Anchor* représente un ensemble de données côté client permettant de prouver l'inclusion d'un engagement unique dans une transaction. Il est constitué des éléments suivants :
* L'identifiant de la transaction Bitcoin (TXID) de la *witness transaction* ;
* La preuve du *Multi Protocol Commitment* (MPC), comprenant la profondeur, le cofacteur et la preuve de Merkle ;
* L'*Extra Transaction Proof* (ETP), qui fournit les données complémentaires nécessaires à la validation d'un engagement de type *Tapret* (non requise pour *Opret*).

Un *Anchor* sert donc à établir un lien vérifiable entre une transaction Bitcoin précise et des données privées validées par le protocole RGB. Il prouve que cette transaction s'engage bel et bien sur ces données, qui restent hors de la blockchain, sans que leur contenu soit exposé publiquement.