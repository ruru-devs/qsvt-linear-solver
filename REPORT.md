# From SVD and Schmidt Decomposition to QSVT-Based Quantum Linear Solvers

**Author:** Omm Biswal (2411122, 3rd Year Int. MSc, SPS, NISER)  
**Advisor:** Prof. Subhasish Basak  
**Course:** P341 / 745 Computational Physics Laboratory  

---

## 1. SVD and the Schmidt Decomposition
Any complex matrix $A \in \mathbb{C}^{M \times N}$ of rank $r \le \min(M, N)$ admits a Singular Value Decomposition (SVD):
$$A = U \Sigma V^\dagger$$
where $U \in \mathbb{C}^{M \times M}$ and $V \in \mathbb{C}^{N \times N}$ are unitary matrices containing the left and right singular vectors, and $\Sigma \in \mathbb{R}^{M \times N}$ is diagonal with non-negative singular values $\sigma_1 \ge \dots \ge \sigma_r > 0$. Geometrically, $V^\dagger$ rotates into the input singular basis, $\Sigma$ scales by $\sigma_k$, and $U$ rotates into the output singular basis ($A|v_k\rangle = \sigma_k |u_k\rangle$). The condition number $\kappa = \sigma_{\max}/\sigma_{\min}$ quantifies sensitivity to inversion.

Reshaping a bipartite pure quantum state $|\psi\rangle_{AB} = \sum_{i,j} C_{ij}|i\rangle_A |j\rangle_B$ into $C \in \mathbb{C}^{d_A \times d_B}$ and taking its SVD $C = U \Sigma V^\dagger$ yields the **Schmidt decomposition**:
$$|\psi\rangle_{AB} = \sum_{k=1}^{r} \sigma_k |u_k\rangle_A |v_k\rangle_B, \qquad \sum_{k=1}^{r} \sigma_k^2 = 1$$
For the Bell state $|\Phi^+\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)$, $C = \frac{1}{\sqrt{2}} I_2$ is rank 2 with $\sigma_1 = \sigma_2 = 1/\sqrt{2}$ and von Neumann entropy $S_{\mathrm{vN}} = 1.0$ bit (inseparable), whereas $|+0\rangle$ has rank 1 ($\sigma = [1, 0]$, $S_{\mathrm{vN}} = 0$).

## 2. $n = 16$ 1D TFIM: Entanglement & Truncation
Using sparse exact diagonalization of the open-boundary $n=16$ 1D TFIM ($H = -\sum Z_i Z_{i+1} - g \sum X_i$, $\dim = 65{,}536$) across an $8 \mid 8$ cut ($256 \times 256$ SVD):
- The $Z_2$-symmetric ground state shows a $1$-bit cat plateau ($1.0083$ bits at $g=0.6$), while breaking symmetry ($h_z=10^{-3}$) exposes the critical peak near $g_c = 1$ ($0.7749$ bits at $g=0.9$, $0.6068$ bits at $g=1.0$).
- Truncating to just $\chi = 4$ of $256$ Schmidt values achieves fidelity $0.999995$ and energy error $\Delta E = 2.17 \times 10^{-5}$ at $g = 1.0$.

## 3. QSVT, HHL, and Complexity
Since $A^{-1} = V \Sigma^{-1} U^\dagger$, solving $Ax = b$ corresponds to applying $1/x$ to the singular values of $A$. QSVT (`arXiv:1806.01838`) achieves this without explicitly extracting singular values: one supplies a unitary **block encoding** $U_A$ (embedding $A/\alpha$) and classical **phase angles** $\Phi$ defining an odd polynomial $P(x) \approx s/x$ on $|x| \ge \delta$, yielding $U P(\Sigma/\alpha) V^\dagger \approx (s\alpha) A^{-1}$.

This performs the same task as HHL (`arXiv:0811.3171`) without Quantum Phase Estimation, improving precision scaling from $1/\varepsilon$ to $\log(1/\varepsilon)$. Explicit oracle query-count benchmarks in `arXiv:2503.21420` (Lefterovici et al., 2025) confirm HHL underperforms while QSVT performs best among tested functional QLS algorithms.

## 4. 8-Variable Qiskit Demo & Hybrid Proposal
Solving $A_{\mathrm{raw}} = 0.60 I^{\otimes 3} + 0.15 X_0 + 0.10 Z_1 + 0.05 X_1 Z_2$ ($\alpha = 0.90$, $\kappa = 2.548$) in Qiskit 2.6.2 (6 qubits total) yields state fidelity **$0.999967$** at degree $d=15$ ($P_{\mathrm{succ}} = 8.43\%$) and **$0.999996$** at $d=25$.

In our hybrid proposal, a low-precision QSVT solver feeds classical post-processing for **scalar** ($\langle x|M|x\rangle$) or **compressible** targets (avoiding $\sim N/\varepsilon^2$ full-vector tomography and accounting for mixed-state hardware noise $\rho$), motivated by EM scattering (`1301.2340`, `1505.06552`), Green's functions (`2008.13295`), and inexact Newton QIPMs (`1808.09266`).
