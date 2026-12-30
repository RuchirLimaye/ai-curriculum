# 08 - Streaming Systems — Solutions

1. If the consumer crashes after committing but before writing to the DB, those messages are skipped on restart (at-most-once).
2. 4 consumers get 1 partition each; 2 consumers sit idle.
