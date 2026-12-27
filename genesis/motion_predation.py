"""Phase 3. Does signalling help prey that can sense nearby movement?"""
from functools import partial

from . import pressures, signalling, signalling_predation
from .colonies import SIGNALLING_CONDITIONS as CONDITIONS


simulate = partial(signalling.simulate, predation=True, motion_sensing=True)
report = partial(signalling_predation.report, motion_sensing=True)


def main():
    pressures.run(__doc__, "motion-predation.csv", CONDITIONS, simulate, report,
                  baseline_conditions=CONDITIONS)


if __name__ == "__main__":
    main()
