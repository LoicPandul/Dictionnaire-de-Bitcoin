Opcode proposé pour Tapscript par BIP-0443, qui vérifie qu'une entrée ou une sortie Taproot de la transaction correspond à un script et à des données attendus. Abrégé `OP_CCV`, il redéfinirait `OP_SUCCESS187` (`0xbb`) par soft fork.

Il repose sur une construction simple. Le contrat est décrit par une clé publique *x-only* et un taptree. Pour y attacher des données, la clé est d'abord tweakée avec un haché de cette clé et des données, ce qui donne la clé interne, puis le tweak habituel de Taproot s'applique avec l'arbre. La sortie porte ainsi un état sans être plus grosse.

L'opcode consomme 5 éléments : les données, l'index de l'entrée ou de la sortie visée, la clé, la racine de l'arbre et un mode. La valeur `-1` permet de reprendre la clé interne ou l'arbre de l'entrée en cours. Le mode indique s'il faut examiner une entrée ou une sortie et, pour une sortie, comment traiter le montant : y reporter tout ce qui reste de l'entrée, en déduire une partie ou l'ignorer.

![OP_CHECKCONTRACTVERIFY calcule la clé attendue à partir d'une clé, de données et de la racine d'un arbre, puis vérifie qu'elle est identique à celle de l'entrée ou de la sortie visée, ici la sortie 0.](./assets/image-1.png)

Prenons un coffre (*vault*), par lequel Alice impose un délai à tout retrait de ses fonds. Pour lancer un retrait, le script exige que la sortie créée soit un second contrat, qui impose l'attente, avec la destination inscrite dans ses données et tout le montant conservé. Une fois le délai écoulé, ce second contrat relit la destination. Pour imposer une transaction finale complète, avec par exemple plusieurs sorties, il faut un autre mécanisme, comme `OP_CHECKTEMPLATEVERIFY`. Les frais, eux, doivent venir d'une autre entrée ou passer par une *anchor output*.

Issu de la proposition MATT de 2022, BIP-0443 est au statut de brouillon en décembre 2026 et son mode d'activation reste à définir. Il occupe le même opcode qu'`OP_VAULT` (BIP-0345), proposition désormais fermée, avec un usage plus général.
