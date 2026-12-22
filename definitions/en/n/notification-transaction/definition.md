Specific Bitcoin transaction used in the BIP-0047 protocol (reusable payment codes). The notification transaction is the first step needed to establish a payment link between two users through their respective payment codes.

In practice, when Alice wants to send payments to Bob using his payment code, she must first send him a notification transaction. This transaction contains, in an `OP_RETURN` output, Alice's payment code encrypted with a shared secret calculated with ECDH (Elliptic-Curve Diffie-Hellman). By monitoring his notification address, Bob can decrypt this information and discover Alice's payment code. He can then derive the corresponding addresses to identify Alice's future payments.

![Alice first sends Bob a single notification transaction, which carries her blinded payment code in an OP_RETURN output, then pays him at a new address for each payment.](../../../fr/t/transaction-de-notification/assets/image-1.png)

The notification transaction needs to be sent only once: subsequent payments from Alice to Bob no longer require this step. However, if Bob wants to pay Alice in turn, he must first send her his own notification transaction.
