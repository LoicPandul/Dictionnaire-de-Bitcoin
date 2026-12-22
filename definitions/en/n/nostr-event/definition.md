Fundamental unit of data in the Nostr protocol. All information transmitted over the Nostr network (text post, profile update, reaction, encrypted message, zap receipt...) takes the form of an event. An event is a JSON object containing seven fields:
* `id`: a unique identifier obtained by `SHA256` hashing of the serialized event, without `id` or `sig`,
* `pubkey`: the author's public key,
* `created_at`: the Unix timestamp,
* `kind`: the event type, identified by an integer,
* `tags`: structured metadata for mentioning users, referencing other events, or adding hashtags,
* `content`: the text content,
* `sig`: the Schnorr signature on secp256k1.

The `kind` field determines the nature of the event: kind `0` for profile metadata, kind `1` for text notes, kind `4` for the encrypted direct messages of NIP-04, now discouraged, kind `7` for reactions, or kind `9735` for zap receipts. Clients verify the ID and signature of the events they receive, and relays may do so before accepting them, which guarantees the authenticity and integrity of the data without trusting relays.

![The seven fields of a Nostr event: the id is the SHA256 hash of the five fields pubkey, created_at, kind, tags, and content, and the Schnorr signature covers this id.](../../../fr/e/evenement-nostr/assets/image-1.png)
