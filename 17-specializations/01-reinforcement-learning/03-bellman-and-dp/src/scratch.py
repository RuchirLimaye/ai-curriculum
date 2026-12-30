"""Track A: Exact Value Iteration and Policy Iteration in NumPy."""
import numpy as np

ACTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # U, R, D, L


def build_gridworld_mdp(size: int = 4, wall: tuple[int, int] = (1, 1), goal: tuple[int, int] = (3, 3), slip: float = 0.0):
    """Build (P, R, n_states, n_actions) for a GridWorld MDP."""
    n_s = size * size
    n_a = 4
    P = np.zeros((n_s, n_a, n_s))
    R = np.zeros((n_s, n_a, n_s))
    goal_id = goal[0] * size + goal[1]
    wall_id = wall[0] * size + wall[1]

    def move(r: int, c: int, a: int) -> int:
        dr, dc = ACTIONS[a]
        nr = int(np.clip(r + dr, 0, size - 1))
        nc = int(np.clip(c + dc, 0, size - 1))
        nid = nr * size + nc
        return r * size + c if nid == wall_id else nid

    for r in range(size):
        for c in range(size):
            s = r * size + c
            if s == goal_id:
                P[s, :, s] = 1.0
                continue
            for a in range(n_a):
                if slip == 0.0:
                    ns = move(r, c, a)
                    P[s, a, ns] = 1.0
                    R[s, a, ns] = 10.0 if ns == goal_id else -1.0
                else:
                    for a_actual, prob in [(a, 1.0 - slip), ((a + 1) % 4, slip / 2), ((a - 1) % 4, slip / 2)]:
                        ns = move(r, c, a_actual)
                        P[s, a, ns] += prob
                        R[s, a, ns] = 10.0 if ns == goal_id else -1.0
    return P, R


def value_iteration(P: np.ndarray, R: np.ndarray, gamma: float = 0.9, tol: float = 1e-6, max_iter: int = 500):
    """Run Value Iteration and return (V*, pi*, deltas)."""
    n_s, n_a, _ = P.shape
    V = np.zeros(n_s)
    deltas: list[float] = []
    for _ in range(max_iter):
        Q = np.sum(P * (R + gamma * V[None, None, :]), axis=2)
        V_new = np.max(Q, axis=1)
        delta = float(np.max(np.abs(V_new - V)))
        deltas.append(delta)
        V = V_new
        if delta < tol:
            break
    Q = np.sum(P * (R + gamma * V[None, None, :]), axis=2)
    pi = np.argmax(Q, axis=1)
    return V, pi, deltas


def policy_iteration(P: np.ndarray, R: np.ndarray, gamma: float = 0.9, max_iter: int = 100):
    """Run Policy Iteration and return (V*, pi*)."""
    n_s, n_a, _ = P.shape
    pi = np.zeros(n_s, dtype=int)
    V = np.zeros(n_s)
    for _ in range(max_iter):
        # Policy evaluation
        for _ in range(200):
            V_new = np.array([np.sum(P[s, pi[s]] * (R[s, pi[s]] + gamma * V)) for s in range(n_s)])
            if np.max(np.abs(V_new - V)) < 1e-7:
                V = V_new
                break
            V = V_new
        # Policy improvement
        Q = np.sum(P * (R + gamma * V[None, None, :]), axis=2)
        new_pi = np.argmax(Q, axis=1)
        if np.array_equal(new_pi, pi):
            break
        pi = new_pi
    return V, pi
