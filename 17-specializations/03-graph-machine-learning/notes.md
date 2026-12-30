# 03 - Graph Machine Learning (Optional Specialization) — Notes

## 1. Problem Statement
Learn representations on irregular relational graphs (molecules, knowledge graphs, fraud networks) via message passing.

## 2. Prerequisites
[02-mathematics-for-ai/01-linear-algebra](../../02-mathematics-for-ai/01-linear-algebra/README.md), [04-deep-learning/01-neural-network-fundamentals](../../04-deep-learning/01-neural-network-fundamentals/README.md)

## 3. Intuitive Explanation
GNNs update each node's embedding by aggregating transformed embeddings of its neighbors: GCN uses symmetric degree normalization $\tilde{D}^{-1/2}\tilde{A}\tilde{D}^{-1/2}$; GraphSAGE samples fixed-size neighborhoods; GAT learns attention weights over edges.

## 4. Formal Definition
- **GCN propagation:** $H^{(l+1)} = \sigma(\tilde{D}^{-1/2}\tilde{A}\tilde{D}^{-1/2} H^{(l)} W^{(l)})$ where $\tilde{A} = A + I$.

## 5. Mathematical Derivation
Symmetric normalization prevents high-degree hub nodes from exploding feature scales.

## 6. Worked Examples
A 2-node connected graph with self-loops has $\tilde{d}_0 = \tilde{d}_1 = 2$, so normalized edge weight $= 1/\sqrt{2\cdot 2} = 0.5$.

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
Fraud rings, molecule property prediction, GraphRAG entity/community embeddings.

## 9. Limitations & Failure Modes
Over-smoothing collapses all node representations to a constant after $>4$–$6$ GNN layers.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
Kipf & Welling (2017), *GCN*; Hamilton et al. (2017), *GraphSAGE*; Veličković et al. (2018), *GAT*.
