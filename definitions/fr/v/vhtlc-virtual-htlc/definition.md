Sigle de *Virtual Hash Time Lock Contract*. HTLC porté par un VTXO : les fonds vont au bénéficiaire contre la préimage d'un haché, ou reviennent au payeur après une échéance. Il relie Ark au réseau Lightning et sert à des échanges atomiques, sans rien publier on-chain tant que les participants coopèrent.

Comme un HTLC ordinaire, il prévoit une issue par la préimage et une autre par remboursement. Des chemins coopératifs, cosignés par le serveur Ark, s'exécutent hors chaîne, sans attendre le délai d'une sortie on-chain. Des chemins unilatéraux, soumis à des verrous temporels, servent après une sortie on-chain, lorsque la coopération fait défaut.

Prenons Alice, qui paie une facture Lightning depuis Ark. Elle dépense un VTXO vers un HTLC qui porte le haché de la facture. Son intermédiaire paie sur Lightning, obtient la préimage et peut alors réclamer les fonds. Si le paiement échoue, Alice les récupère par le chemin de remboursement.

L'intermédiaire diffère selon l'implémentation. Avec bark, c'est le serveur Ark lui-même, qui exploite des nœuds Lightning. Avec Arkade, c'est en décembre 2026 un *solver*, dont le rôle est distinct de celui de l'opérateur, lequel ne fait que cosigner. En réception, le sens s'inverse : le serveur ou le *solver* finance le HTLC, et l'utilisateur révèle la préimage pour le réclamer.

Le terme est employé par Arkade, dont le SDK TypeScript fournissait un contrat nommé `VHTLC`, remplacé en décembre 2026 par un contrat nommé `UnifiedHTLC`, et par Lightning Labs pour Wavelength, son propre système à VTXO. La documentation de bark parle simplement de HTLC.
