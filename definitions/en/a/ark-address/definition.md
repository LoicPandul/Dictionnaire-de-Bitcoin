String of characters that a user of the Ark protocol gives to a payer in order to receive VTXOs on a given Ark server. It is encoded in `Bech32m`, like Taproot addresses, and starts with `ark1` on mainnet or `tark1` on test networks. It designates a recipient inside Ark.

An Ark address tells the payer on which server the recipient is, and to which key or under which conditions to assign the new VTXO. If Bob gives his address to Alice, Alice's wallet first checks that the designated server is its own, then builds for Bob a VTXO that conforms to what the address describes.

The BOAT-0001 specification, shared by the implementations, sets the prefix and a version number, then lets each version define its content. Version 0, that of Arkade, contains the server's public key (32 bytes) and the recipient's Taproot output key (32 bytes), which commits to their spending conditions. Version 1, that of Bark, contains a 4-byte server identifier (taken from the `SHA256` of its public key), the desired VTXO policy, in practice the user's public key, and means of delivering the VTXO to them, such as a mailbox hosted by the server.

In December 2026, the two formats are incompatible: Bark rejects a version 0 address and arkd accepts only version 0. The first characters tell them apart, `ark1q` for Arkade and `ark1p` for Bark on mainnet.

*Arkade's documentation speaks of an "Arkade address".*
