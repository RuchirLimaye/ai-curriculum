def q_learning_update(q_sa: float, reward: float, max_q_next: float, alpha: float = 0.1, gamma: float = 0.99) -> float:
    return q_sa + alpha * (reward + gamma * max_q_next - q_sa)
