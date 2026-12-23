Soft fork proposal championed by Rusty Russell, which aims to give Script back the opcodes disabled in 2010 and to raise its limits, in a new version of Tapscript. It is abbreviated GSR.

In August 2010, Bitcoin version 0.3.10 disabled 15 opcodes to rule out risks of excessive computation and memory use: `OP_CAT`, `OP_SUBSTR`, `OP_LEFT`, `OP_RIGHT`, `OP_INVERT`, `OP_AND`, `OP_OR`, `OP_XOR`, `OP_2MUL`, `OP_2DIV`, `OP_MUL`, `OP_DIV`, `OP_MOD`, `OP_LSHIFT`, and `OP_RSHIFT`.

BIP-0441 restores them under leaf version `0xc2`, without affecting existing scripts. A stack element could reach 4,000,000 bytes there instead of 520, and numbers would no longer be limited to 32 bits.

These freedoms require bounding the work of nodes in another way. For this, BIP-0440 defines a varops budget: each opcode consumes units according to the size of the data it processes, and a transaction that exceeds its budget is invalid. In version 0.2.1 of the BIP, this budget equals the transaction weight multiplied by 10,000.

Russell set out the idea on his blog in January 2024. BIP-0440 and BIP-0441, co-authored by Julian Moik, received their numbers in March 2026. In November 2026, the two authors presented an expanded set of five documents, notably including `OP_CHECKSIGFROMSTACK` and an introspection opcode, `OP_TX`, to be activated in a single soft fork. They list MEV among the risks still open. As of December 2026, it is still a proposal with `Draft` status.
