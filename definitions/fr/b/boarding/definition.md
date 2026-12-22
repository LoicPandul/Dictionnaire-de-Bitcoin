Opération par laquelle un utilisateur fait entrer des bitcoins on-chain dans Ark, où ils deviennent un VTXO. Elle exige une transaction Bitcoin et des confirmations. Elle n'est pas obligatoire pour commencer à utiliser Ark, puisqu'un nouvel utilisateur peut recevoir un VTXO d'un autre.

bark et Arkade procèdent différemment. Avec bark, Alice et le serveur cosignent d'abord une transaction de sortie qui dépense le futur dépôt. Alice ne diffuse ce dépôt qu'une fois cette signature obtenue et, après les confirmations demandées par le serveur, son VTXO est actif sans attendre de round. Si le serveur cesse de coopérer, elle publie la transaction pré-signée et récupère ses fonds après un verrou temporel relatif, à condition que la sortie soit confirmée avant l'expiration du VTXO. Par défaut, bark donne à ce VTXO une durée de vie de 432 blocs sur le réseau principal, environ trois jours (décembre 2026).

Avec Arkade, Alice envoie les fonds à une adresse d'embarquement (*boarding address*), dont le script prévoit deux chemins : sa signature jointe à celle de l'opérateur, ou la sienne seule après un délai. Une fois le dépôt confirmé, une transaction de round, appelée *commitment transaction*, le dépense et crée le VTXO. Tant que cela n'a pas eu lieu, Alice peut reprendre seule ses bitcoins à l'issue du délai, qui est un paramètre de l'opérateur : environ 90 jours sur le serveur principal d'Ark Labs en décembre 2026.

Chez bark, la protection couvre un seul versement. Un second envoi à la même adresse de financement n'a aucune transaction de sortie, et le serveur peut le balayer après l'expiration.

*En français, on parle parfois d'« embarquement ».*
