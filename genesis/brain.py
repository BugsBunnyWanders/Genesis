"""Independent recurrent controllers, batched across the population."""
import numpy as np

HIDDEN = 4
ACTIONS = 3
# The original four units retain their random streams at every width.
ENCODER_SIZE = HIDDEN * (3 + HIDDEN + 1)
GENES = ENCODER_SIZE + ACTIONS * (HIDDEN + 1)


def unpack(genome, hidden):
    """Views of the input/recurrent matrix and action matrix, bias last."""
    split = hidden * (hidden + 4)
    n = len(genome)
    return (genome[:, :split].reshape(n, hidden, hidden + 4),
            genome[:, split:].reshape(n, ACTIONS, hidden + 1))


def draw_genome(rng, extra_rng, n, hidden, sd):
    """Draw founders or mutations without shifting position and action draws."""
    core = rng.normal(0, sd, (n, GENES))
    if hidden == HIDDEN:
        return core
    count = hidden * (hidden + 4) + ACTIONS * (hidden + 1)
    genome = extra_rng.normal(0, sd, (n, count))
    old, head = unpack(core, HIDDEN)
    new, output = unpack(genome, hidden)
    new[:, :HIDDEN, :3 + HIDDEN] = old[:, :, :-1]
    new[:, :HIDDEN, -1] = old[:, :, -1]
    output[:, :, :HIDDEN] = head[:, :, :-1]
    output[:, :, -1] = head[:, :, -1]
    return genome


def draw_channels(rng, extra_rng, n, hidden, sd, channels=1):
    """Independent rows for a scalar signal or the two motion readings."""
    shape = (channels,) if channels > 1 else ()
    core = rng.normal(0, sd, (n, HIDDEN, *shape))
    if hidden == HIDDEN:
        return core
    extra = extra_rng.normal(0, sd, (n, hidden - HIDDEN, *shape))
    return np.concatenate((core, extra), axis=1)


class Plasticity:
    """Lifetime changes to the recurrent controller, separate from its genome.

    Each row takes food, energy, previous state, bias, motion and incoming
    signal in that order. Absent channels have zero input. Only the cell's
    own actions receive credit. Other cells' broadcasts are observations.
    """

    STEPS = 4

    def __init__(self, n, hidden):
        self.offset = np.zeros((n, hidden, hidden + 7))
        self.trace = np.zeros_like(self.offset)
        self.history = []

    def accumulate(self, inputs, state, recurrent, derivative):
        """Backpropagate one log action probability through up to four states."""
        # Save the effective recurrent weights that produced each transition.
        # The earlier weights can differ from today's after learning.
        self.history.insert(0, (inputs, state, recurrent))
        self.trace *= .8
        for x, h, w in self.history:
            delta = derivative * (1 - h * h)
            self.trace += delta[:, :, None] * x[:, None, :]
            derivative = np.einsum("bij,bi->bj", w, delta)
        del self.history[self.STEPS - 1:]

    def renew(self, alive, count):
        def survivors(a):
            return np.concatenate((a[alive], np.zeros((count, *a.shape[1:]))))
        self.offset = survivors(self.offset)
        self.trace = survivors(self.trace)
        self.history = [tuple(survivors(a) for a in entry) for entry in self.history]


def decide(genome, memory, learned, sensors, rng):
    """Choose left, straight or right. Return the policy gradient for each cell."""
    return decide_with_controls(genome, memory, learned, sensors, rng)[:3]


def _policy(activation, weights, draw):
    state = np.tanh(activation)
    features = np.column_stack((state, np.ones(len(state))))
    scores = np.einsum("bij,bj->bi", weights, features)
    probs = np.exp(scores - scores.max(axis=1, keepdims=True))
    probs /= probs.sum(axis=1, keepdims=True)
    thresholds = probs.cumsum(axis=1)[:, :-1]
    choice = (draw > thresholds).sum(axis=1)
    return choice, state, features, probs


def decide_with_controls(genome, memory, learned, sensors, rng, signal=None, motion=None,
                         *, plasticity=None, incoming=None, motion_inputs=None):
    """Replay each enabled input separately, preserving the other and the draw."""
    n = len(genome)
    encoder, inherited = unpack(genome, memory.shape[1])
    inputs = np.column_stack((sensors, memory, np.ones(n)))
    if plasticity is not None:
        encoder = encoder + plasticity.offset[:, :, :-3]
        if motion is not None:
            motion = motion + np.einsum("bij,bj->bi", plasticity.offset[:, :, -3:-1], motion_inputs)
        if signal is not None:
            signal = signal + plasticity.offset[:, :, -1] * incoming[:, None]
    activation = np.einsum("bij,bj->bi", encoder, inputs)
    weights = inherited + learned
    draw = rng.random((n, 1))
    muted = blind = None
    if motion is not None:
        without_motion = activation if signal is None else activation + signal
        blind = _policy(without_motion, weights, draw)[0] - 1
        activation += motion
    if signal is not None:
        muted = _policy(activation, weights, draw)[0] - 1
        activation += signal
    choice, state, features, probs = _policy(activation, weights, draw)
    # d log P(action) / d output weights for a softmax policy.
    error = np.eye(ACTIONS)[choice] - probs
    gradient = error[:, :, None] * features[:, None, :]
    if plasticity is not None:
        x = np.column_stack((inputs, motion_inputs if motion is not None else np.zeros((n, 2)),
                             incoming if signal is not None else np.zeros(n)))
        derivative = np.einsum("bij,bi->bj", weights[:, :, :-1], error)
        plasticity.accumulate(x, state, encoder[:, :, 3:-1], derivative)
    return choice - 1, state, gradient, muted, blind
