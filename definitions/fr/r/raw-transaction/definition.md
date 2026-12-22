Transaction Bitcoin dans sa forme binaire sérialisée, qu'elle soit déjà signée ou non. Une transaction brute (*raw TX*) est la suite d'octets que les nœuds s'échangent, souvent affichée en hexadécimal. Dans Bitcoin Core, la commande `createrawtransaction` en construit une sans signature, qu'il faut ensuite signer avant de pouvoir la diffuser sur le réseau. Une fois signée, cette transaction contient toutes les informations nécessaires à son inclusion dans un bloc :
* La version ;
* Le *marker* et le *flag* (pour les transactions SegWit) ;
* Les inputs ;
* Les outputs ;
* Le witness (pour les transactions SegWit) ;
* Le locktime.

![Champs d'une transaction brute dans leur ordre de sérialisation, du premier au dernier octet : seuls la version, les entrées, les sorties et le locktime entrent dans le double SHA256 qui donne le TXID.](./assets/image-1.png)

Ce que l'on appelle « *raw transaction* » représente les données brutes qui sont passées deux fois dans la fonction de hachage `SHA256` pour générer le TXID de la transaction. Pour les transactions SegWit, seule la sérialisation originale (sans le *marker*, le *flag* et le *witness*) est utilisée pour calculer le TXID. Le TXID est ensuite utilisé dans l'arbre de Merkle du bloc pour intégrer la transaction dans la blockchain.

*Ce concept est également parfois nommé « Serialized Transaction ».*
