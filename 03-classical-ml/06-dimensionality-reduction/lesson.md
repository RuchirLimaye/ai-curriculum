# Quest 06: The Latent Projector 📽️

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `02-mathematics-for-ai/01-linear-algebra`, `03-classical-ml/05-clustering`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` — PCA, t-SNE, UMAP)

---

## 1. 🎯 The Hook: 64 Dimensions Down to 2

A tiny 8×8 grayscale digit image lives in **64-dimensional space**. You can't plot 64D, k-NN chokes on the Curse of Dimensionality, and many pixels are near-zero or redundant.

Can we squash 64D down to 2D or 15D while keeping 95% of the information? Today you'll build **Principal Component Analysis (PCA)** from scratch via covariance eigendecomposition, and compare linear **PCA** against non-linear **t-SNE**.

---

## 2. 🧸 Toy World: Shadow Puppets of a 3D Object

| Method | Shadow Metaphor | Linear? | Preserves Global Distance? |
|---|---|---|---|
| **PCA** | Shine a flashlight at the angle that casts the **widest shadow** (max variance) | **Yes** | **Yes** |
| **t-SNE** | Rearrange points on a 2D sheet so local neighbors stay neighbors | No | No (clusters only) |
| **UMAP** | Topological manifold unfolding (faster than t-SNE, better global structure) | No | Partial |

---

## 3. ✋ Unplugged: 2D → 1D PCA by Hand

Points: $(-1, -1), (0, 0), (1, 1)$. Mean is $(0, 0)$.
1. Covariance matrix $C = \frac{1}{2} X^\top X = \begin{bmatrix} 1 & 1 \\ 1 & 1 \end{bmatrix}$.
2. Eigenvalues: $\lambda_1 = \mathbf{2}, \lambda_2 = \mathbf{0}$.
3. Top eigenvector: $v_1 = \frac{1}{\sqrt{2}}[1, 1]^\top$, capturing **100%** of the variance! Projecting onto $v_1$ loses zero information.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py): `pca_scratch(X, n_components)`—centers `X`, computes covariance matrix $\frac{1}{n-1}X_c^\top X_c$, runs `np.linalg.eigh`, sorts descending, and projects `X_c @ V_k`.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): runs `PCA` and `TSNE` on `sklearn.datasets.load_digits()` (64D → 2D) and plots cumulative explained variance + 2D embeddings in [assets/pca_vs_tsne.png](assets/pca_vs_tsne.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Unscaled Features:** Add a feature in millimeters (`* 1000`). Watch PC1 align 99.9% with that single feature!
2. **Forget to Center:** Skip subtracting `X.mean(axis=0)` before `X.T @ X`. PC1 points toward the data mean instead of maximum variance.
3. **Over-interpreting t-SNE Distances:** Change `perplexity=5` vs `perplexity=50` in t-SNE—cluster sizes and gaps between clusters are not real distances.

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Max-Variance Objective:** Find unit vector $v_1$ maximizing $\text{Var}(X_c v_1) = v_1^\top \Sigma v_1$ subject to $\|v_1\|_2 = 1$. Lagrangian $\mathcal{L} = v_1^\top \Sigma v_1 - \lambda(v_1^\top v_1 - 1) \implies \Sigma v_1 = \lambda v_1$.
- **Minimum Reconstruction Error:** Equivalently, projecting onto the top $k$ eigenvectors minimizes $\sum_{i=1}^n \|x_i - \hat{x}_i\|_2^2$.
- **SVD Equivalence:** If $X_c = U S V^\top$, then eigenvectors of $\Sigma = \frac{1}{n-1}X_c^\top X_c$ are columns of $V$, and eigenvalues are $\frac{s_i^2}{n-1}$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain PCA using the shadow of a rotating 3D object on a wall.
2. **Interview version:** *"Why should you standardize features before PCA when units differ, and why can't you use t-SNE directly as a preprocessing step for new test points?"*

---

## 9. 🏆 Boss Fight

See [boss-fight/README.md](boss-fight/README.md) — compress 64D digits with `StandardScaler` + `PCA` (`n_components=0.95`) + `LogisticRegression` to hit `>= 0.90` test accuracy.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
