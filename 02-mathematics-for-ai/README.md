# 02 - Mathematics for AI

Rigorous mathematical foundations for Machine Learning, Deep Learning, Computer Vision, and Large Language Models. Every module includes intuition, formal definitions, step-by-step derivations, worked numerical examples, pure-Python implementations, controlled experiments, and unit tests.

Prerequisites: [01-foundations/04-python-programming](../01-foundations/04-python-programming/notes.md), [01-foundations/05-python-scientific-computing](../01-foundations/05-python-scientific-computing/notes.md).

## Modules

```mermaid
flowchart LR
    M1[01 Linear Algebra] --> M3[03 Multivariable Calculus]
    M2[02 Differential Calculus] --> M3
    M3 --> M6[06 Optimization]
    M4[04 Probability Theory] --> M5[05 Statistical Inference]
    M4 --> M7[07 Information Theory]
    M5 --> M6
    M1 --> M8[08 Numerical Computing]
    M6 --> ML[03 Classical ML]
    M3 --> DL[04 Deep Learning]
```

| # | Module | Core Topics |
|---|---|---|
| 01 | [Linear Algebra](01-linear-algebra/README.md) | Vectors, matrices, linear maps, vector spaces, rank, eigenvalues, SVD, PCA, norms, projections, positive definite matrices |
| 02 | [Differential Calculus](02-differential-calculus/README.md) | Limits, derivatives, chain rule, Taylor series, numerical differentiation, 1D computational graphs |
| 03 | [Multivariable Calculus](03-multivariable-calculus/README.md) | Partial derivatives, gradients, Jacobians, Hessians, matrix calculus, reverse-mode autodiff |
| 04 | [Probability Theory](04-probability-theory/README.md) | Conditional probability, Bayes' theorem, distributions (Bernoulli/Binomial/Gaussian/Poisson), expectation, covariance, Jensen's inequality |
| 05 | [Statistical Inference](05-statistical-inference/README.md) | MLE, MAP, confidence intervals, hypothesis testing, p-values, bias-variance decomposition |
| 06 | [Optimization](06-optimization/README.md) | Convexity, GD, SGD, Momentum, RMSProp, Adam/AdamW, LR schedules, L1/L2, constrained optimization |
| 07 | [Information Theory](07-information-theory/README.md) | Entropy, cross-entropy, KL divergence, Gibbs' inequality, mutual information, information gain |
| 08 | [Numerical Computing](08-numerical-computing/README.md) | IEEE 754 precision, conditioning, catastrophic cancellation, log-sum-exp, vectorization |
