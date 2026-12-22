Mécanisme utilisé par les plateformes d'échanges de bitcoins pour démontrer qu'elles détiennent bien les actifs de leurs clients. Le but recherché est de prouver la solvabilité de l'entreprise en vérifiant que ses bitcoins sont équivalents ou supérieurs aux soldes des utilisateurs qu'elle est censée détenir.

Les plateformes utilisent souvent des arbres de Merkle qui incluent tous les soldes de leurs utilisateurs. Chaque utilisateur peut alors vérifier que son solde fait partie de l'ensemble total, sans révéler d'informations sur les autres comptes. En parallèle, la plateforme signe publiquement un message avec les clés des adresses qui sécurisent les bitcoins, pour prouver qu'elle en a le contrôle.

![Chaque solde client est une feuille d'un arbre de Merkle : le client remonte de sa feuille jusqu'à la racine publiée par la plateforme, sans voir les autres soldes.](./assets/image-1.png)

Cependant, ces méthodes présentent des limites importantes, car la preuve de possession des fonds ne prouve pas pour autant la solvabilité de l'entreprise. L'exchange pourrait, par exemple, lever des dettes en secret en contractant des prêts lombards garantis par les mêmes bitcoins utilisés dans la preuve de réserve. Il pourrait également afficher un solde en bitcoins empruntés, tout en restant insolvable. Le problème de la preuve de réserves est qu'elle ne compare les actifs de la plateforme qu'aux soldes de ses clients, sans prendre en compte ses autres dettes.

Depuis 2019, à l'initiative de Trace Mayer, chaque 3 janvier, anniversaire du bloc de Genèse, est la journée « *Proof of Keys* » (ou *Proof-of-Key Day*). Les détenteurs de bitcoins sont invités à tous retirer leurs fonds des exchanges pour les stocker dans des portefeuilles en self-custody, afin de tester la solvabilité de ces plateformes.

Mais finalement, la seule vraie protection face au risque de faillite des plateformes d'échange est de conserver ses bitcoins en self-custody.
