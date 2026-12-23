Algorithme de cryptographie asymétrique, conçu par Ron Rivest, Adi Shamir et Leonard Adleman, qui permet de chiffrer et de signer. Sa sécurité repose sur la difficulté de factoriser le produit de 2 grands nombres premiers.

Alice choisit deux grands nombres premiers $p$ et $q$, puis publie leur produit $n$ avec un exposant $e$. Elle garde secret un exposant $d$, calculé à partir de $p$, $q$ et $e$. Pour lui chiffrer un message représenté par un nombre $m$, Bob calcule $c = m^e \bmod n$, qu'Alice déchiffre en calculant $c^d \bmod n$. Pour signer, Alice applique son exposant secret, et chacun vérifie le résultat avec $e$. En pratique, le message est d'abord encodé selon un schéma normalisé.

Bitcoin n'utilise pas RSA : il signe avec ECDSA ou Schnorr sur la courbe elliptique secp256k1. Pour un niveau de sécurité de 128 bits, le NIST compte un module RSA de 3 072 bits, contre 256 bits au moins pour une courbe elliptique. Une signature RSA de cette taille occupe 384 octets, 6 fois la taille d'une signature Schnorr, ce qui pèserait lourd dans les blocs.

On croise pourtant RSA dans l'histoire des monnaies électroniques, puisque les signatures aveugles de David Chaum s'appuient sur lui : une banque pouvait signer un billet numérique sans le voir. On le croise aussi à propos de l'informatique quantique. Sur un ordinateur quantique assez puissant, l'algorithme de Shor casserait RSA en factorisant $n$, et sa variante pour le logarithme discret casserait les courbes elliptiques, qui demanderaient même moins de qubits à sécurité comparable, selon une estimation publiée en 2017.

L'article d'origine, reçu en avril 1977, paraît en février 1978 dans *Communications of the ACM*.
