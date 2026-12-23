Rend la transaction invalide si une seule de ces caractéristiques est observée :
* La pile est vide ;
* La valeur du haut de la pile est inférieure à `0` ;
* L'indicateur de désactivation de la valeur en haut de la pile n'est pas défini, et l'une des conditions suivantes est vraie : la version de la transaction est inférieure à `2` ; l'indicateur de désactivation du champ `nSequence` de l'input est défini ; le type de timelock n'est pas le même entre le champ `nSequence` et la valeur du haut de la pile (temps réel ou nombre de blocs) ; la valeur en haut de la pile est supérieure à la valeur du champ `nSequence` de l'input.

Si une ou plusieurs de ces caractéristiques sont observées, le script contenant l'`OP_CHECKSEQUENCEVERIFY` ne peut être satisfait. Si aucune d'elles n'est observée, alors `OP_CHECKSEQUENCEVERIFY` agit comme un `OP_NOP`, c'est-à-dire qu'il ne fait aucune action sur le script. C'est un peu comme s'il disparaissait. `OP_CHECKSEQUENCEVERIFY` impose donc une contrainte de temps relative sur la dépense de l'UTXO sécurisé avec le script le contenant. Il peut le faire soit sous la forme d'un temps réel, soit sous la forme d'un nombre de blocs. Pour ce faire, il restreint les valeurs possibles pour le champ `nSequence` de l'input qui dépense cet UTXO, et ce champ `nSequence` restreint lui-même le moment où la transaction qui comprend cet input peut être incluse dans un bloc.

![Un UTXO verrouillé par 144 OP_CHECKSEQUENCEVERIFY et confirmé au bloc N ne peut être dépensé que dans un bloc de hauteur N + 144 ou plus.](./assets/image-1.png)

*Cet opcode a pris la place de l'`OP_NOP3`, qui ne faisait rien jusque-là. Il est souvent appelé par son acronyme « CSV ». Attention, `OP_CSV` ne doit pas être confondu avec le champ `nSequence` d'un input. Le premier utilise le second, mais leurs natures et leurs actions sont différentes.*
