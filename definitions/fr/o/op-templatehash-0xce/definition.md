Opcode proposé pour Tapscript par BIP-0446, qui pousse sur la pile un haché de la transaction en train de dépenser la sortie. Il redéfinirait `OP_SUCCESS206` (`0xce`) par soft fork.

Ce haché couvre la version, le *locktime*, les séquences des entrées, les sorties, l'index de l'entrée en cours et l'annexe éventuelle. Il ne couvre ni les UTXO dépensés ni leurs montants : inclure les premiers créerait notamment un cycle, l'identifiant d'un UTXO dépendant du script même qui contiendrait ce haché.

Un premier usage consiste à fixer d'avance la transaction autorisée. Alice prépare la transaction, calcule son haché $h$ et verrouille les fonds avec `OP_TEMPLATEHASH <h> OP_EQUAL`. Avec ce script, seule une transaction qui reproduit ces champs peut dépenser les fonds, sans qu'il ait fallu la signer à l'avance.

Un second usage l'associe à `OP_CHECKSIGFROMSTACK` et `OP_INTERNALKEY` :

```text
OP_TEMPLATEHASH OP_INTERNALKEY OP_CHECKSIGFROMSTACK
```

Le témoin fournit alors une signature du haché, vérifiée avec la clé interne. Comme elle ne désigne pas l'UTXO dépensé, elle peut être rattachée à toute sortie munie de la même condition et de la même clé interne, tant que la transaction garde les champs hachés, ce que demande le protocole Eltoo (LN-Symmetry). BIP-0448 propose d'activer ces 3 opcodes ensemble.

À la différence d'`OP_CHECKTEMPLATEVERIFY`, il n'existe que dans Tapscript, fournit le haché au script au lieu de seulement le comparer, n'engage pas les `scriptSig` et engage l'annexe.

Gregory Sanders, Antoine Poinsot et Steven Roose signent ces 2 BIP, publiés en 2026 et au statut de brouillon en décembre. Bitcoin Inquisition active `OP_TEMPLATEHASH` sur signet, mais Bitcoin Core ne l'implémente pas.
