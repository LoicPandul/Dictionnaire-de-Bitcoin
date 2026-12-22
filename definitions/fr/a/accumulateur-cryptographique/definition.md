Structure cryptographique qui résume un ensemble d'éléments en une valeur courte et permet de prouver qu'un élément en fait partie sans présenter tous les autres.

Le vérificateur ne conserve que la valeur résumée. Celui qui veut démontrer l'appartenance d'un élément lui fournit cet élément avec une donnée appelée preuve, et le vérificateur refait le calcul pour le comparer à sa valeur. Fabriquer une preuve pour un élément absent doit être hors de portée en pratique.

L'arbre de Merkle en donne l'exemple le plus courant sur Bitcoin : la racine inscrite dans l'en-tête d'un bloc résume ses transactions, et une preuve de Merkle montre que l'une d'elles y figure avec un hachage par niveau. D'autres accumulateurs reposent sur la théorie des nombres. Josh Benaloh et Michael de Mare décrivent en 1993 des « accumulateurs à sens unique » fondés sur l'exponentiation modulaire, dont la preuve tient en un seul nombre, à condition que la factorisation du module reste inconnue.

Un accumulateur dynamique accepte en plus l'ajout et le retrait d'éléments. Utreexo, conçu par Tadge Dryja, en applique un à l'UTXO set au moyen d'une forêt d'arbres de Merkle : un nœud n'en garde que les racines, et les dépenses lui arrivent accompagnées de leurs preuves. Le gain de stockage a un coût, car d'autres nœuds doivent conserver de quoi produire ces preuves, qui changent à mesure que l'ensemble évolue.

Résumer un ensemble ne suffit pas à faire un accumulateur. Le `MuHash` que Bitcoin Core utilise pour condenser l'UTXO set se met à jour à chaque ajout ou retrait, mais ne permet pas de prouver qu'un élément en fait partie.
