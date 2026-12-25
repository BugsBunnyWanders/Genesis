"""Independent four-unit recurrent controllers, batched across the population."""
import numpy as np

HIDDEN = 4
ACTIONS = 3
# Two chemical readings, energy, four memory values, a bias.
ENCODER_SIZE = HIDDEN * (3 + HIDDEN + 1)
GENES = ENCODER_SIZE + ACTIONS * (HIDDEN + 1)


def decide(genome, memory, learned, sensors, rng):
    """Choose left, straight or right. Return the policy gradient for each cell."""
    n = len(genome)
    encoder = genome[:, :ENCODER_SIZE].reshape(n, HIDDEN, -1)
    inherited = genome[:, ENCODER_SIZE:].reshape(n, ACTIONS, HIDDEN + 1)
    inputs = np.column_stack((sensors, memory, np.ones(n)))
    state = np.tanh(np.einsum("bij,bj->bi", encoder, inputs))
    features = np.column_stack((state, np.ones(n)))
    scores = np.einsum("bij,bj->bi", inherited + learned, features)
    probs = np.exp(scores - scores.max(axis=1, keepdims=True))
    probs /= probs.sum(axis=1, keepdims=True)
    thresholds = probs.cumsum(axis=1)[:, :-1]
    choice = (rng.random((n, 1)) > thresholds).sum(axis=1)
    # d log P(action) / d output weights for a softmax policy.
    gradient = (np.eye(ACTIONS)[choice] - probs)[:, :, None] * features[:, None, :]
    return choice - 1, state, gradient
