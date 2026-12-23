Bitcoin Core option that sets the maximum amount of RAM reserved for the caches of its databases, expressed in mebibytes. It is set with `-dbcache`, on the command line or in the configuration file.

Most of this budget goes to the UTXO set cache, which keeps recently created or accessed outputs in memory instead of reading them again from the database in the `chainstate` directory. Take an example. A block creates an output, and a later block spends it. If the cache has not been written to disk in the meantime, the output is erased from the cache without ever having reached the disk. When the cache is full, the node writes its contents out and empties it.

A larger cache spaces out these writes and significantly shortens the initial block download (IBD). Its effect is smaller once the node is synced. The memory that the mempool does not use is added to this budget, and a small share goes to the optional indexes, such as `txindex`, when they are enabled.

From Bitcoin Core 0.15.0 to version 30, the default value was 450 MiB. Version 31.0 raised it. Since that version, it reaches 1,024 MiB on a 64-bit system where at least 4,096 MiB of RAM is detected, and remains at 450 MiB otherwise. The minimum is 4 MiB. A value that is too high can push the system to use its swap space, and the software emits a warning at startup when it appears excessive for the machine.
