# 09 - ML, Deep Learning and Math: Worksheet

Use pen and paper for Part B, code for Part C. Reference answers and runnable checks: `solutions.md`, `solutions_code.py`.

## Part A: Concepts
1. Supervised vs unsupervised vs self-supervised: one example each.
2. Why do we need separate train, validation and test sets? What goes wrong if you tune on the test set?
3. Describe overfitting and three ways to reduce it.
4. What is data leakage? Give two realistic examples.
5. Why is accuracy a poor metric for fraud detection? Which metrics would you use?
6. Precision vs recall: give a scenario where each is more important.
7. Why does gradient descent use the negative gradient? What happens if the learning rate is too large or too small?
8. What problem does the chain rule solve in neural networks?
9. Why is cross-entropy used for classification instead of MSE?
10. What do ReLU and softmax do, and where are they used?
11. Why does self-attention divide by $\sqrt{d_k}$?
12. Why do decoder-only language models use a causal mask?
13. Why do transformers need positional encodings?
14. What does the KV cache save, and what does it cost?
15. What does LoRA change, and why does it need less memory to train?
16. What is temperature in sampling? What happens at $T\to0$ and $T\to\infty$?
17. Cosine similarity vs dot product vs Euclidean distance: when are they equivalent?
18. What is the difference between bias and variance (in the error decomposition)?
19. Name three signs that a deployed model is drifting and how you would monitor them.
20. Why is a baseline model important?

## Part B: Calculations
1. Cosine similarity of $a=(1,2,3)$ and $b=(2,0,1)$.
2. Logistic regression, one example: $x=(1,2)$, $w=(0.5,-0.25)$, $b=0.1$, label $y=1$. Compute $z$, $p=\sigma(z)$, the loss $-\log p$, and the gradients $\partial L/\partial w$ and $\partial L/\partial b$.
3. Softmax of logits $(2,1,0)$; then with temperature $T=0.5$. Cross-entropy loss if the true class is index 0 (for $T=1$).
4. Bayes: disease prevalence 1%, test sensitivity 99%, specificity 95%. What is $P(\text{disease}\mid\text{positive})$? Interpret.
5. Confusion matrix TP=40, FP=10, FN=20, TN=930: accuracy, precision, recall, $F_1$.
6. Memory: (a) 13B parameters in fp16 for inference; (b) training the same model with AdamW in mixed precision at about 16 bytes per parameter; (c) 1,000,000 embeddings of dimension 768 in float32.
7. Parameter count of an MLP with layers 784 -> 128 -> 64 -> 10 (weights and biases).
8. Convolution: input $224\times224$, kernel 7, stride 2, padding 3: output size? Number of parameters for a conv layer with 3 input channels, 64 output channels, kernel $7\times7$ (with bias)?
9. Approximate parameters of a transformer with $L=12$, $d_{model}=768$, vocabulary 50,257 (use $12Ld^2$ plus embeddings).
10. Gradient descent by hand on $f(x)=x^2-4x+5$ from $x_0=0$ with $\eta=0.1$: compute $x_1,x_2$. Where is the minimum?
11. A language model has average negative log-likelihood 2.3 nats per token. What is the perplexity?
12. Entropy in bits of the distribution $(0.5,0.25,0.25)$.
13. Single-query attention: $Q=(1,0)$, $K=\begin{pmatrix}1&0\\0&1\end{pmatrix}$, $V=\begin{pmatrix}1&2\\3&4\end{pmatrix}$, $d_k=2$. Compute attention weights and output.
14. KV cache size: $L=32$ layers, 8 KV heads, head dim 128, sequence 4096, batch 1, fp16.
15. Backprop by hand: one hidden neuron network $\hat y=w_2\,\mathrm{ReLU}(w_1x)$, $x=2$, $w_1=0.5$, $w_2=-1$, target $y=1$, loss $\frac12(\hat y-y)^2$. Compute $\partial L/\partial w_1$ and $\partial L/\partial w_2$.

## Part C: Coding tasks (NumPy first, then scikit-learn to compare)
1. **k-NN classifier**: `fit`, `predict(X, k)` with Euclidean distance, majority vote; compare accuracy with sklearn's `KNeighborsClassifier` on `make_blobs`.
2. **PCA via SVD**: centre data, SVD, project to $k$ components, return explained variance ratio; verify against sklearn `PCA` (up to sign).
3. **k-means** (Lloyd's algorithm) with k-means++ style or random init, convergence check, inertia; compare inertia with sklearn.
4. **Threshold selection**: given scores and labels, find the threshold giving at least 90% recall with maximum precision; report precision/recall at that threshold.
5. **Adam from scratch**: minimise a 2-D quadratic $f(x,y)=x^2+10y^2$ with SGD, momentum and Adam; plot or print loss after 50 steps.
6. **Learning curves**: train logistic regression on increasing fractions of the data; plot train and validation scores; diagnose bias vs variance.
7. **Leakage experiment**: standardise the whole dataset before splitting vs fit on train only, on a dataset where it matters (tiny data, strong outliers); show the difference and explain.
8. **Cross-validation**: stratified 5-fold CV for two models (logistic regression and gradient boosting) with a `Pipeline`; report mean $\pm$ std and a paired comparison.
9. **Softmax + CE gradient check**: verify $\partial L/\partial z = p - y$ numerically for random logits.
10. **Attention**: implement scaled dot-product attention with a causal mask; show that changing a future token does not change earlier outputs.
11. **Positional encoding**: implement sinusoidal encoding; show that the dot product between positions depends mostly on their distance.
12. **Embedding search**: build 10,000 random unit vectors (dim 128); implement exact top-k by matrix multiply and by `argpartition`; time both; then add a planted near-duplicate and confirm it is retrieved.
13. **Calibration**: compute a reliability table (10 bins) for a logistic regression's probabilities; compute ECE.
14. **PyTorch** (if installed): the same MLP as `mlscratch` on spirals; compare the training curve with your NumPy version.
15. **Error analysis**: take a trained classifier, list the 20 most confident wrong predictions and hypothesise causes.

## Part D: Debugging scenarios (explain likely causes and checks)
1. Training loss is 2.30 and not decreasing for a 10-class problem (softmax). Initial loss expectation?
2. Validation loss starts increasing at epoch 5 while training loss keeps decreasing.
3. Loss becomes NaN after a few hundred steps.
4. Model has 99% accuracy offline but performs poorly in production.
5. A fine-tuned LLM is great on training examples but poor on new inputs and has forgotten general abilities.
6. An embedding-based search returns unrelated results for short queries.
7. A detector has high mAP@0.5 but misses small objects in production.
8. Accuracy improved from 91% to 92% on a 500-example test set. Is it real? How would you decide?

## Part E: Quick quiz
1. Softmax outputs always sum to what?
2. What is the loss value for a 4-class problem with a uniform prediction?
3. Which optimiser is the default for transformers?
4. Which technique introduces non-linearity?
5. What does `model.eval()` change?
