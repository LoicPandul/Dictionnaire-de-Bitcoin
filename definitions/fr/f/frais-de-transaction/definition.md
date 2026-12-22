Les frais de transaction sont une somme qui rémunère les mineurs pour leur participation au mécanisme de la preuve de travail. Ils incitent les mineurs à inclure les transactions dans les blocs qu'ils créent. Ils sont le résultat de la différence entre le montant total des inputs et le montant total des outputs d'une transaction :

```text
frais = inputs - outputs
```

Les frais s'expriment en `sats`, et leur taux en `sat/vB` : ils ne dépendent pas du montant des bitcoins envoyés, mais du poids de la transaction. Ils sont choisis librement par l'émetteur d'une transaction et déterminent sa vitesse d'inclusion dans un bloc par un mécanisme d'enchère. Par exemple, imaginons que je réalise une transaction avec un input de `100 000 sats`, un output de `40 000 sats` et un output de `58 500 sats`. Le total des outputs est de `98 500 sats`. Les frais alloués à cette transaction sont de `1 500 sats`. Le mineur qui inclut ma transaction pourra créer `1 500 sats` dans sa transaction coinbase en contrepartie des `1 500 sats` que je n'ai pas récupérés dans mes outputs. 

![Une entrée de 100 000 sats face à deux sorties de 40 000 et 58 500 sats : les 1 500 sats restants, qu'aucune sortie ne reçoit, reviennent au mineur dans sa coinbase, avec les autres frais du bloc.](./assets/image-1.png)

Les transactions avec des frais plus élevés, en fonction de leur taille, sont traitées en priorité par les mineurs, ce qui peut accélérer le processus de confirmation. Inversement, les transactions avec des frais plus faibles peuvent être retardées lors des périodes de forte congestion. Les frais de transaction sont distincts de la subvention de bloc, qui est une incitation supplémentaire pour les mineurs. La récompense de bloc est composée de nouveaux bitcoins créés à chaque bloc miné (subvention de bloc), ainsi que des frais de transaction collectés. Tandis que la subvention de bloc diminue au fil du temps en raison de la limitation de l'offre totale de bitcoins, les frais de transaction, eux, continueront d'encourager les mineurs à participer. 

Au niveau protocolaire, rien n'empêche les utilisateurs d'inclure des transactions sans aucuns frais dans un bloc. En réalité, ce type de transaction sans frais fait exception. Par défaut, les nœuds Bitcoin ne relaient pas les transactions dont le taux de frais est inférieur au seuil de relais : `1 sat/vB` jusqu'à Bitcoin Core 29.0, puis `0,1 sat/vB` depuis Bitcoin Core 29.1 et 30.0. Depuis Bitcoin Core 28.0, une exception existe : dans un paquet d'un parent et d'un enfant, le parent peut ne payer aucuns frais si l'enfant en paie assez pour les deux (cas réservé aux transactions TRUC avant la version 31.0). Jusqu'à la version 0.13, les nœuds relayaient aussi par défaut, en quantité limitée, des transactions sans frais. Hors de ces cas, une transaction sans frais ne passe que si le mineur gagnant l'intègre directement, sans qu'elle parcoure le réseau de nœuds. Par exemple, la transaction suivante n'inclut aucuns frais :

```text
fd456524104a6674693c29946543f8a0befccce5a352bda55ec8559fc630f5f3
```

Dans cet exemple précis, il s'agit d'un don envoyé en décembre 2021 par Chun Wang, cofondateur de la pool de minage F2Pool, et miné par sa propre pool. En tant qu'utilisateur normal, la limite inférieure est donc, depuis Bitcoin Core 29.1, de `0,1 sat/vB` par défaut.

Il faut aussi tenir compte des limites de purge. En période de forte congestion, les mempools des nœuds purgent leurs transactions en attente en dessous d'un certain seuil, afin de respecter leur limite de RAM attribuée. Cette limite est librement choisie par l'utilisateur, mais beaucoup laissent la valeur de Bitcoin Core par défaut à 300 Mo. Elle peut être modifiée dans le fichier `bitcoin.conf` avec le paramètre `maxmempool`.
