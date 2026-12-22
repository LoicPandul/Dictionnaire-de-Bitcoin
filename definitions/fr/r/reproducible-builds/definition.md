Compilations qui, à partir du même code source, du même environnement et des mêmes instructions, donnent à quiconque des fichiers identiques au bit près. Elles permettent de vérifier qu'un binaire distribué correspond bien au code publié, sans avoir à faire confiance à la machine qui l'a produit.

Sans cette vérification, un compilateur modifié ou un développeur compromis pourrait glisser dans un exécutable du code absent des sources. Pour que 2 compilations concordent, il faut figer ce qui varie d'une machine à l'autre, comme les versions des outils ou les dates inscrites dans les fichiers.

Bitcoin Core a intégré des instructions de compilation pour l'outil Gitian dès 2011, puis pour Guix en 2019. Les binaires officiels sont produits avec Guix depuis la version 22.0, en septembre 2021. Guix permet aussi d'auditer et de reconstruire la chaîne d'outils de compilation elle-même.

Pour chaque version, plusieurs personnes compilent le logiciel de leur côté, calculent les hachages des fichiers obtenus, les signent avec leur clé PGP et les publient dans le dépôt guix.sigs. Prenons un exemple. Alice et Bob obtiennent le même hachage sans s'être concertés. Si le fichier que Charlie télécharge en a un autre, il sait qu'il ne doit pas l'exécuter.

Des fabricants de hardware wallets, comme Coldcard et Passport, documentent eux aussi la reconstruction de leur firmware, dont le résultat doit correspondre au fichier publié, signature exceptée. La concordance ne dit toutefois rien de la qualité du code : une faille présente dans les sources se retrouve dans le binaire.

*En français, on parle de « compilations reproductibles » ou de « compilations déterministes ».*
