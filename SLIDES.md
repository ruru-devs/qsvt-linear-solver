# Presentation Outline: QSVT-Based Quantum Linear Solvers
**Presenter:** Omm Biswal (3rd Year Int. MSc, SPS, 2411122, NISER)  
**Advisor:** Prof. Subhasish Basak  
**Course:** P341 / 745 Computational Physics Laboratory  
**Deck:** [presentation.pptx](file:///home/Rurushu/Projects/QSVT%20Linear%20Solver/presentation.pptx) (16 Slides)

---

1. **Slide 1 — Title Page:** NISER Logo, Title, Presenter (Omm Biswal, 3rd Year Int. MSc (SPS), 2411122), Advisor (Prof. Subhasish Basak).
2. **Slide 2 — Singular Value Decomposition (SVD):** Explicit $A = U \Sigma V^\dagger$ ($M \times N$), roles of $U$, $\Sigma$, $V^\dagger$, and $\kappa = \sigma_{\max}/\sigma_{\min}$.
3. **Slide 3 — Schmidt Decomposition & Bell State Singular Matrix:** Bipartite reshaping $|\psi\rangle_{AB} \to C = U\Sigma V^\dagger$, explicit singular matrix $\Sigma = \frac{1}{\sqrt{2}} I_2$ of $|\Phi^+\rangle$ ($S_{\mathrm{vN}} = 1.0$ bit) vs. separable $|+0\rangle$ ($\Sigma = \mathrm{diag}(1,0)$, $S_{\mathrm{vN}} = 0$).
4. **Slide 4 — $n = 16$ 1D TFIM Entanglement Spectrum:** Exact diagonalization ($2^{16} = 65{,}536$), $8 \mid 8$ cut ($256 \times 256$ SVD), entropy across $g_c = 1.0$ (`fig1_tfim_entropy_and_spectrum.png`).
5. **Slide 5 — Schmidt Truncation ($\chi$) Across $g = 1$:** Truncated entropy & variational energy error $\Delta E(\chi)$ (`fig2_tfim_truncation_chi.png`).
6. **Slide 6 — QSVT Matrix Representation & Inversion (Explicit Math):** Block encoding $\tilde{\Pi} U_A \Pi = A/\alpha$, alternating $\Pi_\phi$ & $U_A/U_A^\dagger$ yielding $U P(\Sigma/\alpha) V^\dagger$, odd polynomial $P(x) \approx s/x$ (`fig3_qsvt_poly_inversion.png`).
7. **Slide 7 — QSVT Circuit Architecture (Qiskit MPL Diagrams):** Explicit LCU `U_A` circuit (`fig_qiskit_block_encoding.png`) and alternating phase-rotation unit (`fig_qiskit_qsvt_unit.png`).
8. **Slide 8 — Asymptotic Complexity Comparison:** Gaussian elimination, Sparse CG, HHL (`0811.3171`), and QSVT (`1806.01838`) with stated assumptions.
9. **Slide 9 — Connection to HHL & QLS Benchmarking:** Verbatim paper abstract cards for HHL (`arXiv:0811.3171`) and Lefterovici et al. (`arXiv:2503.21420`) with primary-source scope notes.
10. **Slide 10 — Concrete 8-Variable ($n=3$) QSVT Demo in Qiskit:** Solution comparison (`fig4_qsvt_8var_solution.png`) + layer-by-layer state evolution animation (`anim_qsvt_evolution.gif`), fidelity $0.999967$ ($d=15$) and $0.999996$ ($d=25$).
11. **Slide 11 — Proposal: Low-Precision Hybrid QSVT + Classical Post-Processing:** Core idea and 4 constraints (state vs. vector tomography $\sim N/\varepsilon^2$, cost drivers $\kappa, \alpha$, mixed-state hardware noise $\rho$, error mitigation vs. QEC).
12. **Slide 12 — Hybrid Noise Absorption Numerics:** Depolarizing-mitigated scalar readout vs. full vector + Qiskit Aer density-matrix simulation (`fig5_hybrid_noise_absorption.png`).
13. **Slide 13 — Candidate App 1: Electromagnetic Scattering:** Paper card (`arXiv:1301.2340`) + Scherer et al. (`arXiv:1505.06552`) resource analysis.
14. **Slide 14 — Candidate App 2: Green's Functions & Linear Response:** Paper card (`arXiv:2008.13295`, Tong, An, Wiebe, Lin) + $\kappa \propto \|H\|/\eta$ & ground-state caveats.
15. **Slide 15 — Candidate App 3: Inexact Newton Steps in QIPMs:** Paper card (`arXiv:1808.09266`, Kerenidis & Prakash) + tomography & inexact-IPM convergence caveats.
16. **Slide 16 — Thank You & References:** Centered "Thank You" + 5 cited papers (+ Gilyén et al. QSVT) and Google Gemini.
