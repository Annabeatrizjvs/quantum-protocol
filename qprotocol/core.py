"""Small pure-state and density-matrix simulations. Most significant qubit first."""
import numpy as np

# ── Matrizes e operações comuns ───────────────────────────────────────────
I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1]).astype(complex)
H = np.array([[1, 1], [1, -1]], complex) / np.sqrt(2)
ZERO = I[:, 0].copy()
CNOT = np.eye(4, dtype=complex)[[0, 1, 3, 2]]
BELL = {
    "Φ+": np.array([1, 0, 0, 1]) / np.sqrt(2),
    "Φ−": np.array([1, 0, 0, -1]) / np.sqrt(2),
    "Ψ+": np.array([0, 1, 1, 0]) / np.sqrt(2),
    "Ψ−": np.array([0, 1, -1, 0]) / np.sqrt(2),
}


def probabilities(state):
    """Regra de Born para medição na base computacional."""
    if not np.isclose(np.linalg.norm(state), 1):
        raise ValueError("Use um estado normalizado.")
    p = np.abs(state)**2
    p[p < 1e-14] = 0
    return p / p.sum()


def fidelity(a, b):
    """Fidelidade entre dois estados puros, insensível à fase global."""
    return float(np.clip(abs(np.vdot(a, b))**2, 0, 1))


def density(state):
    return np.outer(state, state.conj())


def purity(rho):
    return float(np.trace(rho @ rho).real)


# 01 • Interferômetro de um qubit. A segunda H revela a fase relativa.
def one_qubit(phase, second_h=True):
    P = np.diag([1, np.exp(1j * np.deg2rad(phase))])
    state = P @ H @ ZERO
    return H @ state if second_h else state


# 02 • A esfera representa estados que diferem só por uma fase global
# pelo mesmo ponto. As rotações são unitárias, a câmera é independente.
def ket(theta, phi):
    t = np.deg2rad(theta) / 2
    return np.array([np.cos(t), np.exp(1j * np.deg2rad(phi)) * np.sin(t)])


def rotate(state, axis, degrees=90):
    half = np.deg2rad(degrees) / 2
    pauli = {"X": X, "Y": Y, "Z": Z}[axis]
    return (I * np.cos(half) - 1j * pauli * np.sin(half)) @ state


def bloch(rho):
    return np.array([np.trace(rho @ sigma).real for sigma in (X, Y, Z)])


def angles(state):
    x, y, z = bloch(density(state))
    theta = np.rad2deg(np.arccos(np.clip(z, -1, 1)))
    phi = np.rad2deg(np.arctan2(y, x)) % 360 if np.hypot(x, y) > 1e-10 else 0.
    return theta, phi


# 03 • Família de estados puros de dois qubits.
def pair(theta, controlled=True):
    state = np.kron(ket(theta, 0), ZERO)
    return CNOT @ state if controlled else state


def entanglement(state):
    """Concorrência e pureza local de A, válidas aqui para o par puro."""
    amplitudes = state.reshape(2, 2)
    rho_a = amplitudes @ amplitudes.conj().T
    return 2 * abs(np.linalg.det(amplitudes)), purity(rho_a)


# 04 • Medimos os dois qubits na mesma base.
def bell_probs(name, basis):
    # As linhas de U são os bras dos autovetores de cada observável.
    U = {"Z": I, "X": H, "Y": H @ np.diag([1, -1j])}[basis]
    return probabilities(np.kron(U, U) @ BELL[name])


# 05 • Ordem dos fios: mensagem, metade de Alice, metade de Bob.
def teleport(state, bits):
    """Selecionar o ramo clássico ab. Bob aplica X se b=1 e Z se a=1."""
    if bits not in ("00", "01", "10", "11"):
        raise ValueError("Escolha um dos quatro pares de bits.")
    total = np.kron(state, BELL["Φ+"])
    total = np.kron(CNOT, I) @ total
    total = np.kron(H, np.eye(4)) @ total
    branch = total.reshape(4, 2)[int(bits, 2)]
    chance = float(np.vdot(branch, branch).real)
    before = branch / np.sqrt(chance)
    after = X @ before if bits[1] == "1" else before.copy()
    if bits[0] == "1":
        after = Z @ after
    return chance, before, after


# 06 • QFT positiva por Hadamard, fase controlada e SWAP.
# Aqui os bits de índice são numerados a partir do menos significativo.
def qft(state):
    a = np.array(state, dtype=complex, copy=True)
    n = len(a).bit_length() - 1
    if 2**n != len(a) or not np.isclose(np.linalg.norm(a), 1):
        raise ValueError("Use um estado normalizado de tamanho 2**n.")
    idx = np.arange(len(a))
    for target in reversed(range(n)):
        lo = idx[(idx & (1 << target)) == 0]
        hi = lo + (1 << target)
        x, y = a[lo], a[hi]
        a[lo], a[hi] = (x + y)/np.sqrt(2), (x - y)/np.sqrt(2)
        for control in reversed(range(target)):
            mask = (1 << target) | (1 << control)
            angle = np.pi / 2**(target-control)
            a[(idx & mask) == mask] *= np.exp(1j * angle)
    for bit in range(n//2):
        i, j = 1 << bit, 1 << (n-1-bit)
        left = idx[((idx & i) == 0) & ((idx & j) != 0)]
        right = left ^ (i | j)
        a[left], a[right] = a[right], a[left]
    return a


def phase_ramp(cycles, n=3):
    N = 2**n
    return np.exp(-2j*np.pi*cycles*np.arange(N)/N) / np.sqrt(N)


# 07 • Desfasamento puro. O tempo é adimensional, em unidades de T2.
def dephase(state, time_t2):
    if time_t2 < 0:
        raise ValueError("Tempo negativo")
    rho = density(state)
    rho[0, 1] *= np.exp(-time_t2)
    rho[1, 0] *= np.exp(-time_t2)
    return rho


# 08 • Código de repetição de três qubits. Cenário de erros de Pauli definidos.
def repetition(state, flips=(), phase_error=False):
    """flips usa posições 1, 2 ou 3. Síndrome = (q1 XOR q2, q2 XOR q3)."""
    if any(i not in (1, 2, 3) for i in flips):
        raise ValueError("Posições válidas: 1, 2 e 3.")
    encoded = np.zeros(8, complex)
    encoded[0], encoded[7] = state
    idx = np.arange(8)
    damaged = encoded.copy()
    for position in flips:
        damaged = damaged[idx ^ (1 << (3-position))]
    if phase_error:
        damaged = np.kron(Z, np.eye(4)) @ damaged
    # Cada erro escolhido tem síndrome determinística. As paridades não
    # distinguem os dois termos de uma superposição lógica.
    q1, q2, q3 = ((idx >> bit) & 1 for bit in (2, 1, 0))
    labels = 2*(q1 ^ q2) + (q2 ^ q3)
    syndrome_probs = np.bincount(labels, weights=probabilities(damaged), minlength=4)
    label = int(np.argmax(syndrome_probs))
    correction = {0: 0, 2: 1, 3: 2, 1: 3}[label]
    fixed = damaged.copy()
    if correction:
        fixed = damaged[idx ^ (1 << (3-correction))]
    return f"{label:02b}", correction, fidelity(encoded, damaged), fidelity(encoded, fixed)
