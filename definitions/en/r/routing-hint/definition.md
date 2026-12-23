Information that a BOLT-11 Lightning invoice gives the payer to reach the recipient through an unannounced channel. It appears in the `r` field.

The payer computes their route from the graph of public channels, where a private channel does not appear. Suppose Carol has only one channel of this kind, with Bob, her LSP. Her invoice states Bob's public key, the channel's `short_channel_id`, and the fees (fixed and proportional parts) and `cltv_expiry_delta` that Bob will apply. Alice finds a route to Bob, then adds this last hop to it. An invoice can contain several `r` fields to offer several ways in, and each can chain several channels. BOLT-11 requires at least one hint from a recipient that has no public channel at all.

Privacy suffers: anyone who reads the invoice learns Carol's key, her entry point, and the existence of the channel. The real `short_channel_id` also designates the funding output on the blockchain. An alias (`option_scid_alias`) replaces it with an identifier unrelated to that output. JIT channels also use a routing hint, with a temporary identifier.

BOLT-12 relies on a different technique: its invoice provides blinded paths (`invoice_paths`), which lead to the recipient without disclosing the last channels. bLIP-0039, still a draft, proposes adding blinded paths to BOLT-11 invoices.
