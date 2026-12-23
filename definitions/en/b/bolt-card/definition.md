NFC card that makes it possible to pay over Lightning by tapping it on a terminal, like a contactless bank card. CoinCorner introduced it in May 2022 and its specification is public.

The card contains neither bitcoin nor a Bitcoin key. Its chip, an NXP NTAG 424 DNA, holds secret AES keys and the address of an online service, which in turn controls a Lightning node. At each read, the chip produces a different address: it embeds its identifier and a counter in encrypted form, then adds an authentication code.

Take an example. Alice taps her card on Bob's terminal. The terminal reads an address starting with `lnurlw://` and queries Alice's service. The service decrypts the data, verifies the code, and rejects any counter that has not increased, which prevents an old read from being replayed. It responds with an LNURL withdrawal request (LNURL-withdraw, LUD-03): the terminal then sends back an invoice, which Alice's node pays. It is therefore the merchant who pulls the funds.

Whoever holds the card can spend within the limits set by the service, for example a cap per payment or per day. The holder of a lost card must have it disabled. When a third party hosts the service and the node, that third party has custody of the funds. Unlike a TAPSIGNER or a SATSCARD, the Bolt Card protects no Bitcoin key.
