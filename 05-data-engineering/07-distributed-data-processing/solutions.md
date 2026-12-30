# 07 - Distributed Data Processing — Solutions

1. Broadcasting sends the 50MB table once to each worker, avoiding shuffling 10TB across the network.
2. Salting splits one giant hot-key partition into $k$ parallel sub-partitions.
