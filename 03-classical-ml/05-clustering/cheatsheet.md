# 05 - Clustering — Cheatsheet

- **K-Means:** O(NKd) per iter, spherical clusters, needs K (use Elbow/Silhouette)
- **Hierarchical:** Dendrogram, no K upfront, $O(N^2)$ memory
- **DBSCAN:** Arbitrary shapes + noise detection, sensitive to `eps`
