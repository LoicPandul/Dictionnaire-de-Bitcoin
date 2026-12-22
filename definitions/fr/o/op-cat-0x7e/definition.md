Permet de concaténer les deux éléments en haut de la pile (c'est-à-dire de les mettre bout à bout). Cet opcode est désactivé dans Bitcoin, et donc impossible à utiliser : un script Legacy ou SegWit v0 qui le contient est invalide, et dans Tapscript, sa valeur est celle d'un `OP_SUCCESS`, qui valide le script d'office sans rien concaténer. Toutefois, le BIP-0347 propose de l'ajouter à Tapscript afin de permettre la combinaison d'objets sur la pile, et ainsi améliorer l'expressivité de ce langage. Ce simple outil supplémentaire pourrait permettre :
* L'utilisation des signatures de Lamport qui sont a priori résistantes aux attaques quantiques ;
* La mise en place de Vaults ;
* L'utilisation de covenants ;
* Ou encore, l'utilisation de contrats de non-équivocation.

![OP_CAT retire les deux éléments au sommet de la pile, a puis b, et les remplace par un seul élément ab, leur concaténation, qui ne peut pas dépasser 520 octets.](./assets/image-1.png)
