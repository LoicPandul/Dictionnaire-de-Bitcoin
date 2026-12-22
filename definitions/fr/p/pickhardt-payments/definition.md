Méthode de recherche de chemin sur Lightning qui choisit comment découper un paiement et par quels canaux l'envoyer pour maximiser ses chances de réussite. Elle vient d'un article publié en juillet 2021 par René Pickhardt et Stefan Richter.

Le payeur connaît la capacité d'un canal public, mais pas sa répartition entre les deux pairs. La méthode part de l'idée que toutes les répartitions sont également probables. Dans un canal de 1 000 000 sats, un envoi de 100 000 sats passe alors avec environ 90 % de chances, et un envoi de 900 000 sats avec environ 10 %. Sur une route, les probabilités des canaux successifs se multiplient : deux canaux à 90 % donnent 81 %.

Pour un paiement en plusieurs parties (MPP), les auteurs montrent que la découpe la plus probable se calcule comme un flux de coût minimal, un problème classique d'optimisation dans les réseaux, où charger davantage un canal coûte de plus en plus cher. Alice envoie ses fractions, observe lesquelles échouent, resserre ses estimations des soldes, puis recalcule la répartition du reste.

Ajouter les frais à l'objectif complique le problème : avec le *base fee*, trouver le paiement le moins cher est NP-difficile, et les auteurs proposent de le supprimer.

Core Lightning a appliqué la méthode dans son extension `renepay` en 2023, puis dans `askrene`, sur lequel s'appuie la commande de paiement `xpay` ; `renepay` est déprécié depuis la version 26.06. LDK s'en inspire pour noter les canaux, en supposant toutefois par défaut que la liquidité se trouve plus souvent vers l'une des deux extrémités, et cherche ses routes avec l'algorithme de Dijkstra, sans calcul de flux.
