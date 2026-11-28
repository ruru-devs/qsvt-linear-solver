# Running Notes: QSVT Linear Solver Project

## Decisions & Architecture
- **Workspace:** `/home/Rurushu/Projects/QSVT Linear Solver`
- **Python Environment:** Qiskit `2.6.2`, Qiskit Aer `0.18.4`, SciPy `1.18.1`, NumPy `2.5.5`, Matplotlib `3.11.2`, `python-pptx` `1.0.2`, `pylatexenc` `2.11`. (`pyqsp` is not installed; QSP/QSVT phase angles for odd polynomial approximation of $\delta/x$ are synthesized numerically in Python and verified to $< 10^{-6}$ polynomial error.)
- **QSVT Convention:** Block encoding $U_A$ of Hermitian $A$ ($\|A\|_2 < 1$) via LCU of Pauli terms on $n=3$ system qubits + $2$ LCU ancilla qubits + $1$ QSP signal ancilla qubit (plus $1$ real-part LCU ancilla if using $\frac{1}{2}(U_\Phi + U_{-\Phi})$).
- **TFIM Model:** $H = -\sum_{i=1}^{n-1} Z_i Z_{i+1} - g \sum_{i=1}^{n} X_i$ ($n = 16$, open boundary conditions, $2^{16} = 65{,}536$, symmetric bipartition $8 \mid 8 \implies 256 \times 256$ coefficient matrix).

## Primary-Source Verification Log
1. **HHL (`arXiv:0811.3171`, Harrow, Hassidim, Lloyd, PRL 2009):**
   - Verified title/abstract. Computes expectation values $x^\dagger M x$ in $\text{poly}(\log N, \kappa)$; standard HHL scales as $\tilde{O}(\log(N) s^2 \kappa^2 / \varepsilon)$ vs QSVT $\tilde{O}(\alpha \kappa \log(1/\varepsilon))$ (with VTAA/optimal inversion) or $\tilde{O}(\alpha \kappa^2 \log(1/\varepsilon))$ without amplification—critically improving precision scaling from $1/\varepsilon$ to $\log(1/\varepsilon)$ and eliminating QPE ancilla registers.
2. **QLS Comparison (`arXiv:2503.21420`, Lefterovici et al., 2025, "Beyond asymptotic scaling: Comparing functional quantum linear solvers"):**
   - Verified claim: compares HHL, two LCU solvers, and QSVT across random instances, MIPLIB simplex systems, and Poisson equations using explicit oracle query-count formulas. Confirms HHL underperforms by orders of magnitude while QSVT achieves the best performance among tested functional QLS.
   - **Caveat:** Covers *functional* QLS (approximate $1/x$ inversion) and measures oracle query counts rather than full fault-tolerant compilation or adiabatic QLS variants.
3. **EM Scattering (`arXiv:1301.2340`, Clader, Jacobs, Sprouse, PRL 2013; `arXiv:1505.06552`, Scherer et al., 2015):**
   - Verified: FEM discretization, scalar radar cross section via ancilla measurements, quantum preconditioner. Scherer et al. compiled crossover $N = 332{,}020{,}680$ at $\varepsilon = 0.01$ in Quipper: width $\sim 340$ / depth $\sim 10^{25}$ without oracles, escalating to width $\sim 10^8$ / depth $\sim 10^{29}$ with explicit oracle circuits.
4. **Green's Functions (`arXiv:2008.13295`, Tong, An, Wiebe, Lin, PRA 2021):**
   - Verified: Solves linear systems $(H - E_0 - \omega - i\eta) x = b$ for single-particle Green's functions (Hubbard, plane-wave-dual, Schwinger models).
   - **Technical nuance:** Unpreconditioned condition number scales as $\kappa \propto \|H\|/\eta$ (not merely $1/\eta$); Tong et al. introduce "fast inversion" preconditioning to remove dependence on a dominant diagonal/kinetic part $A$. Ground-state preparation remains a separate hard bottleneck.
5. **Quantum Interior Point Methods (`arXiv:1808.09266`, Kerenidis & Prakash, 2018):**
   - Verified: $\tilde{O}(n^{1.5}\mu\kappa^3\log(1/\varepsilon)/\xi^2)$ for LPs and $\tilde{O}(n^{2.5}\mu\kappa^3\log(1/\varepsilon)/\xi^2)$ for SDPs via quantum linear solvers + tomography (polynomial speedup if $\kappa$ stays bounded).
   - **Technical nuance:** Subsequent literature (e.g., Augustino et al.) showed that tomography-induced inexact Newton steps break standard exact IPM convergence unless an *inexact-feasible* QIPM framework is used, and $\kappa$ typically grows near optimality.

## Open Questions / Next Checks
- Verify exact QSVT 8-variable fidelity in Qiskit Statevector & Aer shot simulation.
- Check whether `pdflatex` is missing (already saw `no pdflatex`) — we will verify `report.tex` structure carefully so it compiles cleanly to strictly 4 pages on Overleaf / TeX Live.
