# 09 - ML, Deep Learning and Math: Cheatsheet

## Linear algebra
| Concept | Formula / code |
|---|---|
| dot product | $a\cdot b=\sum a_ib_i$ ; `a @ b` |
| L2 norm | $\lVert x\rVert=\sqrt{\sum x_i^2}$ ; `np.linalg.norm(x)` |
| cosine similarity | $\frac{a\cdot b}{\lVert a\rVert\lVert b\rVert}$ |
| matmul shapes | $(m,n)\cdot(n,p)\to(m,p)$ |
| linear layer | $Y=XW+b$, $X:(N,d_{in}), W:(d_{in},d_{out})$ |
| solve $Ax=b$ | `np.linalg.solve(A, b)` |
| least squares | $w=(X^\top X)^{-1}X^\top y$ ; `np.linalg.lstsq` |
| SVD / PCA | $A=U\Sigma V^\top$ ; PCA = SVD of centred data |
| low rank (LoRA) | $\Delta W=BA$, $B:(d,r), A:(r,k)$ |

## Calculus
$\sigma'=\sigma(1-\sigma)$, $\tanh'=1-\tanh^2$, ReLU$'=\mathbb 1[z>0]$, $\frac{d}{dx}\log x=\frac1x$, $\frac{d}{dx}e^x=e^x$.
Chain rule: $\frac{dL}{dx}=\frac{dL}{dy}\frac{dy}{dx}$. Softmax + CE gradient wrt logits: $p-y_{\text{onehot}}$. MSE: $\frac{2}{n}(\hat y-y)$.

## Probability / information
| Item | Formula |
|---|---|
| Bayes | $P(A\mid B)=\frac{P(B\mid A)P(A)}{P(B)}$ |
| expectation / variance | $\mathbb E[X]$, $\mathrm{Var}=\mathbb E[X^2]-\mathbb E[X]^2$ |
| standard error | $\sigma/\sqrt n$ ; 95% CI $\bar x\pm1.96\,SE$ |
| softmax with temperature | $p_i=\frac{e^{z_i/T}}{\sum_j e^{z_j/T}}$ |
| entropy | $H=-\sum p\log p$ |
| cross-entropy | $-\sum p\log q$ ; classification loss $-\log p_{y}$ |
| KL | $D_{KL}(p\Vert q)=\sum p\log\frac pq$ |
| perplexity | $\exp(\text{mean NLL per token})$ |

## Losses
| Task | Loss |
|---|---|
| regression | MSE, MAE, Huber |
| binary | BCE $-[y\log p+(1-y)\log(1-p)]$ |
| multiclass | cross-entropy on softmax (use logits: `F.cross_entropy`) |
| ranking / embeddings | contrastive / InfoNCE, triplet |
| LLM | next-token cross-entropy |

## Optimisers and training
| Item | Rule of thumb |
|---|---|
| SGD | lr 0.01-0.1, momentum 0.9 |
| Adam / AdamW | lr 1e-4 to 3e-4 (transformers), weight decay 0.01-0.1 |
| LR schedule | warmup then cosine/linear decay |
| batch size | as large as memory allows; scale lr accordingly |
| init | He for ReLU, Xavier for tanh |
| regularise | weight decay, dropout 0.1-0.5, augmentation, early stopping |
| sanity check | overfit one batch to ~0 loss; initial CE $\approx\log(\text{classes})$ |
| NaN loss | lower lr, clip grads, check data, check inputs to loss |

## Metrics
| | |
|---|---|
| precision | $TP/(TP+FP)$ |
| recall | $TP/(TP+FN)$ |
| F1 | $2PR/(P+R)$ |
| accuracy | $(TP+TN)/N$ (bad with imbalance) |
| ROC-AUC | P(random positive ranked above random negative) |
| PR-AUC | prefer under heavy imbalance |
| $R^2$ | $1-SS_{res}/SS_{tot}$ |
| retrieval | recall@k, MRR, nDCG |
| detection | IoU, mAP |

## scikit-learn
```python
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold, GridSearchCV
from sklearn.pipeline import Pipeline; from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import classification_report, roc_auc_score, confusion_matrix
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=0)
pipe = Pipeline([("sc", StandardScaler()), ("clf", LogisticRegression(max_iter=1000))]).fit(Xtr, ytr)
print(classification_report(yte, pipe.predict(Xte)))
```

## PyTorch essentials
```python
x = torch.tensor(data, dtype=torch.float32, device=dev); x.shape; x.to("cuda"); x.detach().cpu().numpy()
model.train(); model.eval(); with torch.no_grad(): ...
opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
torch.save(model.state_dict(), "m.pt"); model.load_state_dict(torch.load("m.pt"))
```

## Transformer numbers
| Quantity | Formula |
|---|---|
| attention | $\mathrm{softmax}(QK^\top/\sqrt{d_k}+M)V$ |
| params per layer | $\approx12\,d_{model}^2$ |
| total params | $\approx12\,L\,d_{model}^2+V\,d_{model}$ |
| weight memory | params $\times$ bytes (fp16/bf16 2, int8 1, int4 0.5) |
| Adam training memory | $\approx16$ bytes/param + activations |
| KV cache | $2\cdot L\cdot n_{kv\_heads}\cdot d_{head}\cdot \text{seq}\cdot\text{batch}\cdot\text{bytes}$ |
| embeddings store | $N\cdot d\cdot4$ bytes (fp32) |
| tokens | ~0.75 English words per token |

## Model choice quick guide
| Data / task | Start with |
|---|---|
| tabular | gradient boosting (LightGBM/XGBoost) |
| small text classification | TF-IDF + logistic regression, then fine-tune a small transformer |
| semantic search | pretrained embeddings + ANN index (+ reranker) |
| images (small data) | pretrained backbone + fine-tune |
| detection | YOLO fine-tune |
| generation / chat | hosted or open LLM + prompt/RAG, then LoRA if needed |
| time series | baselines (seasonal naive), then boosting/ARIMA/deep |

## Debugging ML
1. Wrong shape/dtype? 2. Data leak? 3. Labels sane? 4. Baseline beaten? 5. Overfit tiny set? 6. LR too high/low? 7. Train vs eval mode? 8. Preprocessing identical at inference? 9. Metric correct and suited? 10. Look at 50 errors by hand.
