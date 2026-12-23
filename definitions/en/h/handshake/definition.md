Exchange of messages by which two machines open a connection and agree on its parameters before sending each other useful data. On the Bitcoin peer-to-peer network, it relies on the `version` and `verack` messages.

Take Alice's node connecting to Bob's. Alice sends a `version` message, which states, among other things, her protocol version, the services she offers, her time, the address of the node she is connecting to, the name of her software, the height of her chain, and whether she wishes to receive transactions. It also contains a random number, thanks to which a node detects that it has connected to itself. Bob replies with his own `version`, then each acknowledges the other's with a `verack`, a message with no payload. The connection then uses the lower of the two protocol versions.

Some features are negotiated between these two messages. `wtxidrelay` announces that transactions will be identified by their wtxid, and `sendaddrv2` that the node understands the `addrv2` address format. BIP-0434 adds a generic message, `feature`, meant for future additions; Bitcoin Core has supported this message since version 32.1. With the encrypted P2P v2 transport, a key exchange precedes all these messages.

![During the handshake, Alice and Bob exchange their version messages, then each announces their options before sending their own verack.](./assets/image-1.png)

On Lightning, the term refers to the opening of the encrypted connection described in BOLT-08. Based on the Noise protocol, it takes place in three acts, after which the two nodes send each other an `init` message announcing the supported features.
