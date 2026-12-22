Local reputation mechanism on the Lightning Network designed to mitigate channel jamming attacks. Its principle is to let each routing node mark an incoming HTLC as "endorsed" or not, depending on the profitability history of the peer forwarding it.

When a node receives an HTLC from a peer that has proven reliable and profitable in the past, it can pass this endorsement on to the next hop. Endorsed HTLCs then get priority access to two limited resources of each channel: HTLC slots (the maximum number of pending payments) and available liquidity. A share of these resources is reserved exclusively for endorsed HTLCs, while the rest remains available to everyone.

This mechanism creates an economic deterrent against attackers. A peer that carries out a jamming attack lowers its perceived profitability among its neighbors, which prevents its future HTLCs from being endorsed and therefore from accessing the protected resources. Honest nodes, whose payments resolve normally, keep their endorsement status. The approach is purely local: each node evaluates its peers independently, with no global reputation registry.

This mechanism never made it into the BOLTs. Since August 2025, a new version of the proposal has replaced endorsement with an accountability signal, which originates at the recipient, and tracks the reputation of outgoing channels.
