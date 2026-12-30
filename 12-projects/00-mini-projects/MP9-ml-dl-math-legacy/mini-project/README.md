# MP9 - Machine Learning From Scratch (NumPy): Regression, Neural Network, Attention

**Module:** 09 ML, DL and math | **Needs:** Python 3.10+, `numpy`, `matplotlib`; `scikit-learn` and `pytest` for cross-checks and tests (`pip install -r requirements.txt`)

## Goal
Implement the core ideas of modern ML with only NumPy so you understand what libraries do: metrics, linear/ridge regression (closed form and gradient descent), logistic regression, a multi-layer perceptron with manual backpropagation and the Adam optimiser, gradient checking, and the transformer's attention mechanism (scaled dot-product, causal mask, multi-head, positional encodings). Every component is verified against scikit-learn or against mathematical properties.

## Files
| Path | Purpose |
|---|---|
| `mlscratch/data.py` | synthetic datasets (regression, blobs, spirals, XOR), split, `Standardizer` |
| `mlscratch/metrics.py` | MSE, R², accuracy, confusion matrix, precision/recall/F1, ROC-AUC (rank-based, tie-aware) |
| `mlscratch/linear.py` | `LinearRegression` (normal equations / GD, optional L2), `LogisticRegression` (GD), stable sigmoid |
| `mlscratch/mlp.py` | `MLP` (ReLU/tanh, softmax cross-entropy, He/Xavier init, SGD/Adam), numerical gradient check |
| `mlscratch/attention.py` | softmax, scaled dot-product attention, causal mask, multi-head self-attention, sinusoidal positional encoding |
| `tests/test_mlscratch.py` | 22 tests including sklearn equivalence and gradient checks |
| `demo.py` | trains everything, prints comparisons, saves 3 figures to `reports/` |

## Run
```bash
cd mini-project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest                      # 22 tests
python demo.py              # prints results, writes reports/*.png
```
Sample output (seeded):
```
true w:          [-0.405  1.84  -2.496] b = 1.5
normal eq. w:    [-0.419  1.847 -2.47 ] b = 1.54        # identical to sklearn
logistic regression  acc=0.580 ...                       # linear model cannot separate spirals
MLP 2-32-32-2        acc=0.950 ...
```

## The math you implement (and where)

### Linear regression (`linear.py`)
Objective $J(w,b)=\frac1{2n}\lVert Xw+b-y\rVert^2+\frac{\lambda}{2}\lVert w\rVert^2$. Setting the gradient to zero gives the normal equations; with the bias folded in as a column of ones and $R=\lambda I$ (bias entry zero):
$$\big(\tfrac1n X_b^\top X_b+R\big)\,\theta=\tfrac1n X_b^\top y$$
Gradient descent uses $\nabla J=\tfrac1n X_b^\top(X_b\theta-y)+R\theta$. The test `test_ridge_equivalence_and_shrinkage` shows our $\lambda$ equals scikit-learn's `Ridge(alpha=n*lambda)`.

### Logistic regression
$p=\sigma(w^\top x+b)$, loss $-\frac1n\sum[y\log p+(1-y)\log(1-p)]+\frac\lambda2\lVert w\rVert^2$, gradient $\frac1n X^\top(p-y)+\lambda w$. The sigmoid is written as $\tfrac12(1+\tanh(z/2))$ to avoid overflow for large $|z|$.

### MLP and backpropagation (`mlp.py`)
Forward: $a^{(l)}=\phi(a^{(l-1)}W^{(l)}+b^{(l)})$, final layer returns logits; loss is softmax cross-entropy. Backward (batch size $N$):
$$\delta^{(L)}=\tfrac1N(P-Y),\quad \nabla_{W^{(l)}}=a^{(l-1)\top}\delta^{(l)}+\lambda W^{(l)},\quad \delta^{(l-1)}=(\delta^{(l)}W^{(l)\top})\odot\phi'(z^{(l-1)})$$
```mermaid
flowchart LR
    X[X batch] --> Z1[z1 = XW1+b1] --> A1[a1 = act z1] --> Z2[z2 = a1W2+b2] --> A2[a2 = act z2] --> Z3[logits = a2W3+b3]
    Z3 --> P[softmax] --> L[cross-entropy]
    L -. P - Y over N .-> Z3
    Z3 -. dW3 = a2^T delta .-> A2
    A2 -. delta W3^T times act' .-> Z2
    Z2 -. ... .-> Z1
```
Adam: $m\leftarrow\beta_1m+(1-\beta_1)g$, $v\leftarrow\beta_2v+(1-\beta_2)g^2$, $\theta\leftarrow\theta-\eta\,\hat m/(\sqrt{\hat v}+\epsilon)$ with bias-corrected $\hat m=m/(1-\beta_1^t)$, $\hat v=v/(1-\beta_2^t)$.

### Gradient checking
`numerical_gradients` perturbs each parameter by $\pm\epsilon$ and compares $\frac{L(\theta+\epsilon)-L(\theta-\epsilon)}{2\epsilon}$ with backprop. The test requires relative error below $10^{-5}$ for ReLU and tanh networks with L2 regularisation. **This is the single best way to debug a hand-written backward pass.**

### Attention (`attention.py`)
$$\text{Attention}(Q,K,V)=\operatorname{softmax}\!\Big(\tfrac{QK^\top}{\sqrt{d_k}}+M\Big)V$$
The mask $M$ blocks future positions (implemented with `-1e9`). Multi-head attention projects the input into $h$ subspaces, applies attention in each, concatenates and projects with $W_o$. Sinusoidal encodings $PE_{(p,2i)}=\sin(p/10000^{2i/d})$, $PE_{(p,2i+1)}=\cos(\cdot)$ inject order.
```mermaid
flowchart LR
    X[x: n x d_model] --> Q[Q = x Wq] --> H1[split into heads]
    X --> K[K = x Wk] --> H1
    X --> V[V = x Wv] --> H1
    H1 --> S[scores = Q K^T / sqrt d_k]
    S --> M[+ causal mask]
    M --> SM[softmax rows]
    SM --> O[weights x V]
    O --> C[concat heads] --> WO[x Wo] --> Y[output n x d_model]
```

## What the tests prove (read them like a spec)
| Test | Idea |
|---|---|
| `test_metrics_match_sklearn` | metrics (including AUC with ties) equal sklearn's |
| `test_linear_normal_equation_recovers_true_parameters` | estimator is consistent: recovers the generating weights |
| `test_linear_matches_sklearn_and_gd_converges` | closed form = library; GD converges to the same solution |
| `test_ridge_equivalence_and_shrinkage` | regularisation shrinks weights; mapping of $\lambda$ |
| `test_logistic_close_to_sklearn_with_matching_regularisation` | with $C=1/(n\lambda)$ coefficients agree |
| `test_backprop_matches_numerical_gradients` | analytic = numeric gradients (ReLU and tanh) |
| `test_mlp_solves_xor_that_linear_models_cannot` | linear model about 50% on XOR, MLP above 93%: why non-linearity matters |
| `test_mlp_fits_spirals` | non-linear decision boundary learned |
| `test_causal_mask_blocks_the_future` | upper triangle of attention weights is zero |
| `test_attention_is_permutation_equivariant_without_positions` | attention alone ignores order; positional encodings fix that |

## Tasks
Core:
1. Run tests and the demo; open the three figures and explain each in two sentences.
2. Break things on purpose and watch the tests fail: (a) remove `/ n` from `dZ`, (b) drop `* dact(...)`, (c) remove the `sqrt(d_k)` scaling, (d) forget to subtract the max in `softmax` and feed logits of 1000. Which test catches each?
3. Derive by hand the gradient of softmax cross-entropy with respect to the logits and relate it to the line `dZ[np.arange(n), y] -= 1.0`.
4. Add **early stopping** with a validation set to `MLP.fit` and a test that it stops before the maximum epochs on an easy problem.

Extensions (pick 2):
- **Momentum / RMSProp / learning-rate schedules** (warmup + cosine) and compare convergence curves.
- **Dropout and BatchNorm/LayerNorm** layers with correct train/eval behaviour and gradient checks.
- **Softmax regression** (multinomial logistic) on 3-class blobs; confusion matrix.
- **Decision tree** (Gini impurity) and a random forest from scratch; compare with sklearn.
- **A tiny character-level language model**: embedding + single causal attention block + MLP head, trained on a text file; generate text with temperature sampling (extend the backward pass or port to PyTorch).
- **Port to PyTorch**: re-implement `MLP` with `nn.Module` and `autograd`; verify identical outputs for the same weights.
- **Calibration**: reliability diagram and temperature scaling for the MLP.
- **Convolution**: implement `conv2d` with `numpy` (im2col) and a forward-only 3x3 edge detector on an image.
- **k-NN / embeddings**: build a cosine-similarity search with `argpartition` and a recall@k evaluation against exact search.

## Acceptance checklist
- [ ] All tests pass and you can explain at least five of them
- [ ] You can derive $p-y$ for softmax cross-entropy and the linear regression normal equations
- [ ] You can explain why gradient checking is done on a tiny network with float64
- [ ] You can explain why the MLP solves XOR but logistic regression cannot
- [ ] You can explain why attention scales by $\sqrt{d_k}$, why it needs masks and positional encodings

## Troubleshooting
| Problem | Fix |
|---|---|
| `ModuleNotFoundError: mlscratch` | run from `mini-project` (pytest.ini sets `pythonpath = .`) |
| Gradient check fails slightly | use float64, a small network and `eps=1e-6`; avoid ReLU kinks at 0 |
| MLP stuck at loss ~0.69 on 2 classes | learning rate too small/large; try Adam lr 0.01, normalise inputs |
| Slow gradient check | it loops over every parameter; keep the network tiny |
| Different numbers than the docs | seeds are fixed; check library versions |
