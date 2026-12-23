Deadline from which the Ark server can take back the on-chain bitcoin backing a VTXO, and beyond which its holder can no longer count on a unilateral exit. It is written into the scripts of the transaction tree: bark uses an absolute block height, arkd a relative delay carried by each output of the tree, which starts running from the confirmation of the transaction that creates it, beginning with the round transaction.

This deadline meets a cash flow need. During a refresh, the server advances bitcoin for the new VTXOs and only recovers that of the old ones when they expire. Since the VTXOs of the same round expire together, it can then sweep the shared output in a single transaction, instead of claiming each share separately.

An out-of-round payment does not push the date back. If Alice pays Bob fifteen days before her VTXO expires, Bob receives a VTXO that expires in fifteen days. When an arkd payment spends several VTXOs, the nearest deadline prevails. Bob must therefore refresh in time, or exit early enough for all his transactions to be confirmed before the deadline.

After expiry, recovery depends on the server and no longer on Bitcoin. A cooperative bark server still accepts to refresh the VTXO, to offboard it on-chain, or to spend it on Lightning, but not to transfer it on Ark. Arkade allows it to be recovered through a new batch swap.

The duration is an operator parameter. In December 2026, Second's server grants 28 days to VTXOs resulting from a refresh and one to three days to those received over Lightning, and the batches of Ark Labs' main server last about 30 days.
