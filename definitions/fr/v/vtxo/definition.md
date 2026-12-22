Sigle de « *Virtual Transaction Output* ». Un VTXO est une part virtuelle d'un UTXO Bitcoin on-chain au sein du protocole Ark. Plutôt que de posséder chacun un UTXO individuel sur la blockchain (coûteux en frais et difficilement scalable), plusieurs utilisateurs partagent un même UTXO via des VTXO gérés par un *Ark Service Provider* (ASP).

![Un seul UTXO on-chain alimente une transaction racine dont l'arbre de transactions hors chaîne aboutit à un VTXO, une sortie, par utilisateur.](./assets/image-1.png)

Un VTXO est obtenu soit en déposant du bitcoin on-chain vers une adresse d'embarquement (*boarding address*), soit en le recevant d'un autre utilisateur du même ASP. Pour payer Bob, Alice signe avec l'ASP une transaction hors chaîne qui consomme son VTXO et en crée un nouveau pour Bob. Lors des rounds organisés par l'ASP, un utilisateur échange aussi ses anciens VTXO contre de nouveaux, de façon atomique : il ne perd les premiers que si les seconds sont effectivement créés.

Les VTXO possèdent une date d'expiration (typiquement 4 semaines). L'utilisateur doit les rafraîchir avant l'échéance sous peine que l'ASP récupère la liquidité. Jusque-là, l'utilisateur peut effectuer une sortie unilatérale on-chain pour convertir son VTXO en UTXO classique, bien que cette opération implique des frais de transaction.
