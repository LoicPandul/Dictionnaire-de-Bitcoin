Fees that a Lightning routing node applies to a payment according to the channel through which it arrives, on top of the usual fees that depend on the outgoing channel. When negative, inbound fees act as a discount.

The fees announced by `channel_update` apply to the outgoing channel: Carol asks the same price to forward to Dave, whether the payment comes from Alice or from Bob. Yet these two arrivals do not move her liquidity to the same place. Inbound fees let her add, for each channel, a fixed part and a proportional part applied on the way in.

Suppose Carol charges 500 ppm toward Dave and grants a 200 ppm discount to payments arriving through Bob, because she wants to bring liquidity back to her side of that channel. For 100,000 sats forwarded from Bob, she collects about 30 sats instead of 50. The total never goes below zero.

A discount remains compatible with nodes that ignore this field: they pay the full price and their payment goes through. A surcharge, by contrast, would make them pay too little and fail. LND therefore refuses positive values by default, unless `accept-positive-inbound-fees` is enabled.

LND has offered these fees on an experimental basis since version 0.18, from May 2024. Their specification is the subject of a bLIP proposal (PR 18 of the bLIPs repository), open since August 2022 and not merged. As of December 2026, Core Lightning, Eclair, and LDK do not take them into account.
