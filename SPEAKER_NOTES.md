# Speaker Notes: QSVT-Based Quantum Linear Solvers (13 Slides)
**Presenter:** Omm Biswal | **Advisor:** Prof. Subhasish Basak | **Time:** 15 min + 5 min Q&A

---

- **Slide 1 (Title):** Introduce the arc from SVD and Schmidt decomposition to QSVT-based quantum linear solvers and hybrid post-processing.
- **Slide 2 (SVD):** Explain $A = U\Sigma V^\dagger$: $V^\dagger$ rotates to the input singular basis, $\Sigma$ scales by $\sigma_k \ge 0$, $U$ rotates to the output basis. Highlight $\kappa = \sigma_{\max}/\sigma_{\min}$.
- **Slide 3 (Schmidt & Bell State):** Show how reshaping $|\psi\rangle_{AB}$ into matrix $C$ turns bipartite entanglement into SVD. Point to $|\Phi^+\rangle$'s diagonal $2\times 2$ singular matrix $\frac{1}{\sqrt{2}}I_2$ (rank 2, inseparable, $S_{\mathrm{vN}} = 1$ bit) vs. $|+0\rangle$ (rank 1, $S_{\mathrm{vN}} = 0$).
- **Slide 4 ($n=16$ TFIM):** On a 16-spin chain cut in half ($8|8 \to 256\times 256$ SVD), explain the $Z_2$ cat-state 1-bit plateau for $g < 1$ vs. the critical peak at $g = 1$ when $h_z = 10^{-3}$ breaks degeneracy, and fast decay of $\lambda_k^2$.
- **Slide 5 (Truncation $\chi$):** Keeping just $\chi = 4$ of $256$ singular values gives fidelity $0.999995$ and energy error $2.17 \times 10^{-5}$ at $g = 1$.
- **Slide 6 (Qiskit Circuit):** Show the actual Qiskit circuits: top is the LCU block encoding $U_A = \mathrm{PREP}^\dagger \cdot \mathrm{SELECT} \cdot \mathrm{PREP}$; bottom is the alternating phase-rotation QSVT circuit.
- **Slide 7 (QSVT Intent & Inversion):** Explain the high-level intent: we pass $U_A$ and classical phase angles $\Phi$ (not singular values!) to apply $P(x) \approx s/x$ to the singular values, preparing $A^{-1}|b\rangle$.
- **Slide 8 (HHL):** Introduce HHL (`arXiv:0811.3171`), noting QSVT achieves the same goal without Quantum Phase Estimation.
- **Slide 9 (Complexity + `arXiv:2503.21420`):** Contrast $O(N^3)$ classical Gaussian elimination, HHL's $\tilde{O}(\log N \, s^2 \kappa^2 / \varepsilon)$, and QSVT's $\tilde{O}(\alpha \kappa \log(1/\varepsilon))$; point to Lefterovici et al. (`2503.21420`) underneath showing QSVT outperforms HHL on query benchmarks.
- **Slide 10 (8-Variable Qiskit Demo):** Present the 6-qubit Qiskit Statevector demo ($\kappa = 2.548$, fidelity $0.999967$ at $d=15$, $0.999996$ at $d=25$) and evolution GIF.
- **Slide 11 (Hybrid Proposal):** State the proposal and its 4 constraints (state vs. vector tomography, $\kappa/\alpha$/readout cost drivers, mixed-state noise $\rho$, QEC vs. mitigation).
- **Slide 12 (3 Candidate Applications):** Walk through EM scattering (`1301.2340` + Scherer et al. `1505.06552`), Green's functions (`2008.13295`), and Inexact Newton QIPMs (`1808.09266`).
- **Slide 13 (Thank You & References):** Thank Prof. Basak and the audience; invite questions.
