Random 32-byte value that the recipient of a Lightning payment places in their invoice and that the payer must send back to them. It proves to the recipient that the incoming HTLC was built by someone who knows the invoice.

BOLT-11 carries it in the `s` field. The payer copies it into the onion layer reserved for the final node (the `payment_data` field). Intermediate nodes, which see the payment hash, do not learn this secret.

Suppose Alice pays Carol through Bob, and Bob suspects that Carol is the recipient. Without the secret, he could send her his own HTLC for a tiny amount with the same hash: if Carol held it while waiting for other shards, as in a multi-path payment, Bob would know that she is expecting this payment. With an amountless invoice, it would be worse. Carol could accept the small sum and reveal the preimage, which Bob would use to claim Alice's HTLC in full. With the secret, Carol rejects Bob's HTLC and returns the same error as for an unknown hash.

Introduced into the specifications in late 2019, this field is mandatory: since April 2025, a payer must refuse a BOLT-11 invoice that lacks it. Payments over a blinded path, such as BOLT-12 payments, do without it: encrypted data that the recipient placed in the path (`path_id`) lets them check the context of the payment.
