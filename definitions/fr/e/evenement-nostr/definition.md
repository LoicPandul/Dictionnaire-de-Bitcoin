Unité fondamentale de données dans le protocole Nostr. Toute information transmise sur le réseau Nostr (publication de texte, mise à jour de profil, réaction, message chiffré, reçu de zap...) prend la forme d'un événement. Un événement est un objet JSON contenant sept champs :
* `id` : un identifiant unique obtenu par hachage `SHA256` de l'événement sérialisé, sans `id` ni `sig`,
* `pubkey` : la clé publique de l'auteur,
* `created_at` : l'horodatage Unix,
* `kind` : le type d'événement identifié par un entier,
* `tags` : les métadonnées structurées permettant de mentionner des utilisateurs, référencer d'autres événements ou ajouter des hashtags,
* `content` : le contenu textuel,
* `sig` : la signature Schnorr sur secp256k1.

Le champ `kind` détermine la nature de l'événement : kind `0` pour les métadonnées de profil, kind `1` pour les notes textuelles, kind `4` pour les messages directs chiffrés de NIP-04, aujourd'hui déconseillés, kind `7` pour les réactions ou kind `9735` pour les reçus de zap. Les clients vérifient l'identifiant et la signature des événements qu'ils reçoivent, et les relais peuvent le faire avant de les accepter, ce qui garantit l'authenticité et l'intégrité des données sans faire confiance aux relais.

![Les sept champs d'un événement Nostr : l'id est l'empreinte SHA256 des cinq champs pubkey, created_at, kind, tags et content, et la signature Schnorr porte sur cet id.](./assets/image-1.png)
