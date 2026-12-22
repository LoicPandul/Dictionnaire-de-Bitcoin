Faute qui consiste à employer le même nonce pour signer 2 messages différents avec la même clé privée. Toute personne qui voit les deux signatures peut alors calculer cette clé.

En ECDSA, la signature $(r, s)$ d'un message de hachage $z$ avec la clé privée $d$ et le nonce $k$ vérifie $s = k^{-1}(z + rd)$, modulo l'ordre $n$ de la courbe. La valeur $r$ ne dépend que de $k$ : 2 signatures qui la partagent trahissent la réutilisation. L'attaquant résout alors :

$$k = \frac{z_1 - z_2}{s_1 - s_2} \qquad d = \frac{s_1 k - z_1}{r}$$

Comme la normalisation *low-s* a pu remplacer un $s$ par $n - s$, il essaie les deux signes et contrôle le résultat avec la clé publique. Avec Schnorr, où $s = k + ed$ et où $e$ dépend du message, on obtient directement $d = (s_1 - s_2)/(e_1 - e_2)$. Un nonce jamais répété mais mal tiré peut suffire : en 2019, Joachim Breitner et Nadia Heninger calculent ainsi des centaines de clés privées Bitcoin.

En août 2013, des utilisateurs de portefeuilles Android signalent des vols. Un fil de BitcoinTalk observe que les fonds partent quelques heures après une signature qui réutilise un nombre aléatoire, et relève plus de 55 bitcoins sur l'adresse du voleur. Le 11 août, bitcoin.org avertit que le générateur de nombres aléatoires d'Android est défaillant et appelle à transférer les fonds vers de nouvelles clés.

La parade consiste à ne plus dépendre du seul hasard. La RFC 6979 dérive le nonce ECDSA de la clé privée et du message, méthode que suit Bitcoin Core. Le BIP-0340 y ajoute la clé publique et un aléa auxiliaire, et le BIP-0461 fixe une signature ECDSA entièrement déterministe. MuSig2 exige au contraire, hors cas particulier, des nonces tirés au hasard : dérivés des seules données de la session, ils permettraient à un cosignataire malveillant de provoquer une réutilisation.
