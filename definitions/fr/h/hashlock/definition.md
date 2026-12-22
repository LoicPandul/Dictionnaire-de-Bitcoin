Condition de dépense qui exige de révéler la préimage d'un haché inscrit dans le script de verrouillage. Là où un timelock fait dépendre la dépense du temps, le hashlock la fait dépendre de la connaissance d'un secret.

Celui qui crée le verrou choisit une valeur secrète $s$, calcule son haché $h$ et place $h$ dans le script. Pour dépenser, il faut fournir $s$ : le nœud le hache avec un opcode comme `OP_SHA256` ou `OP_HASH160` et compare le résultat à $h$. Voici par exemple un script qui réserve les fonds à Bob, à condition qu'il connaisse le secret :

```text
OP_SHA256 <h> OP_EQUALVERIFY <clé publique de Bob> OP_CHECKSIG
```

La signature est nécessaire. Dès que Bob diffuse sa transaction, $s$ devient public, et un verrou fondé sur le seul secret laisserait n'importe qui copier celui-ci pour envoyer les fonds ailleurs.

Cette publication est aussi ce qui rend le mécanisme utile. Si 2 contrats portent le même haché, la dépense du premier livre le secret qui ouvre le second. Complété par un chemin de remboursement après un délai, le hashlock forme un HTLC, employé pour le routage des paiements Lightning et les *atomic swaps*. En contrepartie, ce haché commun permet de relier les contrats entre eux, un défaut que les PTLC corrigent avec des points de courbe elliptique.

Les scripts HTLC de Lightning et Miniscript exigent en outre que la préimage mesure 32 octets, notamment pour éviter qu'un secret trop long rende la transaction impossible à relayer.

*En français, on peut parler de verrou par hachage.*
