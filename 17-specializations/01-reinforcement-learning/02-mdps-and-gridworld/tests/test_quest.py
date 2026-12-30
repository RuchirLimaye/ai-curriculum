"""Quest 02 tests: GridWorld MDP transitions and discounted return."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import GridWorld, discounted_return
from src.real_tool import rollout_policy


class TestMDPGridWorldQuest(unittest.TestCase):
    def test_discounted_return_exact(self):
        self.assertAlmostEqual(discounted_return([-1.0, -1.0, 10.0], gamma=0.9), 6.2, places=6)
        self.assertAlmostEqual(discounted_return([-1.0, -1.0, 10.0], gamma=0.0), -1.0, places=6)

    def test_gridworld_wall_and_goal(self):
        env = GridWorld()
        env.reset()
        # Move right to (0,1), then down into wall (1,1) -> stays at (0,1)
        env.step(1)
        s, r, done = env.step(2)
        self.assertEqual(s, (0, 1))
        self.assertEqual(r, -1.0)
        self.assertFalse(done)

    def test_optimal_rollout_reaches_goal_in_6_steps(self):
        env = GridWorld()
        traj, rewards = rollout_policy(env, lambda s: 1 if s[1] < 3 and (s[0], s[1] + 1) != env.wall else 2)
        self.assertEqual(traj[-1], (3, 3))
        self.assertEqual(len(rewards), 6)


if __name__ == "__main__":
    unittest.main()
