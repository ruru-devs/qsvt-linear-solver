# QSVT-Based Quantum Linear Solvers

From **Singular Value Decomposition (SVD)** and **Schmidt entanglement spectra** ($n = 16$ 1D Transverse-Field Ising Model) to **Quantum Singular Value Transformation (QSVT)** matrix inversion, an **8-variable Qiskit implementation**, and a **noise-tolerant hybrid post-processing** study.

- **Author:** Omm Biswal (3rd Year Int. MSc, School of Physical Sciences, NISER — Roll No. `2411122`)
- **Advisor:** Prof. Subhasish Basak
- **Course:** P341 / 745 Computational Physics Laboratory

---

## Repository Structure

```
.
├── scripts/
│   ├── 01_svd_and_bell.py         # SVD (A = U Σ V†) & Bell state |Φ+⟩ Schmidt analysis
│   ├── 02_tfim_schmidt_ed.py      # n=16 TFIM sparse exact diagonalization & χ-truncation
│   ├── 03_qsvt_phase_angles.py    # Odd Chebyshev 1/x fit & symmetric QSP phase synthesis
│   ├── 04_qsvt_8var_qiskit.py     # 6-qubit QSVT circuit solving an 8×8 linear system in Qiskit
│   ├── 05_hybrid_noise_study.py   # Depolarizing mixed-state & Qiskit Aer noise absorption study
│   └── 06_plot_and_assets.py      # Generates figures, arXiv paper cards, and evolution GIF
├── data/                          # Reproducible JSON outputs from all experiments
├── figures/                       # Publication PNG/PDF plots, Qiskit MPL circuits, & GIFs
├── notes/
│   ├── running_notes.md           # Architectural decisions & primary-source verification log
│   └── arxiv_metadata.json        # Verbatim arXiv titles, authors, and abstracts
├── build_presentation.py          # Builds presentation.pptx (16 slides)
├── presentation.pptx              # Final slide deck with NISER logo, math, circuits & cards
├── report.tex / REPORT.md         # 4-page academic lab report
├── SLIDES.md / SPEAKER_NOTES.md   # Slide-by-slide outline & 15-min presentation script
└── Proff_instructions.txt         # Course project instructions
```

---

## Key Verified Results

1. **SVD & Schmidt Decomposition (`01_svd_and_bell.py`):**
   - Bell state $|\Phi^+\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)$ reshapes to $C = \frac{1}{\sqrt{2}} I_2$ with singular values $\sigma_1 = \sigma_2 = 1/\sqrt{2}$ (rank 2, $S_{\mathrm{vN}} = 1.0\text{ bit}$), contrasted against separable $|+0\rangle$ (rank 1, $S_{\mathrm{vN}} = 0$).
2. **$n = 16$ 1D TFIM Exact Diagonalization (`02_tfim_schmidt_ed.py`):**
   - $8 \mid 8$ bipartition ($256 \times 256$ SVD) across $g \in [0.2, 2.0]$: $Z_2$-symmetric ground state shows the $1$-bit cat plateau ($1.0083$ bits at $g=0.6$), while symmetry breaking ($h_z = 10^{-3}$) exposes the critical peak ($0.7749$ bits at $g=0.9$, $0.6068$ bits at $g=1.0$).
   - Retaining only $\chi = 4$ Schmidt values achieves fidelity **$0.999995$** and variational energy error $\Delta E = 2.17 \times 10^{-5}$ at criticality ($g = 1.0$).
3. **8-Variable Qiskit QSVT Solver (`03_qsvt_phase_angles.py`, `04_qsvt_8var_qiskit.py`):**
   - Solves $A_{\mathrm{raw}} x = b$ where $A_{\mathrm{raw}} = 0.60\,I + 0.15\,X_0 + 0.10\,Z_1 + 0.05\,X_1 Z_2$ ($\alpha = 0.90$, $\kappa = 2.548$) using an explicit 2-ancilla LCU block encoding ($1.45 \times 10^{-15}$ error) + 1 real-part ancilla + 3 system qubits ($6$ qubits total).
   - **Degree $d = 15$:** State fidelity **$0.999967$** ($L_2$ error $0.00572$, $P_{\mathrm{succ}} = 8.43\%$).
   - **Degree $d = 25$:** State fidelity **$0.999996$** ($L_2$ error $0.00207$, $P_{\mathrm{succ}} = 8.45\%$).
4. **Hybrid Noise Absorption (`05_hybrid_noise_study.py`):**
   - Low-degree QSVT ($d = 7$) reaches fidelity $0.9933$.
   - Under $40\%$ depolarizing noise ($\lambda = 0.40$, $4{,}000$ shots), depolarizing-mitigated scalar post-processing holds $\langle x|M|x\rangle$ RMSE to **$0.0272$** (vs. $0.2952$ unmitigated). Qiskit Aer density-matrix simulations ($p_{2q} = 10^{-3}$) confirm mixed-state purity decay ($0.6942$, fidelity $0.8258$).

---

## Reproducing Everything

```bash
pip install numpy scipy matplotlib qiskit qiskit-aer pylatexenc pillow python-pptx

python3 scripts/01_svd_and_bell.py
python3 scripts/02_tfim_schmidt_ed.py
python3 scripts/03_qsvt_phase_angles.py
python3 scripts/04_qsvt_8var_qiskit.py
python3 scripts/05_hybrid_noise_study.py
python3 scripts/06_plot_and_assets.py
python3 build_presentation.py
```

---

## References
1. A. W. Harrow, A. Hassidim, and S. Lloyd, *Phys. Rev. Lett.* **103**, 150502 (2009), [arXiv:0811.3171](https://arxiv.org/abs/0811.3171).
2. A. Gilyén, Y. Su, G. H. Low, and N. Wiebe, *STOC* (2019), [arXiv:1806.01838](https://arxiv.org/abs/1806.01838).
3. A.-I. Lefterovici et al., *IEEE Trans. Quantum Eng.* (2025), [arXiv:2503.21420](https://arxiv.org/abs/2503.21420).
4. B. D. Clader, B. C. Jacobs, and C. R. Sprouse, *Phys. Rev. Lett.* **110**, 250504 (2013), [arXiv:1301.2340](https://arxiv.org/abs/1301.2340); A. Scherer et al., [arXiv:1505.06552](https://arxiv.org/abs/1505.06552).
5. Y. Tong, D. An, N. Wiebe, and L. Lin, *Phys. Rev. A* **104**, 032422 (2021), [arXiv:2008.13295](https://arxiv.org/abs/2008.13295).
6. I. Kerenidis and A. Prakash, *ACM Trans. Quantum Comput.* (2020), [arXiv:1808.09266](https://arxiv.org/abs/1808.09266).
