# Quest 01: The Space Benders (Linear Algebra)

> **Chapter:** Mathematics for AI · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `01-foundations/04-python-programming`  
> **Sources:** Own notes (`Learnings/09_Maths_and_Stats` §1).

---

## 1. 🎯 The Hook: Bending Space Into Meaning

Every neural network—whether it classifies a 784-pixel handwritten digit or computes Transformer attention over 100,000 tokens—does the exact same thing under the hood: **it represents data as vectors and transforms them with matrices.**

- Want to know if two words mean the same thing? Take their **dot product** (cosine similarity).
- Want to compress a 1,000-column dataset into 2 axes without losing its story? Find the **eigenvectors** of its covariance matrix (**PCA**).
- Want to denoise an image or build a recommender system? Factor the matrix into **rotate → stretch → rotate** (**SVD**).

Today you'll bend vectors by hand, build Power Iteration and PCA from scratch in under 40 lines, match `scikit-learn` step-for-step, and break linear algebra with singular and uncentered matrices.

---

## 2. 🧸 Toy World: Arrows, Stretches, and Magic Directions

```mermaid
flowchart LR
    X[Input Vector x] -->|V^T: Rotate| R1[Aligned Axes]
    R1 -->|Sigma: Stretch| S[Scaled Axes]
    S -->|U: Rotate Again| Y[Output Vector Ax]
```

| Concept | Kid analogy | ML superpower |
|---|---|---|
| **Dot Product** | A shadow-meter: how much two arrows point the same way | Linear layers $w^T x + b$, cosine similarity, Transformer attention $QK^T$ |
| **Matrix Multiply** | A machine that rotates, shears, and stretches the whole grid | Composing neural network layers ($W_2(W_1 x)$) |
| **Eigenvector** | A magic arrow that *only gets longer or shorter*—never turns—when the grid bends | PCA directions, stability analysis of gradient descent |
| **SVD** | Breaking *any* grid warp into 3 simple moves: rotate $\to$ stretch $\to$ rotate | Low-rank compression, noise removal, recommender systems |

---

## 3. ✋ Unplugged: Eigenvalues of $A = \begin{bmatrix} 3 & 1 \\ 1 & 3 \end{bmatrix}$

1. **Characteristic equation** $\det(A - \lambda I) = 0$:
   $$(3 - \lambda)^2 - 1 = 0 \implies 3 - \lambda = \pm 1 \implies \lambda_1 = \mathbf{4}, \quad \lambda_2 = \mathbf{2}.$$
2. **Find eigenvector for $\lambda_1 = 4$:** Solve $(A - 4I)v = 0$:
   $$\begin{bmatrix} -1 & 1 \\ 1 & -1 \end{bmatrix} \begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \end{bmatrix} \implies x = y \implies v_1 = \frac{1}{\sqrt{2}}\begin{bmatrix} 1 \\ 1 \end{bmatrix}.$$
3. **Check:** $A v_1 = \frac{1}{\sqrt{2}}\begin{bmatrix} 3+1 \\ 1+3 \end{bmatrix} = 4 v_1$. The vector $(1, 1)$ didn't rotate at all—it just stretched by $4\times$!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `cosine_similarity(a, b)` — normalized dot product measuring vector alignment.
- `power_iteration(A, num_iters)` — finds the dominant eigenvalue and eigenvector using repeated matrix-vector multiplication.
- `pca_scratch(X, k)` — centers $X$, builds the covariance matrix, and projects onto the top-$k$ eigenvectors.
- Verified in [tests/test_quest.py](tests/test_quest.py) against $Av = \lambda v$.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Runs `sklearn.decomposition.PCA` on correlated 2D data and compares explained variance and principal components against `pca_scratch`.
- Generates [assets/svd_transform_and_pca.png](assets/svd_transform_and_pca.png) showing how a matrix warps the unit circle along its eigenvectors and how PCA aligns with the axes of maximum variance.

---

## 6. 💥 Break It! (3 Failure Experiments)

Predict what happens **before** testing each failure mode:

1. **Experiment A — The Singular Matrix Collapse:** Try solving $Ax = b$ for $A = \begin{bmatrix} 1 & 2 \\ 2 & 4 \end{bmatrix}$ ($\det(A) = 0$). *Predict:* Why does `np.linalg.solve` fail, and how does the pseudoinverse $A^+ = V \Sigma^+ U^T$ rescue it?
2. **Experiment B — Pure Rotation Has No Real Eigenvectors:** Run `power_iteration` on a $90^\circ$ rotation matrix $R = \begin{bmatrix} 0 & -1 \\ 1 & 0 \end{bmatrix}$. *Predict:* Can any real arrow stay on the same line after a $90^\circ$ turn?
3. **Experiment C — Uncentered PCA:** Remove `X - np.mean(X, axis=0)` from `pca_scratch` on data centered at $(10, 10)$. *Predict:* Where does "PC1" point now?

---

## 7. 📐 The Math (MIT-Level Rigor)

### 7.1 Dot Product & Cosine Similarity
For $u, v \in \mathbb{R}^d$:
$$u \cdot v = \sum_{i=1}^d u_i v_i = \|u\|_2 \|v\|_2 \cos\theta \implies \cos\theta = \frac{u \cdot v}{\|u\|_2 \|v\|_2}.$$
- $\cos\theta = 1$: identical direction; $\cos\theta = 0$: orthogonal; $\cos\theta = -1$: opposite.

### 7.2 Eigendecomposition & PCA
For symmetric covariance matrix $\Sigma = \frac{1}{n-1} X_c^T X_c \in \mathbb{R}^{d \times d}$ (where $X_c = X - \bar{X}$):
- Spectral theorem guarantees real eigenvalues $\lambda_1 \ge \dots \ge \lambda_d \ge 0$ and orthonormal eigenvectors $v_1, \dots, v_d$.
- The variance of $X_c$ projected onto unit vector $w$ is $w^T \Sigma w$, maximized when $w = v_1$ with variance $\lambda_1$.

### 7.3 Singular Value Decomposition (SVD)
Any matrix $A \in \mathbb{R}^{m \times n}$ factors as:
$$A = U \Sigma V^T, \qquad U \in \mathbb{R}^{m \times m},\ \Sigma \in \mathbb{R}^{m \times n},\ V \in \mathbb{R}^{n \times n},$$
where $U^T U = I$, $V^T V = I$, and $\sigma_i = \sqrt{\lambda_i(A^T A)}$ are the singular values.
- **Eckart–Young–Mirsky Theorem:** Truncating to the top $k$ singular triplets $A_k = \sum_{i=1}^k \sigma_i u_i v_i^T$ gives the **best** rank-$k$ approximation in Frobenius and spectral norms—powering PCA, compression, noise reduction, and the pseudoinverse $A^+ = V \Sigma^+ U^T$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain what an eigenvector and PCA do using the analogy of stretching a rubber sheet or taking the best camera angle of a 3D cloud.
2. **Interview version:** *"How are PCA and SVD related mathematically, and why do we prefer SVD over forming $X^T X$ explicitly in production?"*

---

## 9. 🏆 Boss Fight: The Eigen-Compressor

See [boss-fight/README.md](boss-fight/README.md). Use SVD to compress a noisy matrix to the smallest rank $k$ that still preserves $\ge 90\%$ of its Frobenius energy, passing `boss-fight/test_boss.py`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
