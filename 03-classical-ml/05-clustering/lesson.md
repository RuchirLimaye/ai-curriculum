# Quest 05: Unsupervised Cartographer 🗺️

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `03-classical-ml/01-ml-fundamentals`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` — K-Means, Hierarchical, DBSCAN, GMM)

---

## 1. 🎯 The Hook: Sorting Stars Without Labels

You're handed 10,000 unlabeled customer GPS pings—no `y` column, no ground truth. Can you discover natural neighborhoods, spot isolated outliers, and avoid drawing straight lines through curved crescent shapes?

Today you'll implement **Lloyd's K-Means** from scratch and see exactly where spherical centroids fail—and where **DBSCAN** and **Gaussian Mixture Models (GMM)** shine.

---

## 2. 🧸 Toy World: Four Ways to Group Unlabeled Dots

| Algorithm | Core Metaphor | Cluster Shape | Handles Noise? |
|---|---|---|---|
| **K-Means** | Drop $K$ magnets; move each to the average of its attracted dots | Spherical (Voronoi) | No (outliers pull centroids) |
| **Hierarchical** | Repeatedly merge the two closest groups into a family tree (dendrogram) | Arbitrary (depends on linkage) | Partial |
| **DBSCAN** | Connect dense neighborhoods; loners become `-1` noise | **Arbitrary** (moons, rings) | **Yes** |
| **GMM (EM)** | Fit $K$ soft Gaussian clouds with responsibilities | Elliptical | Soft probabilities |

---

## 3. ✋ Unplugged: 1 Iteration of Lloyd's Algorithm

Points on a line: `[1, 2, 8, 9]`. Start centroids at $\mu_1 = 1, \mu_2 = 2$:
1. **Assign:** `1` → $C_1$; `2, 8, 9` → $C_2$ (closer to 2 than 1!).
2. **Update:** $\mu_1 = 1.0$, $\mu_2 = \frac{2+8+9}{3} = \mathbf{6.33}$.
3. **Re-assign:** `1, 2` → $C_1$; `8, 9` → $C_2$.
4. **Update:** $\mu_1 = 1.5, \mu_2 = 8.5$. Converged! Inertia $= 2(0.5^2) + 2(0.5^2) = \mathbf{1.0}$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py): `kmeans_scratch` (assignment + centroid update loop, returning centroids, labels, and inertia history) and `compute_inertia`.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): compares `KMeans` and `DBSCAN` on both isotropic blobs and crescent moons (`make_moons`), saving [assets/kmeans_vs_dbscan.png](assets/kmeans_vs_dbscan.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Crescent Moons:** Run `KMeans(n_clusters=2)` on `make_moons`. Watch K-Means slice both moons in half!
2. **Unscaled Features:** Stretch feature 2 by `100x` before clustering. K-Means ignores feature 1 completely.
3. **Bad `eps` in DBSCAN:** Set `eps=0.02` (everything becomes `-1` noise) vs. `eps=5.0` (everything merges into cluster `0`).

---

## 7. 📐 The Math (MIT-Level Rigor)

- **K-Means Objective (Within-Cluster Sum of Squares / Inertia):**
  $$\min_{C_1,\dots,C_K} \sum_{k=1}^K \sum_{x_i \in C_k} \|x_i - \mu_k\|_2^2$$
- **Convergence Guarantee:** Both the assignment step (nearest centroid) and update step ($\mu_k = \frac{1}{|C_k|}\sum_{x_i\in C_k} x_i$) strictly never increase inertia, so Lloyd's algorithm converges in finite steps—though only to a **local** minimum (hence `k-means++` / multiple restarts).
- **GMM (EM):** Maximizes $\sum_i \log \sum_{k=1}^K \pi_k \mathcal{N}(x_i \mid \mu_k, \Sigma_k)$ via alternating **E-step** (soft responsibilities $\gamma_{ik}$) and **M-step** ($\pi_k, \mu_k, \Sigma_k$).

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Why does K-Means fail on two interlocking crescent moons while DBSCAN succeeds?
2. **Interview version:** *"How do you choose $K$ in K-Means when there are no labels, and why does Lloyd's algorithm need `k-means++`?"*

---

## 9. 🏆 Boss Fight

See [boss-fight/README.md](boss-fight/README.md) — cluster crescent moons with `StandardScaler` + `DBSCAN` to achieve Adjusted Rand Index `>= 0.90`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
