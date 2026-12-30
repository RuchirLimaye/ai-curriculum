# 03 - Software Architecture — Solutions

1. It couples business rules to a specific DB driver, making unit tests slow and migrations hard.
2. When a small team owns a tightly coupled domain and network/RPC overhead would slow iteration.
