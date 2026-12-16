# Methods and validation

[README](../README.md) · [Português](GUIA_PT.md) · [Gallery](gallery.md)

## Phase, amplitudes and probabilities

A continuous sinusoid added to the negative of its delayed copy has residual-to-input RMS ratio $R=2|\sin(\phi/2)|$, where $\phi=2\pi f\tau$. The acoustic benchmark measures this ratio on a whole number of cycles. It computes relative gain as $20\log_{10}R$. At exact cancellation the gain tends to negative infinity.

For a qubit initialized in zero, the circuit H, phase and H gives amplitude $(1-e^{i\phi})/2$ for outcome 1. Its squared modulus gives $P(1)=\sin^2(\phi/2)=(R/2)^2$. The classical amplitude and the quantum probability have different units and interpretations. The shared trigonometry does not demonstrate that sound cancellation requires quantum hardware.

Pure states use complex vectors. Qubit 1 is the leftmost bit. The Bloch vector contains the expectation values of X, Y and Z. The entanglement lab reports concurrence $2|\det M|$ for the two-qubit pure state reshaped as a 2 by 2 matrix M. The local purity is the trace of the square of $MM^\dagger$. The Bell lab uses outcomes 0 and 1 for eigenvalues +1 and −1 in the selected basis.

The teleportation simulation enumerates the four conditional branches after CNOT and Hadamard. With classical bits a,b, Bob applies X for b, then Z for a. Tests verify the fidelity for every branch and the maximally mixed average available before the classical message.

## Fourier, dephasing and correction

The positive-sign QFT circuit uses Hadamards, controlled phase rotations and bit-reversal swaps. Its independent numerical reference is the unitary inverse FFT. A negative phase ramp with integer k cycles concentrates the output at index k modulo N.

The pure-dephasing model multiplies off-diagonal density-matrix elements by exp(−t/T₂) while preserving the populations. It excludes energy relaxation. The three-qubit repetition code assumes definite Pauli errors and ideal parity extraction. It corrects a single X error. A Z error can escape detection, and two X errors lead to a logical flip. Some logical states are invariant under a particular logical error, so state fidelity alone cannot certify the channel.

## Bell–CHSH design

Let the state be a mixture of a signal component with weight v and white noise I/4 with weight 1−v. The signal is either Φ+ or the equal incoherent mixture of 00 and 11. Alice uses Z and X. Bob uses $B_0=Z\cos\beta+X\sin\beta$ and $B_1=Z\cos\beta-X\sin\beta$.

For outcomes x,y equal to ±1, the simulator computes joint probabilities using the trace of the density matrix times the tensor product of the two corresponding eigenprojectors. Each projector is $(I+xA)/2$ or $(I+yB)/2$. The signed product determines the correlation E for a setting.

$$
S=E_{00}+E_{01}+E_{10}-E_{11}
$$

The analytic checks are $S=2v(\cos\beta+\sin\beta)$ for the Bell source and $S=2v\cos\beta$ for the separable mixture. For β = 45°, the Bell score crosses 2 at $v=1/\sqrt{2}$. This is the threshold for this test and noise model. A score below the bound does not establish separability.

The [16 local strategies](../results/local_strategies.csv) exhaust the deterministic assignments of ±1 to both settings on each side. Each gives ±2. Their convex mixtures satisfy the same absolute bound under measurement independence.

## Sample size and uncertainty

For each of the four settings, draw N fresh pairs independently. Each setting contributes the mean of N signed products. A trial therefore uses 4N pairs. The code draws aggregate counts from a multinomial instead of storing 4N individual records. For fixed settings the variance of the score estimator is the sum of the four terms $(1-E_{ij}^2)/N$.

To apply Hoeffding’s inequality, write the score as a sum of 4N independent terms of range length 2/N. Their squared range lengths sum to 16/N. The resulting two-sided tail bound is $2\exp(-Nt^2/8)$. The half-width for a 95% interval is

$$
r=\sqrt{8\log(40)/N}.
$$

The study records both $|\hat S|>2$ and $|\hat S|-r>2$. The interval is conservative and can extend beyond physically allowed scores. It provides pointwise coverage for a fixed design, without a correction for choosing among angles after observing results, repeated peeking or postselection. The assumptions do not model detector losses, device memory, adversarial choices or physical loopholes.

## Audit one row

In [first_trials.csv](../results/first_trials.csv), group four rows by source, visibility and shots per setting. Compute each correlation as (pp + mm − pm − mp) / N. Add the first three and subtract the fourth. With the [reference run](../results/run.json), the first four correlations are 0.3125, 0.71875, 0.375 and −0.375, giving 1.78125. The full data set keeps each condition’s first trial and the [aggregate statistics](../results/summary.csv) across all trials. Recreate the rest in memory with the recorded seed and condition order.

## Sources

- IBM Quantum Learning, [single qubits and the Born rule](https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/single-systems/quantum-information), [Bloch sphere](https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/density-matrices/bloch-sphere) and [multiple systems](https://quantum.cloud.ibm.com/learning/en/courses/general-formulation-of-quantum-information/density-matrices/multiple-systems).
- IBM Quantum Learning, [teleportation](https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/entanglement-in-action/quantum-teleportation) and [repetition codes](https://quantum.cloud.ibm.com/learning/en/courses/foundations-of-quantum-error-correction/correcting-quantum-errors/repetition-codes).
- IBM Quantum documentation, [QFT convention](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.library.QFTGate) and [CHSH inequality](https://quantum.cloud.ibm.com/docs/en/tutorials/chsh-inequality).
- Clauser, Horne, Shimony and Holt (1969). [Proposed experiment to test local hidden-variable theories](https://doi.org/10.1103/PhysRevLett.23.880).
- Hoeffding (1963). [Probability inequalities for sums of bounded random variables](https://doi.org/10.1080/01621459.1963.10500830).
