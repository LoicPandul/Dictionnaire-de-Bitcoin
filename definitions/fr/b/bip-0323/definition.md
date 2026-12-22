Spécification de Matt Corallo qui réserve 24 bits du champ `nVersion` des en-têtes de blocs aux mineurs, comme espace de nonce supplémentaire. Elle est destinée à remplacer BIP-0320, qui n'en réservait que 16. Ce nombre ne suffisait plus : certains appareils de minage modifiaient déjà des bits de l'horodatage `nTime` pour obtenir de nouveaux en-têtes à hacher.

Les bits 5 à 28 sortent ainsi du signalement des soft forks de BIP-0009, auquel il reste les bits 0 à 4. En les combinant avec le nonce de 32 bits, une machine dispose de $2^{56}$ variantes d'un en-tête, 256 fois plus qu'avec BIP-0320, avant d'avoir besoin d'un nouveau travail ou de changer l'horodatage.

Aucune règle de consensus ne change. Depuis la version 32.1, Bitcoin Core n'émet plus d'avertissement de soft fork inconnu pour ces bits, une modification également reprise dans les versions 31.2 et 30.4. En décembre 2026, BIP-0323 a le statut de brouillon (*Draft*).
