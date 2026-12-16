"""Local launcher. Example: python quantum_protocol.py 9 --seed 42."""
import argparse

import matplotlib.pyplot as plt

from qprotocol.lab import Lab


def main():
    parser = argparse.ArgumentParser(description="Quantum Protocol • Interactive quantum lab")
    parser.add_argument("page", type=int, choices=range(1, 10), default=2, nargs="?")
    parser.add_argument("--seed", type=int, default=None, help="Seed for simulated measurements")
    options = parser.parse_args()
    window = Lab(options.page, options.seed)
    plt.show()
    return window


if __name__ == "__main__":
    main()
