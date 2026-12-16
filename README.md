# Quantum Protocol

**Can sampling noise make a Bell test look more convincing than it is?** This Python lab explores that question through nine interactive experiments and a reproducible simulation study. The desktop controls and prediction exercises are in Brazilian Portuguese.

[Guia em português](docs/GUIA_PT.md) · [Gallery](docs/gallery.md) · [Study design](docs/methods.md) · [Results](results/summary.csv)

![Interactive Bell–CHSH lab with the theoretical curve, the local bound and an interval for a single simulated trial](docs/screens/09.png)

## Why the sample size matters

At the exact CHSH boundary of 2, **940 of 2,000** simulated estimates exceeded 2 with 64 shots per setting. In only **one** trial did the entire conservative 95% interval exceed 2. Scoring a crossing and quantifying its uncertainty answer different questions.

The study compares a noisy Bell state with a separable, classically correlated mixture. It uses four visibilities, three shot budgets and 2,000 independent trials for each combination. Each trial uses four settings. The simulator samples joint counts from Born probabilities computed by matrix products.

![CHSH versus visibility and fraction of trials clearing the local bound, with and without a conservative interval](results/chsh-study.png)

At 80% visibility and 45°, the expected score for the noisy Bell state is 2.26274. Here is what changed as the number of simulated pairs increased.

| Shots per setting | Pairs per trial | Estimates above 2 | Entire 95% interval above 2 |
|---:|---:|---:|---:|
| 64 | 256 | 1,761 / 2,000 | 30 / 2,000 |
| 256 | 1,024 | 1,986 / 2,000 | 455 / 2,000 |
| 4,096 | 16,384 | 2,000 / 2,000 | 2,000 / 2,000 |

These counts describe one seeded simulation. Each interval applies to one prespecified design under independent sampling. The study runs on a classical computer. It assumes a quantum model and does not constitute a physical Bell test or establish a quantum speedup.

## Run locally

Use Python 3.12 or 3.13. The GUI needs a desktop Matplotlib backend, such as TkAgg. Tests and study export run without a display.

**Windows PowerShell** from the extracted repository root

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe quantum_protocol.py 9 --seed 42
```

**Linux or macOS**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python quantum_protocol.py 9 --seed 42
```

Start without a page number to open the Bloch sphere. Select a page in the left menu. **Ver resposta** reveals the reasoning after a prediction. **Salvar gráfico** saves a timestamped PNG under `resultados/`.

## Reproduce and inspect

Run the following with the Python interpreter from the virtual environment. For the exact reference configuration, use [the recorded versions](results/run.json) and install [requirements-reference.txt](requirements-reference.txt) in a fresh environment. The seed controls the numerical sampling. Different environments may vary in fonts, rounding and random draws.

```bash
python -m qprotocol.study --seed 20261216 --repeats 2000
python -m unittest discover -s tests -v
python -m qprotocol.acoustics
python -m qprotocol.gallery
```

The study writes to `runs/chsh/` by default, keeping the checked-in reference data intact. [First-trial counts](results/first_trials.csv) allow independent reconstruction of the four correlations for each condition. [All 16 deterministic local assignments](results/local_strategies.csv) show how the local bound arises. The test suite covers state normalization, probabilities, rotations, teleportation, QFT, error syndromes, CHSH controls, numerical exports and simulated GUI clicks. GitHub Actions is configured to run on Windows and Linux.

## From sound waves to qubits

The original acoustic experiment compared a sinusoid against an inverted, delayed copy. The relative residual amplitude is twice the absolute sine of half the phase delay. Squaring half that ratio produces the same function as the probability of measuring 1 in the one-qubit interferometer. This is a mathematical connection between two different physical models.

| 250 Hz · 0.67 ms | 250 Hz · 0.85 ms |
|---|---|
| ![Monitor showing the original acoustic simulation, 60.3 degrees and gain of 0.04 dB](docs/photos/latency-067.webp) | ![Monitor showing the time-domain plots and gain of 1.86 dB](docs/photos/latency-085.webp) |
| RMS ratio 1.005 · +0.04 dB | RMS ratio 1.238 · +1.86 dB |

These are photos of the prototype running locally. The gallery uses fresh program renders. The acoustic benchmark models a continuous tone at a single point and has no microphone or speaker access.

## Experiments and implementation

| Lab | Question | Where to look |
|---|---|---|
| 01 · Interference | When does a second Hadamard reveal phase? | `one_qubit` |
| 02 · Bloch sphere | Which rotations change Z outcomes? | `ket`, `rotate`, `bloch` |
| 03 · Entanglement | Can a pure pair have a mixed local state? | `pair`, `entanglement` |
| 04 · Bell states | What does a change of measurement basis reveal? | `bell_probs` |
| 05 · Teleportation | How do two classical bits determine Bob’s correction? | `teleport` |
| 06 · QFT | Where does a fractional phase ramp put its probability? | `qft`, `phase_ramp` |
| 07 · Decoherence | Which matrix entries decay under pure dephasing? | `dephase` |
| 08 · Error correction | When does majority decoding choose the wrong correction? | `repetition` |
| 09 · Bell–CHSH | What can a finite sample support? | `joint_probabilities`, `simulate`, `radius` |

The [numerical core](qprotocol/core.py) and [CHSH model](qprotocol/chsh.py) are independent of the [interface](qprotocol/lab.py). The [study runner](qprotocol/study.py) records its configuration in JSON and exports the graph and CSV data. See the [methods and references](docs/methods.md) for assumptions and limitations.

Developed as a learning project with AI assistance. All reported observations are either simulated or explicitly labeled as photos of the local prototype.
