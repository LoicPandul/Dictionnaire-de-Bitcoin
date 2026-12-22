Carte NFC qui permet de payer en Lightning en l'approchant d'un terminal, comme une carte bancaire sans contact. CoinCorner l'a présentée en mai 2022 et sa spécification est publique.

La carte ne contient ni bitcoins ni clé Bitcoin. Sa puce, une NXP NTAG 424 DNA, conserve des clés secrètes AES et l'adresse d'un service en ligne qui, lui, commande un nœud Lightning. À chaque lecture, la puce produit une adresse différente : elle y chiffre son identifiant et un compteur, puis ajoute un code d'authentification.

Prenons un exemple. Alice approche sa carte du terminal de Bob. Le terminal lit une adresse commençant par `lnurlw://` et interroge le service d'Alice. Celui-ci déchiffre les données, vérifie le code et refuse tout compteur qui n'a pas augmenté, ce qui empêche de rejouer une ancienne lecture. Il répond par une demande de retrait LNURL (*LNURL-withdraw*, LUD-03) : le terminal renvoie alors une facture, que le nœud d'Alice paie. C'est donc le commerçant qui vient tirer les fonds.

Quiconque tient la carte peut dépenser dans les limites fixées par le service, par exemple un plafond par paiement ou par jour. Le titulaire d'une carte perdue doit la faire désactiver. Lorsqu'un tiers héberge le service et le nœud, c'est lui qui a la garde des fonds. Contrairement à une TAPSIGNER ou à une SATSCARD, la Bolt Card ne protège aucune clé Bitcoin.
