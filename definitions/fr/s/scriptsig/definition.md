Élément dans une transaction Bitcoin situé dans les inputs. Le `scriptSig` fournit les données nécessaires pour satisfaire les conditions posées par le `scriptPubKey` de la transaction précédente dont les fonds sont dépensés. Il joue donc un rôle complémentaire au `scriptPubKey`. Typiquement, le `scriptSig` contient une signature numérique et une clé publique. La signature est générée par le propriétaire des bitcoins à l'aide de sa clé privée et prouve qu'il a l'autorisation de dépenser l'UTXO. Dans ce cas, le `scriptSig` démontre que le détenteur de l'input possède la clé privée correspondant à la clé publique associée à l'adresse spécifiée dans le `scriptPubKey` de la sortie de la transaction précédente.

Lorsque la transaction est vérifiée, le nœud exécute d'abord le `scriptSig`, qui place des données sur la pile, puis le `scriptPubKey` correspondant sur cette même pile. Si le résultat est valide, cela signifie que les conditions de dépense des fonds ont été remplies. Si toutes les entrées de la transaction satisfont ainsi leur `scriptPubKey` (par le témoin pour les sorties SegWit) et que les autres règles de consensus sont respectées, la transaction est valide et pourra être ajoutée à un bloc pour son exécution.

Par exemple, voici un `scriptSig` P2PKH classique :

```text
<signature> <clé publique>
```

Le `scriptPubKey` correspondant serait :

```text
OP_DUP
OP_HASH160
OP_PUSHBYTES_20
<hash de la clé publique>
OP_EQUALVERIFY
OP_CHECKSIG
```

![Le scriptSig P2PKH est évalué d'abord et empile la signature puis la clé publique ; le scriptPubKey de la sortie dépensée s'exécute ensuite sur la même pile, qui doit finir sur vrai.](./assets/image-1.png)

*Le `scriptSig` est également parfois nommé « unlocking script » ou « script de déverrouillage » en français.*
