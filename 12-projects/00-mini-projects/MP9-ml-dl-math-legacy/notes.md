# 09 - ML, Deep Learning and Math: Notes

Goal: understand what models are, how they learn, how to evaluate them honestly, and how neural networks and transformers work, well enough to use, debug, fine-tune and deploy them (RAG, LLMs, vision) with confidence. Code for most ideas is in `mini-project/` (`mlscratch`).

## Contents
1. The machine-learning problem
2. Math you need (linear algebra, calculus, probability, statistics, information theory)
3. Optimisation and gradient descent
4. Classical ML models
5. Generalisation: overfitting, regularisation, validation
6. Evaluation metrics
7. Feature engineering and pipelines
8. Neural networks and backpropagation
9. Training deep networks in practice
10. Architectures: CNNs, sequence models, transformers
11. Embeddings and similarity search
12. Large language models: pre-training, fine-tuning, inference
13. Computer vision essentials
14. Generative models (brief)
15. ML systems and common failure modes
16. Learning path and practice

---

## 1. The machine-learning problem

A model is a function $f_\theta(x) \approx y$ whose parameters $\theta$ are fitted to data so that it generalises to unseen data.

| Paradigm | Data | Examples |
|---|---|---|
| Supervised | inputs + labels | regression (price), classification (spam), detection |
| Unsupervised | inputs only | clustering, dimensionality reduction, anomaly detection, density estimation |
| Self-supervised | labels derived from the data itself | next-token prediction (LLMs), masked image modelling, contrastive learning |
| Reinforcement learning | rewards from interaction | RLHF fine-tuning, games, robotics |
| Semi/weak supervision, transfer learning | partial labels / pretrained models | fine-tuning, few-shot |

```mermaid
flowchart LR
    P[Problem + metric] --> D[Data: collect, clean, split]
    D --> B[Baseline: simple model / rule]
    B --> M[Model + features]
    M --> T[Train: minimise loss]
    T --> V[Validate: tune, compare]
    V --> E[Final test once]
    E --> S[Deploy + monitor]
    S -->|drift / feedback| D
```
Rules: define the **metric** that matches business value first; build a **baseline** (mean predictor, logistic regression, keyword search); keep a **test set untouched** until the end; look at **errors**, not only the score.

## 2. Math you need

### 2.1 Linear algebra
- **Vector** $x \in \mathbb{R}^d$ (a point/embedding); **matrix** $A \in \mathbb{R}^{m\times n}$ (a linear map); **tensor** = n-dimensional array.
- **Dot product** $a\cdot b=\sum_i a_i b_i = \lVert a\rVert\lVert b\rVert\cos\theta$. **Norms**: $\lVert x\rVert_2=\sqrt{\sum x_i^2}$, $\lVert x\rVert_1=\sum|x_i|$.
- **Cosine similarity** $\cos(a,b)=\dfrac{a\cdot b}{\lVert a\rVert\lVert b\rVert}$; for unit vectors it equals the dot product. Euclidean distance relates: $\lVert a-b\rVert^2 = 2-2\cos(a,b)$ for unit vectors (so ranking by cosine = ranking by L2 on normalised vectors).
- **Matrix multiplication**: $(AB)_{ij}=\sum_k A_{ik}B_{kj}$; shapes $(m,n)\cdot(n,p)\to(m,p)$. A neural layer is $Y=XW+b$ (batch $X\in\mathbb{R}^{N\times d_{in}}$).
- **Transpose, inverse, identity**; solving $Ax=b$ (`np.linalg.solve`), least squares.
- **Eigen-decomposition** $Av=\lambda v$ and **SVD** $A=U\Sigma V^\top$: PCA = SVD of centred data; low-rank approximation (the idea behind **LoRA**: $\Delta W = BA$ with small rank $r$).
- **Rank, orthogonality, projection**; **covariance matrix** $\Sigma=\frac{1}{n}X_c^\top X_c$.
- Curse of dimensionality: in high dimensions distances concentrate; need regularisation and good representations.

### 2.2 Calculus
- **Derivative** = rate of change; **partial derivative** per variable; **gradient** $\nabla_\theta L$ = vector of partials, pointing uphill.
- **Chain rule**: $\dfrac{dL}{dx}=\dfrac{dL}{dy}\dfrac{dy}{dx}$: the engine of backpropagation. For $L(f(g(x)))$ multiply local derivatives along the path.
- Useful derivatives: $\sigma'(z)=\sigma(z)(1-\sigma(z))$, $\tanh'(z)=1-\tanh^2 z$, $\text{ReLU}'(z)=\mathbb{1}[z>0]$, $\dfrac{\partial}{\partial z_i}\text{CE}(\text{softmax}(z),y)=p_i-\mathbb{1}[i=y]$.
- **Jacobian** (matrix of first derivatives of a vector function), **Hessian** (second derivatives; curvature).
- **Convexity**: convex loss has a single global minimum (linear/logistic regression); neural-net losses are non-convex, yet SGD works well in practice.
- **Autodiff**: frameworks (PyTorch, JAX) build a computation graph and apply the chain rule automatically (reverse mode).

### 2.3 Probability
- Random variable, distribution (PMF/PDF), expectation $\mathbb{E}[X]$, variance $\mathrm{Var}(X)=\mathbb{E}[(X-\mu)^2]$, covariance, correlation.
- **Conditional probability** $P(A\mid B)=P(A,B)/P(B)$; **Bayes' rule** $P(A\mid B)=\dfrac{P(B\mid A)P(A)}{P(B)}$ (spam filters, diagnostics; base-rate fallacy: a 99% accurate test for a 1% condition gives only ~50% precision).
- Independence; chain rule $P(x_1,\dots,x_n)=\prod_i P(x_i\mid x_{<i})$: exactly how autoregressive LLMs factorise text.
- Common distributions: Bernoulli/binomial (coin flips, clicks), categorical/multinomial (softmax outputs), Gaussian $\mathcal{N}(\mu,\sigma^2)$ (noise, init), Poisson (counts), exponential, uniform.
- **Law of large numbers**, **central limit theorem** (sample means are approximately normal; standard error $\sigma/\sqrt n$).
- **Maximum likelihood**: choose $\theta$ maximising $\prod_i p(y_i\mid x_i;\theta)$, i.e. minimising the **negative log-likelihood**. Gaussian noise gives MSE; Bernoulli gives binary cross-entropy; categorical gives cross-entropy. **MAP** = MLE + prior (L2 regularisation = Gaussian prior).
- **Sampling** from models: temperature $T$: $p_i\propto \exp(z_i/T)$; top-k, top-p (nucleus) sampling, greedy, beam search.

### 2.4 Statistics
Descriptive stats, confidence intervals, bootstrap, hypothesis tests, p-values, A/B tests, effect sizes, multiple comparisons (see module 07 §9). **Bias-variance trade-off**: $\text{error}=\text{bias}^2+\text{variance}+\text{noise}$.

### 2.5 Information theory
- **Entropy** $H(p)=-\sum_i p_i\log p_i$ (uncertainty); **cross-entropy** $H(p,q)=-\sum_i p_i\log q_i$ (the classification loss); **KL divergence** $D_{KL}(p\Vert q)=H(p,q)-H(p)\ge 0$ (distillation, VAEs, RLHF's KL penalty).
- **Perplexity** $=\exp(\text{average negative log-likelihood per token})$: how "surprised" an LM is; lower is better.
- **Mutual information** (feature relevance). **Bits/nats** units.

## 3. Optimisation and gradient descent

Minimise the loss $L(\theta)=\frac1n\sum_i \ell(f_\theta(x_i),y_i)+\lambda R(\theta)$.

$$\theta \leftarrow \theta - \eta\,\nabla_\theta L(\theta)$$

```mermaid
flowchart LR
    A[init theta] --> B[forward: predictions]
    B --> C[loss]
    C --> D[backward: gradients]
    D --> E[update: theta -= lr * grad]
    E --> B
```
- **Learning rate** $\eta$: too large diverges/oscillates, too small is slow; use schedules (warmup then cosine/linear decay).
- **Batch** (all data), **stochastic** (1 sample), **mini-batch** (32-4096): noisy but fast; batch size interacts with learning rate.
- **Momentum**: $v\leftarrow\beta v+g$; $\theta\leftarrow\theta-\eta v$ smooths oscillations. **RMSProp/Adam**: per-parameter adaptive step sizes (Adam: first and second moment estimates with bias correction); **AdamW** decouples weight decay (default for transformers).
- **Gradient clipping** prevents exploding gradients; **mixed precision** (fp16/bf16) speeds up training; **gradient accumulation** simulates large batches.
- **Loss landscape**: saddle points, plateaus, local minima; normalisation layers, good initialisation (He/Xavier), residual connections make optimisation easier.
- **Closed form** exists for linear regression: $w=(X^\top X)^{-1}X^\top y$ (use `solve`/`lstsq`); costly for big $d$, so use SGD.

## 4. Classical ML models

| Model | Idea | Strengths | Weaknesses | Notes |
|---|---|---|---|---|
| Linear regression | $\hat y=w^\top x+b$, MSE | interpretable, fast | linear only | Ridge (L2), Lasso (L1, sparse) |
| Logistic regression | $p=\sigma(w^\top x+b)$, cross-entropy | strong baseline, calibrated-ish | linear boundary | multinomial = softmax regression |
| k-NN | vote of nearest neighbours | no training | slow inference, scaling-sensitive | basis of vector search |
| Naive Bayes | Bayes + independence | tiny data, text | independence assumption | quick text baseline |
| SVM | max-margin (+ kernels) | good on small/medium data | scaling, tuning | |
| Decision tree | recursive splits | interpretable, no scaling | overfits | |
| Random forest | bagging of trees | robust, little tuning | big models | |
| Gradient boosting (XGBoost, LightGBM, CatBoost) | additive trees fit to residuals | **best on tabular data** | tuning, extrapolation | |
| k-means / GMM | clusters | simple | k must be chosen, shape bias | |
| PCA / UMAP / t-SNE | dimensionality reduction | visualisation, compression | t-SNE/UMAP distort distances | |
| Isolation forest, one-class SVM | anomaly detection | | | |

Tabular data: start with gradient boosting; deep learning shines on images, text, audio, and when representations matter.

## 5. Generalisation: overfitting, regularisation, validation

- **Underfitting**: high error on train and validation (model too simple). **Overfitting**: low train error, high validation error (memorises noise).
- **Learning curves** (error vs data size/epochs) diagnose which: more data helps variance; richer models help bias.
- **Regularisation**: L2/weight decay ($\lambda\lVert w\rVert^2$), L1 (sparsity), dropout, early stopping, data augmentation, smaller models, ensembling, label smoothing, noise injection.
- **Splits**: train (fit), validation (tune hyper-parameters, early stop), test (report once). Typical 70/15/15 or k-fold cross-validation (stratified for imbalance, grouped when samples are related, time-series split for temporal data).
- **Data leakage**: information from outside the training data sneaks in: scaling/imputing on all data before splitting, duplicates across splits, future information, target-derived features. Always **fit preprocessing on train only** (use `Pipeline`).
- **Hyper-parameter search**: grid, random (usually better), Bayesian (Optuna); track experiments (MLflow/W&B).
- **Calibration**: predicted probabilities should match frequencies (reliability curves, Platt/isotonic scaling, temperature scaling).
- **Imbalance**: use PR-AUC/F1 not accuracy; class weights, resampling, threshold tuning, focal loss.
- **Distribution shift**: covariate shift, label shift, concept drift: monitor inputs and outputs in production.

## 6. Evaluation metrics

| Task | Metrics | Notes |
|---|---|---|
| Regression | MSE, RMSE, MAE, $R^2$, MAPE | MAE robust to outliers; RMSE penalises big errors |
| Binary classification | accuracy, precision $=\frac{TP}{TP+FP}$, recall $=\frac{TP}{TP+FN}$, $F_1=\frac{2PR}{P+R}$, ROC-AUC, PR-AUC, log loss | choose threshold by cost of FP vs FN |
| Multiclass | macro/micro/weighted F1, confusion matrix, top-k accuracy | |
| Ranking / retrieval | recall@k, precision@k, MRR, nDCG, MAP | RAG retrieval quality |
| Detection | IoU, mAP@0.5, mAP@0.5:0.95 | vision |
| Segmentation | IoU/Jaccard, Dice | |
| Language modelling | perplexity, bits-per-byte | |
| Text generation | BLEU, ROUGE (weak), BERTScore, **LLM-as-judge**, human eval, task success | evaluate on your own task |
| Calibration | ECE, Brier score | |
| Clustering | silhouette, adjusted Rand index | |

Confusion matrix:
|  | Pred 1 | Pred 0 |
|---|---|---|
| **True 1** | TP | FN |
| **True 0** | FP | TN |

Always report uncertainty (confidence intervals, multiple seeds) and compare to the baseline.

## 7. Feature engineering and pipelines

- Numeric: scaling (standardise, min-max, robust), log transforms for skew, binning. Categorical: one-hot, ordinal, target encoding (leak-prone: use CV), embeddings for high cardinality. Text: TF-IDF, embeddings. Dates: cyclic encodings (sin/cos), lags, rolling stats. Missing: impute + indicator.
- scikit-learn `Pipeline`/`ColumnTransformer` keep preprocessing and model together so that cross-validation is leak-free and deployment is one object (`joblib.dump`).
```python
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import HistGradientBoostingClassifier
pre = ColumnTransformer([("num", StandardScaler(), num_cols), ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols)])
model = Pipeline([("pre", pre), ("clf", HistGradientBoostingClassifier())])
scores = cross_val_score(model, X, y, cv=5, scoring="roc_auc")
```

## 8. Neural networks and backpropagation

**Neuron/layer**: $a^{(l)}=\phi(z^{(l)}),\ z^{(l)}=a^{(l-1)}W^{(l)}+b^{(l)}$. Stacking non-linear layers gives a universal approximator.

| Activation | Formula | Use |
|---|---|---|
| ReLU | $\max(0,z)$ | default hidden |
| GELU / SiLU (Swish) | smooth ReLU-like | transformers, modern nets |
| tanh | $\tanh z$ | RNNs, small nets |
| sigmoid | $1/(1+e^{-z})$ | binary output, gates |
| softmax | $e^{z_i}/\sum_j e^{z_j}$ | multi-class output |

**Loss**: MSE (regression), binary cross-entropy (sigmoid output), categorical cross-entropy (softmax output).

**Backpropagation** (reverse-mode chain rule), for softmax + cross-entropy with batch size $N$:
$$\delta^{(L)}=\frac{1}{N}(P-Y),\qquad \frac{\partial L}{\partial W^{(l)}}={a^{(l-1)}}^\top\delta^{(l)},\qquad \delta^{(l-1)}=\big(\delta^{(l)}{W^{(l)}}^\top\big)\odot\phi'(z^{(l-1)})$$
```mermaid
flowchart LR
    X[input] --> L1[layer 1] --> L2[layer 2] --> L3[logits] --> S[softmax] --> LOSS[loss]
    LOSS -. dL/dlogits .-> L3
    L3 -. delta * W^T .-> L2
    L2 -. delta * W^T .-> L1
```
**Gradient checking**: compare analytic gradients with $\frac{L(\theta+\epsilon)-L(\theta-\epsilon)}{2\epsilon}$; relative error should be below about $10^{-5}$ (done in `mlscratch` tests).
**Initialisation**: He ($\sqrt{2/n_{in}}$) for ReLU, Xavier/Glorot ($\sqrt{1/n_{in}}$) for tanh; never all zeros (symmetry).
**Vanishing/exploding gradients**: deep nets multiply many Jacobians; fixes: ReLU-family, normalisation (BatchNorm/LayerNorm/RMSNorm), residual connections, careful init, gradient clipping.

## 9. Training deep networks in practice

PyTorch skeleton:
```python
model = Net().to(device); opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.01)
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=3e-4, total_steps=steps)
for epoch in range(E):
    model.train()
    for xb, yb in train_loader:
        xb, yb = xb.to(device), yb.to(device)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = F.cross_entropy(model(xb), yb)
        opt.zero_grad(set_to_none=True); loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step()
    model.eval()
    with torch.no_grad(): val = evaluate(model, val_loader)
```
Checklist: overfit one small batch first (loss should go to ~0); check shapes and dtypes; seed everything; normalise inputs; monitor train and validation loss, learning rate, gradient norms; use early stopping and checkpointing; log with TensorBoard/W&B/MLflow; mind `model.train()` vs `model.eval()` (dropout/batch-norm), `torch.no_grad()`; DataLoader `num_workers`, pinned memory; reproducibility vs speed.
Scaling: multi-GPU DDP, FSDP/DeepSpeed ZeRO, gradient checkpointing, mixed precision (bf16), quantisation-aware techniques. **GPU memory** $\approx$ parameters $\times$ (weights + gradients + optimiser states ≈ 16 bytes/param with AdamW in mixed precision) + activations.
Debug recipe: NaN loss -> lower LR, check data for NaN/inf, clip grads, check loss function inputs (logits vs probabilities).

## 10. Architectures: CNNs, sequence models, transformers

### CNNs (vision)
Convolution = learnable local filters with shared weights; output size $\lfloor (n+2p-k)/s\rfloor+1$. Pooling reduces resolution. Hierarchy: edges -> textures -> parts -> objects. ResNet adds skip connections $y=x+F(x)$ (enable depth); EfficientNet, ConvNeXt modernise them. Use **transfer learning**: start from an ImageNet-pretrained backbone, replace the head, fine-tune.

### Sequence models
RNN/LSTM/GRU process tokens sequentially (hard to parallelise, long-range forgetting). Superseded by transformers for most tasks; state-space models (Mamba) are alternatives.

### Transformers
```mermaid
flowchart TB
    T[tokens] --> E[token embeddings + positional info]
    E --> B1
    subgraph B1[Transformer block x N]
        direction TB
        N1[LayerNorm / RMSNorm] --> A[Multi-head self-attention]
        A --> R1[+ residual]
        R1 --> N2[LayerNorm] --> F[Feed-forward MLP: expand 4x, GELU, project]
        F --> R2[+ residual]
    end
    B1 --> H[Final norm] --> LM[Linear head to vocabulary logits]
    LM --> SM[softmax -> next-token distribution]
```
**Self-attention**: each token produces query $q$, key $k$, value $v$ vectors; the output for token $i$ is a weighted mix of all values with weights from query-key similarity:
$$\text{Attention}(Q,K,V)=\operatorname{softmax}\!\Big(\frac{QK^\top}{\sqrt{d_k}}+M\Big)V$$
where $M$ is a **causal mask** ($-\infty$ above the diagonal) in decoder-only LLMs so token $i$ cannot see the future. The $\sqrt{d_k}$ keeps dot products from growing with dimension (softmax saturation). **Multi-head**: run $h$ attention heads in parallel on $d_k=d_{model}/h$ subspaces and concatenate.
- Attention alone is **permutation-equivariant**, so **positional information** is added: sinusoidal, learned, **RoPE** (rotary; standard in modern LLMs), ALiBi.
- Cost: attention is $O(n^2)$ in sequence length $n$ (memory and compute); **FlashAttention** reorders computation to be IO-efficient; **KV cache** stores past keys/values so each new token costs $O(n)$ instead of recomputing; **GQA/MQA** share K/V across heads to shrink the cache.
- Variants: **encoder-only** (BERT: bidirectional, embeddings/classification), **decoder-only** (GPT, Llama: generation), **encoder-decoder** (T5: translation/summarisation), **ViT** (images as patch tokens), **MoE** (route each token to a few expert MLPs: more parameters, similar compute).
- Key sizes: parameters $\approx 12\,L\,d_{model}^2$ for $L$ layers (excluding embeddings); context window; vocabulary size.

### Tokenisation
Subword units (BPE, SentencePiece/Unigram) balance vocabulary size and sequence length. Tokens are not words (about 0.75 words/token in English); different languages and code tokenise differently; cost, latency and context limits are measured in tokens.

## 11. Embeddings and similarity search

- An **embedding** maps an object (word, sentence, image, user) to a vector so that semantic similarity corresponds to geometric closeness. Learned by contrastive objectives (pull positives together, push negatives apart: InfoNCE), language-model pre-training, or supervised tasks.
- **Text embeddings** (sentence-transformers, OpenAI/Cohere/BGE/E5), **image-text** (CLIP/SigLIP share a space), **multi-vector** (ColBERT: token-level late interaction).
- **Similarity**: cosine/dot/L2; normalise vectors; asymmetric query/document prefixes for some models.
- **Search**: exact (matrix multiply, `argpartition` for top-k) vs approximate nearest neighbours (HNSW, IVF-PQ; FAISS, Qdrant, pgvector) trading recall for speed/memory. Memory: $N\times d\times 4$ bytes (float32).
- **Dimensionality reduction/quantisation**: PCA, Matryoshka embeddings (truncate), int8/binary quantisation.
- Evaluate retrieval with recall@k/MRR/nDCG on your own labelled queries (module 04 RAG).

## 12. Large language models: pre-training, fine-tuning, inference

```mermaid
flowchart LR
    PT[Pre-training<br/>next-token prediction on trillions of tokens] --> SFT[Supervised fine-tuning<br/>instruction-response pairs]
    SFT --> PO[Preference tuning<br/>RLHF / DPO / GRPO]
    PO --> SERVE[Serving<br/>quantise, batch, KV cache]
    SERVE --> APP[Prompting, RAG, tools, agents]
```
- **Objective**: minimise $-\sum_t \log p_\theta(x_t\mid x_{<t})$. Scaling laws: loss falls predictably with parameters, data and compute.
- **Adaptation ladder**: prompt -> few-shot -> RAG -> fine-tune (LoRA/QLoRA) -> continued pre-training. **LoRA** freezes $W$ and learns low-rank $\Delta W=BA$ ($r\ll d$): trains <1% of parameters; **QLoRA** adds 4-bit quantised base weights.
- **Alignment**: SFT teaches format; RLHF/DPO optimise preferences with a KL penalty to the reference model; reasoning models use RL on verifiable rewards.
- **Inference**: autoregressive decoding (one token at a time), prefill vs decode phases, batching, KV cache, quantisation (int8/int4/fp8), speculative decoding; latency metrics TTFT and tokens/s.
- **Sampling**: temperature, top-p, top-k, repetition penalties; structured/constrained decoding (JSON schema).
- **Limits**: hallucination, knowledge cut-off, context length, prompt injection, bias, non-determinism, cost.
- **Memory estimate**: weights $\approx$ params $\times$ bytes/param (fp16: 2). 7B -> 14 GB; KV cache $\approx 2\times L\times n_{kv}\times d_{head}\times \text{seq}\times\text{batch}\times\text{bytes}$.

## 13. Computer vision essentials

- Images are tensors $H\times W\times C$; normalise with dataset mean/std; augmentation (flip, crop, colour jitter, mixup/cutmix) for robustness.
- Tasks: classification, detection (YOLO, DETR), segmentation (U-Net, SAM), OCR, depth, pose, tracking, retrieval; metrics IoU/mAP.
- Pretrained backbones (ResNet, ConvNeXt, ViT, DINOv2, CLIP) + fine-tuning beat training from scratch with small data.
- Vision-language models connect an image encoder to an LLM for captioning, VQA, document understanding.
- Diagnostics: confusion matrix, per-class AP, failure-case galleries, Grad-CAM saliency, label-noise checks.

## 14. Generative models (brief)

Autoregressive (LLMs), **diffusion** (learn to denoise: image/video/audio generation, Stable Diffusion/Flux; classifier-free guidance), VAEs (latent variable models), GANs (adversarial, mostly superseded). Guidance for products: evaluate with human preference, safety filters, provenance, licensing.

## 15. ML systems and common failure modes

| Failure | Symptom | Fix |
|---|---|---|
| Data leakage | great validation, poor production | split correctly, pipeline, time-based split |
| Label noise | plateau, inconsistent errors | audit labels, robust losses |
| Class imbalance | high accuracy, zero recall | metrics, weights, resampling, thresholds |
| Train/serve skew | production worse than offline | share preprocessing code, feature store, monitoring |
| Overfitting | train $\ll$ val performance | regularise, augment, more data, simpler model |
| Non-stationarity (drift) | slow decay in production | monitor, retrain, online eval |
| Metric mismatch | model "improves", users unhappy | align metric with objective, human eval |
| Spurious correlations | fails on new contexts | counterfactual tests, diverse data |
| Reproducibility | cannot rebuild results | seeds, versions, tracked experiments, data hashes |
| Fairness/bias | unequal error rates by group | slice metrics, audits, mitigation |
- Responsible use: documentation (model cards/datasheets), privacy, consent, licensing of data and models, human oversight.

## 16. Learning path and practice

```mermaid
flowchart LR
    A[Linear algebra + calculus basics] --> B[Linear/logistic regression from scratch]
    B --> C[Trees, boosting, validation, metrics]
    C --> D[Neural net from scratch: backprop]
    D --> E[PyTorch: CNN, training loops]
    E --> F[Transformers + attention from scratch]
    F --> G[HF transformers, embeddings, fine-tuning]
    G --> H[Modules 03 to 05: LLMs, RAG, vision]
```
Do: the worksheet, MP9 (derive, implement, test), then Kaggle-style tabular project, a PyTorch image classifier with transfer learning, and a minimal GPT (follow Karpathy's "Neural Networks: Zero to Hero"). Read papers selectively: "Attention Is All You Need", ResNet, Adam, LoRA, CLIP, FlashAttention.
