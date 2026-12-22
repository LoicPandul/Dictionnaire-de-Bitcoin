Sigle de *Miner Extractable Value*. Valeur qu'un mineur peut tirer de la composition d'un bloc, en choisissant, en excluant ou en ordonnant les transactions, au-delà de ce que rapporte une simple sélection par taux de frais comme celle de Bitcoin Core.

Le terme vient de l'article *Flash Boys 2.0*, mis en ligne en avril 2019 par Philip Daian et 7 coauteurs. Ils y étudient des robots qui paient des frais élevés pour passer avant les utilisateurs de plateformes d'échange décentralisées. À propos d'Ethereum, on dit désormais *Maximal Extractable Value*, puisque les validateurs y ont remplacé les mineurs.

Sur Bitcoin, le modèle des UTXO rend plus difficile la mise en place des protocoles les plus exposés. La MEV apparaît toutefois quand l'ordre des transactions décide d'un résultat, comme dans certains protocoles de jetons. Alice peut alors vouloir payer un mineur pour que sa transaction passe avant toute autre portant sur le même contrat.

Ce paiement peut prendre la forme de frais hors bande, versés directement au mineur au lieu de figurer dans la transaction. Le risque est la centralisation du minage : les gros mineurs trouvent des blocs plus régulièrement et attirent donc ces paiements, et l'exploitation de la MEV demande du capital et des compétences. Leurs revenus supplémentaires les feraient encore grossir, ce qui faciliterait la censure.

En février 2025, Matt Corallo et un développeur nommé 7d5x9 proposent sur Delving Bitcoin un marché public de l'ordre des transactions, MEVpool. Les mineurs, même petits, y travailleraient sur des blocs dont ils ne découvriraient le contenu complet qu'après avoir trouvé la preuve de travail.
