Proposition rédigée par Nils Schneider et Matt Corallo, sur la base du BIP-0020 rédigé par Luke Dashjr, qui venait lui-même d'un autre document rédigé par Nils Schneider. Le BIP-0021 définit comment les adresses de réception doivent être encodées dans les URI (*Uniform Resource Identifier*) pour faciliter les paiements. Par exemple, une URI Bitcoin conforme au BIP-0021, qui demande 0,1 BTC sous le label « *Pandul* », ressemble à ceci :

```text
bitcoin:bc1qmp7emyf7un49eaz0nrxk9mdfrtn67v5y866fvs?amount=0.1&label=Pandul
``` 

Cette standardisation améliore l'expérience utilisateur des transactions Bitcoin en permettant de cliquer sur un lien ou de scanner un QR code pour en préremplir les paramètres. Le BIP-0021 a le statut « *Closed* » : le BIP-0321, qui le remplace, reprend le même schéma d'URI.