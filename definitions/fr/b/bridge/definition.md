Système qui permet d'utiliser la valeur de bitcoins sur un autre réseau (sidechain, rollup ou autre blockchain). Les BTC sont immobilisés sur Bitcoin, un actif qui les représente est émis de l'autre côté, puis détruit lorsqu'un détenteur veut revenir.

Alice envoie 1 BTC à l'adresse désignée par le pont et reçoit un jeton équivalent sur l'autre réseau. Elle le cède à Bob, qui le détruit pour obtenir des bitcoins sur la blockchain principale. Ces deux passages sont le peg-in et le peg-out. La question décisive est de savoir qui peut dépenser les bitcoins immobilisés, car le script de Bitcoin ne peut pas consulter de lui-même l'état de l'autre réseau.

Dans le modèle dépositaire, une seule entité détient les clés : il faut compter sur son honnêteté et sa solvabilité. Une fédération répartit la signature entre plusieurs membres selon un multisig à seuil. Sur Liquid, plus des deux tiers des fonctionnaires doivent ainsi signer, et une majorité suffisante de complices pourrait détourner les fonds.

Dans les ponts fondés sur BitVM2, un comité signe à l'avance les seules dépenses autorisées, puis ses membres suppriment leurs clés. Au retrait, un opérateur avance les bitcoins à l'utilisateur puis se rembourse, et n'importe qui peut contester une demande frauduleuse. La protection contre le vol suppose au moins un signataire honnête à la mise en place et des contestataires attentifs ; les retraits exigent au moins un opérateur actif. Ce modèle réduit la confiance requise sans la supprimer.

*En français, on parle de pont.*
