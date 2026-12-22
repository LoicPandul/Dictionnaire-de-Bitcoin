Échéance à partir de laquelle le serveur Ark peut reprendre les bitcoins on-chain qui portent un VTXO, et au-delà de laquelle son détenteur ne peut plus compter sur une sortie unilatérale. Elle est inscrite dans les scripts de l'arbre de transactions : bark utilise une hauteur de bloc absolue, arkd un délai relatif porté par chaque sortie de l'arbre, qui court à partir de la confirmation de la transaction qui la crée, à commencer par la transaction de round.

Cette échéance répond à un besoin de trésorerie. Lors d'un rafraîchissement, le serveur avance des bitcoins pour les nouveaux VTXO et ne récupère ceux des anciens qu'à leur expiration. Comme les VTXO d'un même round expirent ensemble, il peut alors balayer (*sweep*) la sortie commune en une seule transaction, au lieu de réclamer chaque part séparément.

Un paiement hors round ne repousse pas la date. Si Alice paie Bob quinze jours avant l'expiration de son VTXO, Bob reçoit un VTXO qui expire dans quinze jours. Lorsqu'un paiement arkd dépense plusieurs VTXO, l'échéance la plus proche l'emporte. Bob doit donc rafraîchir à temps, ou sortir assez tôt pour que toutes ses transactions soient confirmées avant le terme.

Après l'expiration, la récupération dépend du serveur et non plus de Bitcoin. Un serveur bark coopératif accepte encore de rafraîchir le VTXO, de le retirer on-chain ou de le dépenser sur Lightning, mais pas de le transférer sur Ark. Arkade permet de le récupérer au moyen d'un nouveau *batch swap*.

La durée est un paramètre de l'opérateur. En décembre 2026, le serveur de Second accorde 28 jours aux VTXO issus d'un rafraîchissement et un à trois jours à ceux reçus par Lightning, et les *batches* du serveur principal d'Ark Labs durent environ 30 jours.
