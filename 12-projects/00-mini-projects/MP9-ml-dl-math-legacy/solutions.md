# 09 - ML, Deep Learning and Math: Solutions

Numeric answers in Part B and several Part C solutions are asserted in [solutions_code.py](solutions_code.py) (`python solutions_code.py`, needs numpy and scikit-learn).

## Part A
1. Supervised: predict house price from features (labels given). Unsupervised: cluster customers. Self-supervised: predict the next token from previous text (labels come from the data).
2. Train fits parameters, validation tunes hyper-parameters/early stopping, test gives an unbiased final estimate. Tuning on test overfits to it: the reported score becomes optimistic and fails in production.
3. Overfitting = memorising noise: low training error, high validation error. Reduce with more data/augmentation, regularisation (weight decay, dropout), simpler model, early stopping, ensembling.
4. Leakage = information unavailable at prediction time enters training. Examples: scaling/imputing before the split; features computed using future data; duplicates of the same user in train and test; a feature derived from the label.
5. Fraud is rare (e.g. 0.1%); predicting "not fraud" gives 99.9% accuracy but zero value. Use precision, recall, F1, PR-AUC, cost-weighted metrics, and tune the threshold.
6. Precision matters when false positives are costly (blocking legitimate payments, spam filter deleting real mail). Recall matters when misses are costly (cancer screening, fraud, safety).
7. The gradient points to steepest increase, so the negative gradient decreases the loss locally. Too large a learning rate overshoots/diverges; too small is slow or stalls.
8. It computes how the loss depends on every parameter in a deep composition of functions by multiplying local derivatives layer by layer (backpropagation).
9. With softmax outputs, cross-entropy is the negative log-likelihood of a categorical model (maximum likelihood); gradients are well-behaved ($p-y$), whereas MSE gives vanishing gradients when saturated and is not the natural likelihood.
10. ReLU: $\max(0,z)$, a hidden-layer non-linearity. Softmax: converts logits into a probability distribution over classes (output layer).
11. Dot products of $d_k$-dimensional vectors have variance growing with $d_k$; scaling keeps scores in a range where softmax is not saturated (which would give vanishing gradients).
12. Language models generate left to right and are trained to predict token $t$ from tokens $<t$; the mask prevents seeing the answer (future tokens) during training and keeps train/inference consistent.
13. Attention is permutation-equivariant (it only compares content), so it cannot know order without adding positional information (sinusoidal, learned, RoPE).
14. It stores past keys and values so each new token needs only O(n) attention work instead of recomputing the whole sequence; the cost is memory growing with layers x heads x sequence x batch.
15. LoRA freezes pretrained weights and learns low-rank updates $\Delta W=BA$; only A and B (and their optimiser states) are trained, typically <1% of parameters, so gradients and Adam states are tiny.
16. Temperature rescales logits before softmax. $T\to0$: near-greedy (argmax), deterministic; $T\to\infty$: nearly uniform, random.
17. For unit-length vectors cosine = dot product, and ranking by Euclidean distance matches ranking by cosine ($\lVert a-b\rVert^2=2-2\cos$). For unnormalised vectors they differ.
18. Bias: systematic error from overly simple assumptions (underfitting). Variance: sensitivity to the training sample (overfitting). Total error = bias² + variance + irreducible noise.
19. Input distribution shift (embedding/feature statistics, text length, class mix), prediction distribution shift (confidence histograms), outcome metrics dropping when labels arrive (or LLM-judge/user feedback scores). Monitor with population stability index/KL, Evidently, dashboards and alerts.
20. It gives a reference to judge whether complexity is justified, catches bugs/leakage (a trivial model that scores great suggests leakage), and may be good enough.

## Part B
1. $a\cdot b=5$, $\lVert a\rVert=\sqrt{14}$, $\lVert b\rVert=\sqrt5$, cosine $=5/\sqrt{70}\approx0.5976$.
2. $z=0.5\cdot1-0.25\cdot2+0.1=0.1$; $p=\sigma(0.1)\approx0.5250$; loss $=-\ln0.525\approx0.6444$; $\partial L/\partial w=(p-y)x=-0.475\,(1,2)=(-0.475,-0.950)$; $\partial L/\partial b=-0.475$.
3. $T=1$: $(0.6652,0.2447,0.0900)$; $T=0.5$: $(0.8668,0.1173,0.0159)$ (lower $T$ sharpens). CE for true class 0: $-\ln0.6652\approx0.4076$.
4. $P=\dfrac{0.99\cdot0.01}{0.99\cdot0.01+0.05\cdot0.99}\approx0.167$. Only about 1 in 6 positives is truly ill because the condition is rare (base-rate effect); a second confirmatory test is needed.
5. Accuracy $970/1000=0.97$; precision $40/50=0.80$; recall $40/60\approx0.667$; $F_1\approx0.727$. Note accuracy looks great while one third of positives are missed.
6. (a) $13\times10^9\times2$ B $=26$ GB; (b) $13\times10^9\times16$ B $\approx208$ GB (plus activations: multi-GPU/FSDP or LoRA); (c) $10^6\times768\times4=3.07$ GB.
7. $(784\cdot128+128)+(128\cdot64+64)+(64\cdot10+10)=100{,}480+8{,}256+650=109{,}386$.
8. $\lfloor(224+6-7)/2\rfloor+1=112$; parameters $7\cdot7\cdot3\cdot64+64=9{,}472$.
9. Blocks $12\cdot12\cdot768^2\approx84.9$M plus embeddings $50{,}257\cdot768\approx38.6$M gives about 123.5M (GPT-2 small is about 124M).
10. $f'(x)=2x-4$. $x_1=0-0.1(-4)=0.4$; $x_2=0.4-0.1(0.8-4)=0.72$. Minimum at $x=2$, $f=1$.
11. $e^{2.3}\approx9.97$: the model is as uncertain as choosing among about 10 equally likely tokens.
12. $-(0.5\log_2 0.5+2\cdot0.25\log_2 0.25)=0.5+1.0=1.5$ bits.
13. Scores $=(1/\sqrt2,0)=(0.7071,0)$; weights $=(0.6698,0.3302)$; output $=0.6698(1,2)+0.3302(3,4)\approx(1.6605,2.6605)$.
14. $2\cdot32\cdot8\cdot128\cdot4096\cdot2$ B $=536{,}870{,}912$ B $=0.5$ GiB per sequence (factor 2 for K and V).
15. $z_1=1$, $h=1$, $\hat y=-1$, $L=\frac12(-2)^2=2$. $\partial L/\partial\hat y=-2$; $\partial L/\partial w_2=-2\cdot h=-2$; $\partial L/\partial w_1=-2\cdot w_2\cdot\mathbb 1[z_1>0]\cdot x=-2\cdot(-1)\cdot1\cdot2=4$.

## Part C (guidance; see code for 1, 2, 3, 4, 5, 9, 10, 12, 13)
- **C6 learning curves**: if train and validation errors are both high and close -> high bias (underfitting; add capacity/features). If train low and validation high with a large gap -> high variance (more data, regularisation). Use `sklearn.model_selection.learning_curve`.
- **C7 leakage**: with `StandardScaler().fit(all_X)` the test points influence the mean/std; the effect is small on big clean data but can inflate scores noticeably with tiny datasets, target encoding or feature selection done before the split. Correct: `Pipeline` inside cross-validation.
- **C8 CV comparison**: `cross_validate(pipe, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=0), scoring="roc_auc")`; compare fold-by-fold differences (paired), report mean ± std; do not claim a win if the difference is within noise.
- **C11 positional encoding**: the dot product $PE_p\cdot PE_q=\sum_i\cos(\omega_i(p-q))$ depends only on $p-q$ (a trigonometric identity), which is why relative offsets are representable.
- **C14 PyTorch**: `nn.Sequential(nn.Linear(2,32), nn.Tanh(), nn.Linear(32,32), nn.Tanh(), nn.Linear(32,2))`, `nn.CrossEntropyLoss`, `torch.optim.Adam(lr=0.01)`, batch size 32, 300 epochs: curves should be nearly identical to `mlscratch` (differences arise from init and shuffling).
- **C15 error analysis**: look at label noise, ambiguous examples, rare sub-groups, input quality (blur, truncation), spurious cues; fix data first, then the model.

## Part D
1. $\ln 10\approx2.303$ is exactly the loss of a uniform prediction: the network predicts nothing. Check: learning rate (too small or too large), labels shuffled/misaligned, inputs not normalised, a missing non-linearity or frozen parameters, gradients not flowing (`requires_grad`, zeroed optimiser), softmax applied twice, data pipeline bug. Test by overfitting a small batch.
2. Classic overfitting: apply early stopping at the validation minimum, stronger regularisation, augmentation, more data, smaller model, lower learning rate near the end.
3. Exploding values: lower the learning rate, gradient clipping, check for inf/NaN in inputs, use stable loss functions (`log_softmax`), mixed-precision loss scaling or bf16, check division by zero/log of zero.
4. Leakage or train/serve skew or distribution shift: check for duplicates/time leakage, re-run preprocessing identically, compare feature distributions offline vs online, validate on a recent time-based split, monitor.
5. Overfitting/catastrophic forgetting: too many epochs/high LR, tiny narrow dataset. Use a lower LR, fewer epochs, LoRA, mix in general data, evaluate on a held-out and general benchmark, early stop.
6. Short queries lack context; embedding model/domain mismatch; need query rewriting/expansion, hybrid (BM25) search, a domain-tuned embedding model, prefixes (`query:` for E5), reranking, and evaluation on real queries.
7. mAP@0.5 is lenient and dominated by large objects; check AP for small objects, resolution/anchors, augmentation (mosaic, scale), higher input size, tiled inference, and data containing small-object examples.
8. A 1-point gain on 500 examples is within noise (standard error about $\sqrt{0.9\cdot0.1/500}\approx1.3\%$). Use a paired test (McNemar) or bootstrap CI of the difference, more data, multiple seeds, and check practical impact.

## Part E
1. 1.
2. $\ln 4\approx1.386$.
3. AdamW.
4. Non-linear activation functions (ReLU, GELU, tanh).
5. Switches layers like dropout and batch norm to inference behaviour (dropout off, batch-norm uses running statistics); wrap inference in `torch.no_grad()` separately.
