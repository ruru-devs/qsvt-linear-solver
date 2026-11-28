# Quantum Singular Value Transformation (QSVT) Linear Solvers: From SVD & Entanglement Spectra to Hybrid Post-Processing

**Author:** Omm Biswal (2411122, 3rd Year Int. MSc, SPS, NISER)  
**Advisor:** Prof. Subhasish Basak  
**Course:** P341 / 745 Computational Physics Laboratory  

---

## 1. Singular Value Decomposition, Schmidt Decomposition, and $n=16$ TFIM

### 1.1 Mathematical Foundations
Any matrix $A \in \mathbb{C}^{M \times N}$ admits a Singular Value Decomposition (SVD):
$$A = U \Sigma V^\dagger$$
where $U \in \mathbb{C}^{M \times M}$ and $V \in \mathbb{C}^{N \times N}$ are unitary matrices whose columns are the left and right singular vectors, and $\Sigma \in \mathbb{R}^{M \times N}$ is diagonal with non-negative singular values $\sigma_1 \ge \sigma_2 \ge \dots \ge \sigma_r > 0$ ($r = \mathrm{rank}(A)$). In our $3 \times 2$ verification example ([01_svd_and_bell.py](file:///home/Rurushu/Projects/QSVT%20Linear%20Solver/scripts/01_svd_and_bell.py)), $\sigma = [4.0, 2.0]$ with reconstruction error $\|A - U\Sigma V^\dagger\|_F = 1.30 \times 10^{-15}$.

In quantum mechanics, any pure bipartite state $|\psi\rangle_{AB} = \sum_{i,j} C_{ij} |i\rangle_A |j\rangle_B$ on $\mathcal{H}_A \otimes \mathcal{H}_B$ maps to a coefficient matrix $C \in \mathbb{C}^{d_A \times d_B}$. Taking $C = U \Sigma V^\dagger$ yields the **Schmidt decomposition**:
$$|\psi\rangle_{AB} = \sum_{k=1}^{r} \sigma_k |u_k\rangle_A |v_k\rangle_B, \qquad \sum_{k=1}^r \sigma_k^2 = 1$$
The singular values $\sigma_k$ are the Schmidt coefficients, $\{\sigma_k^2\}$ form the **entanglement spectrum**, and the von Neumann entanglement entropy is $S_{\mathrm{vN}} = -\sum_k \sigma_k^2 \log_2 \sigma_k^2$. For the maximally entangled Bell state $|\Phi^+\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)$, $C = \frac{1}{\sqrt{2}} I_2$ has inseparable rank $r=2$ with $\sigma_1 = \sigma_2 = 1/\sqrt{2}$ and $S_{\mathrm{vN}} = 1.0$ bit, whereas a product state $|+0\rangle$ has rank $r=1$ ($\sigma = [1, 0]$, $S_{\mathrm{vN}} = 0$).

### 1.2 Exact Diagonalization & Schmidt Truncation of $n = 16$ 1D TFIM
We perform sparse Exact Diagonalization ([02_tfim_schmidt_ed.py](file:///home/Rurushu/Projects/QSVT%20Linear%20Solver/scripts/02_tfim_schmidt_ed.py)) of the open-boundary 1D Transverse-Field Ising Model ($n=16$, $\dim = 2^{16} = 65{,}536$):
$$H = -\sum_{i=0}^{n-2} Z_i Z_{i+1} - g \sum_{i=0}^{n-1} X_i$$
Reshaping $|\psi_0\rangle$ across the symmetric $8 \mid 8$ cut ($256 \times 256$ matrix) reveals:
- **Entanglement across $g_c = 1.0$:** The $Z_2$-symmetric ground state approaches the 1-bit cat plateau ($S = 1.0083$ bits at $g=0.6$) in the ordered phase; breaking degeneracy with a tiny longitudinal field ($h_z = 10^{-3}$) reveals the classic critical peak ($S_{\mathrm{sb}} = 0.7749$ bits at $g=0.9$, $0.6068$ bits at $g=1.0$) decaying to $0.1282$ bits at $g=2.0$ (Figure 1).
- **Schmidt Truncation ($\chi$):** Retaining only $\chi = 4$ of $256$ Schmidt values achieves state fidelity $0.999995$ and variational energy error $\Delta E = 2.17 \times 10^{-5}$ even at criticality $g = 1.0$ (and $\Delta E = 3.86 \times 10^{-7}$ at $g = 0.5$, $3.26 \times 10^{-7}$ at $g = 1.5$; Figure 2).

---

## 2. QSVT Mathematical Framework & Complexity Comparison

### 2.1 Block Encoding & Alternating Phase-Rotation Circuits
Given a unitary **block encoding** $U_A$ of matrix $A / \alpha$ ($\|A/\alpha\|_2 \le 1$) satisfying $\tilde{\Pi} U_A \Pi = A/\alpha$ (with ancilla projectors $\Pi, \tilde{\Pi}$), **Quantum Singular Value Transformation (QSVT)** (Gilyén et al., `arXiv:1806.01838`) applies an odd degree-$d$ polynomial $P$ to the singular values without explicitly extracting them:
$$U_{\Phi}^{\mathrm{QSVT}} = \Pi_{\phi_0} U_A \left(\prod_{k=1}^{(d-1)/2} \Pi_{\phi_{2k-1}} U_A^\dagger \Pi_{\phi_{2k}} U_A\right) \implies \tilde{\Pi} U_{\Phi}^{\mathrm{QSVT}} \Pi = U \, P(\Sigma / \alpha) \, V^\dagger$$
where $\Pi_\phi = e^{i\phi(2\Pi - I)}$ are projector-controlled phase rotations. You do *not* pass singular values into the circuit; you supply $U_A$ and precomputed classical phase angles $\Phi = (\phi_0, \dots, \phi_d)$.

To solve $Ax = b$, we synthesize an odd polynomial $P(x) \approx \frac{s}{x}$ on $[-1, -\delta] \cup [\delta, 1]$ ($\delta \le \sigma_{\min}/\alpha$) bounded by $|P(x)| < 1$ ([03_qsvt_phase_angles.py](file:///home/Rurushu/Projects/QSVT%20Linear%20Solver/scripts/03_qsvt_phase_angles.py)). Extracting $\mathrm{Re}[P(A/\alpha)] = \frac{1}{2}(U_\Phi + U_{-\Phi})$ via one Hadamard-test ancilla prepares $|x\rangle \propto A^{-1}|b\rangle$.

### 2.2 Asymptotic Complexity & Empirical Benchmarking (`arXiv:2503.21420`)
For an $N \times N$, $s$-sparse Hermitian system with condition number $\kappa$ and target precision $\varepsilon$:

| Method | Time / Query Complexity | Core Mechanism & Assumptions |
| :--- | :--- | :--- |
| **Classical Gaussian Elimination** | $O(N^3)$ | Dense LU factorization; outputs full classical vector $x \in \mathbb{C}^N$. |
| **Classical Conjugate Gradient** | $O(N s \kappa \log(1/\varepsilon))$ | Sparse SPD iterative solver; outputs full vector $x$. |
| **HHL (`arXiv:0811.3171`)** | $\tilde{O}(\log(N) s^2 \kappa^2 / \varepsilon)$ | QPE + controlled $R_y$ rotation; $1/\varepsilon$ precision scaling; prepares $|x\rangle$ for $\langle x|M|x\rangle$. |
| **QSVT (`arXiv:1806.01838`)** | $\tilde{O}(\alpha \kappa \log(1/\varepsilon))$ (with VTAA) / $\tilde{O}(\alpha \kappa^2 \log(1/\varepsilon))$ (direct) | Block encoding ($\alpha \ge \|A\|$) + QSP phases; exponential precision improvement $\log(1/\varepsilon)$, no QPE register. |

In `arXiv:2503.21420` (*Lefterovici et al., 2025*), explicit oracle query-count benchmarks across random, MIPLIB simplex, and Poisson linear systems confirm that **HHL underperforms by orders of magnitude while QSVT achieves the best performance** among functional QLS algorithms (noting the comparison focuses on functional matrix-inversion QLS via oracle query counts).

---

## 3. Concrete 8-Variable ($n=3$) QSVT Demo in Qiskit

We solve an explicit $8 \times 8$ sparse Hermitian system $A_{\mathrm{raw}} x = b$ on $3$ system qubits ([04_qsvt_8var_qiskit.py](file:///home/Rurushu/Projects/QSVT%20Linear%20Solver/scripts/04_qsvt_8var_qiskit.py)):
$$A_{\mathrm{raw}} = 0.60\,I^{\otimes 3} + 0.15\,X_0 + 0.10\,Z_1 + 0.05\,X_1 Z_2, \qquad \alpha = 0.90, \quad \kappa = 2.548$$
Using a 2-qubit LCU block encoding $U_A = \mathrm{PREP}^\dagger \cdot \mathrm{SELECT} \cdot \mathrm{PREP}$ ($\| \langle 00|U_A|00\rangle - A_{\mathrm{raw}}/\alpha \| = 1.45 \times 10^{-15}$) plus $1$ real-part Hadamard ancilla ($6$ qubits total) and symmetric QSP phases ($\delta = 0.30$):
- **Degree $d = 15$:** State fidelity $|\langle x_{\mathrm{exact}} | x_{\mathrm{QSVT}} \rangle|^2 = \mathbf{0.999967}$, $L_2$ error $= 0.00572$, post-selection probability $P_{\mathrm{succ}} = 8.43\%$.
- **Degree $d = 25$:** State fidelity $|\langle x_{\mathrm{exact}} | x_{\mathrm{QSVT}} \rangle|^2 = \mathbf{0.999996}$, $L_2$ error $= 0.00207$, $P_{\mathrm{succ}} = 8.45\%$.

---

## 4. Hybrid QSVT + Classical Post-Processing & Candidate Applications

### 4.1 Proposal & Noise-Absorption Numerics
We propose a hybrid pipeline where a low-precision QSVT solver addresses a large, sparse, well-conditioned system and classical post-processing recovers the target answer. Crucially: (i) the output is a state $|x\rangle$, not a classical vector (full tomography needs $\sim N/\varepsilon^2$ samples), restricting viable outputs to **scalars** ($\langle x|M|x\rangle$), **sparse/compressible** vectors, or compact representations; and (ii) hardware noise produces a **mixed state** $\rho = (1-\lambda)|x\rangle\langle x| + \lambda I/N$.

Simulations ([05_hybrid_noise_study.py](file:///home/Rurushu/Projects/QSVT%20Linear%20Solver/scripts/05_hybrid_noise_study.py)) show:
- Low-degree QSVT ($d=5, 7, 11$) already reaches fidelities $0.9889, 0.9933, 0.9997$.
- Under $40\%$ depolarizing noise ($\lambda = 0.40$, $4{,}000$ shots), unmitigated scalar $\langle M \rangle$ RMSE degrades to $0.2952$, whereas **depolarizing-mitigated classical post-processing** absorbs the noise down to RMSE $= 0.0272$. Qiskit Aer density-matrix simulations confirm 2-qubit gate depolarizing noise ($p_{2q}=10^{-3}$) reduces purity to $0.6942$ and fidelity to $0.8258$.

### 4.2 Candidate Applications (Primary-Source Assessment)
1. **EM Scattering (`arXiv:1301.2340`, Clader et al.; `arXiv:1505.06552`, Scherer et al.):** FEM discretization with quantum preconditioning and scalar radar cross-section readout. Resource compilation by Scherer et al. ($N = 3.32 \times 10^8$, $\varepsilon = 0.01$) revealed massive overhead ($\sim 10^8$ qubits, $\sim 10^{29}$ depth with explicit oracles).
2. **Green's Functions (`arXiv:2008.13295`, Tong, An, Wiebe, Lin):** Solving $(H - E_0 - \omega - i\eta)x = b$ for scalar spectral observables. *Nuance:* unpreconditioned $\kappa \propto \|H\|/\eta$ (not merely $1/\eta$), motivating Tong et al.'s fast-inversion preconditioner; ground-state preparation remains a separate hard bottleneck.
3. **Inexact Newton Steps in QIPMs (`arXiv:1808.09266`, Kerenidis & Prakash):** Naturally tolerates approximate linear solves, but full Newton-vector tomography limits speedup to polynomial ($\tilde{O}(n^{1.5}\mu\kappa^3/\xi^2)$ for LPs), and later analyses showed standard IPMs require inexact-feasible formulations to remain convergent under quantum noise.
