# Presentation Outline: QSVT-Based Quantum Linear Solvers
**Presenter:** Omm Biswal (3rd Year Int. MSc, SPS, 2411122, NISER)  
**Advisor:** Prof. Subhasish Basak  
**Course:** P341 / 745 Computational Physics Laboratory  
**Deck:** [presentation.pptx](file:///home/Rurushu/Projects/QSVT%20Linear%20Solver/presentation.pptx) (14 Slides)

---

1. **Slide 1 — Title Page:** NISER Logo, Title, Omm Biswal (3rd Year Int. MSc (SPS), 2411122), Prof. Subhasish Basak.
2. **Slide 2 — Singular Value Decomposition (SVD):** LaTeX-typeset $A = U\Sigma V^\dagger$ and 2D matrix structure of $U$, $\Sigma$, $V^\dagger$.
3. **Slide 3 — Schmidt Decomposition & Bell State Singular Matrix:** LaTeX-typeset Schmidt decomposition + 2D matrices for $|\Phi^+\rangle$ (rank 2, $S_{\mathrm{vN}} = 1$ bit) vs. separable $|+0\rangle$ (rank 1, $S_{\mathrm{vN}} = 0$).
4. **Slide 4 — Computing Entanglement Entropy (2-Qubit Comparison):** Step-by-step calculation of $p_k = \sigma_k^2$, $S_{\mathrm{vN}}$, and subsystem purity $\mathrm{Tr}(\rho_A^2)$ for Bell state $|\Phi^+\rangle$ (left) vs. separable state $|+0\rangle$ (right).
5. **Slide 5 — $n = 16$ 1D TFIM Entanglement Spectrum:** Exact diagonalization ($8 \mid 8$ cut $\to 256 \times 256$ SVD) across $g_c = 1$ (`fig1_tfim_entropy_and_spectrum.png`).
6. **Slide 6 — Schmidt Truncation ($\chi$) Across $g = 1$:** Truncated entropy and energy error vs. $\chi$ (`fig2_tfim_truncation_chi.png`).
7. **Slide 7 — QSVT Quantum Circuit Architecture (Qiskit — 8-Variable System):** Qiskit `mpl` diagrams for LCU block encoding `U_A` (`fig_qiskit_block_encoding.png`) and 6-qubit QSVT circuit (`fig_qiskit_qsvt_unit.png`).
8. **Slide 8 — QSVT: Intent & Matrix Inversion via Singular Values:** Block encoding $U_A$ + phase angles $\Phi$ applying $P(x) \approx s/x$ to singular values (`eq_qsvt_intent.png`, `fig3_qsvt_poly_inversion.png`).
9. **Slide 9 — Connection to HHL (`arXiv:0811.3171`):** Harrow, Hassidim, Lloyd paper card (`paper_hhl.png`).
10. **Slide 10 — Asymptotic Complexity Comparison:** LaTeX complexity table (`eq_complexity_table.png`) + `arXiv:2503.21420` reference card (`paper_qls_comp.png`) underneath.
11. **Slide 11 — Concrete 8-Variable ($n=3$) QSVT Demo in Qiskit:** Explicit 8 linear equations box + solution fidelity (`fig4_qsvt_8var_solution.png`) + state evolution GIF (`anim_qsvt_evolution.gif`).
12. **Slide 12 — Proposal: Low-Precision Hybrid QSVT + Classical Post-Processing:** Core idea and 4 constraints.
13. **Slide 13 — Candidate Applications:** All 3 arXiv paper cards on one slide — `paper_em_scattering.png` top-centered, `paper_greens_func.png` bottom-left, `paper_qipm.png` bottom-right.
14. **Slide 14 — Thank You & References:** Centered "Thank You" + 5 cited papers (+ Gilyén et al.) and Google Gemini.
