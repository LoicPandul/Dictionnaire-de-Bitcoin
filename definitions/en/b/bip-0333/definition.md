Proposal by Anthony Towns that lets each peer of an encrypted BIP-0324 connection choose its own one-byte identifiers for the messages it sends. This transport designates a message type either by one byte taken from a fixed table, or by a zero byte followed by its 12-byte ASCII name. Adding an entry to the table, however, requires global coordination, with a risk of conflict.

With the new `set324alias` message, Alice declares to Bob that a given byte now designates a given message type. Declaring a mapping costs 13 bytes, and each message abbreviated in this way then saves 12. The mapping applies only to the direction from Alice to Bob, who declares his own if he wishes. Alice can send this message only to a peer that announced during the handshake, using the BIP-0434 mechanism, that it supports it.

BIP-0333 has `Draft` status as of December 2026. It makes it possible to experiment with new messages without reserving an identifier for the whole network.
