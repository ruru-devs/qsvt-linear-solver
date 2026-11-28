# Complete Theory, Code & Viva Preparation Guide
**Project:** From SVD and Schmidt Decomposition to QSVT-Based Quantum Linear Solvers  
**Presenter:** Omm Biswal (3rd Year Int. MSc, SPS, 2411122, NISER)  
**Advisor:** Prof. Subhasish Basak  

> **Focus Note:** The core physics & linear-algebra focus of this project is **SVD and Schmidt Decomposition** (and how singular values capture entanglement, truncation, and matrix inversion). Quantum Linear Solvers (**QSVT** and **HHL**) are presented at the **conceptual/intent level** with an explicit 8-variable Qiskit demonstration.

---

## Part 1: Singular Value Decomposition (SVD) from Scratch

### 1.1 Why Do We Need SVD?
In linear algebra, eigendecomposition ($A = P D P^{-1}$) only works for square matrices that have a complete basis of eigenvectors. What if $A$ is **rectangular** ($M \times N$), **singular** (not invertible), or **non-diagonalizable**?
The **Singular Value Decomposition (SVD)** works for **every** matrix $A \in \mathbb{C}^{M \times N}$:
$$A = U \Sigma V^\dagger$$
- **$V^\dagger \in \mathbb{C}^{N \times N}$ (Unitary, $V^\dagger V = I_N$):** Columns of $V$ are orthonormal **right singular vectors** $\{|v_1\rangle, \dots, |v_N\rangle\}$ (eigenvectors of $A^\dagger A$).
- **$\Sigma \in \mathbb{R}^{M \times N}$ (Diagonal):** Contains non-negative **singular values** $\sigma_1 \ge \sigma_2 \ge \dots \ge \sigma_r > 0$ along the main diagonal ($r = \mathrm{rank}(A)$), where $\sigma_k = \sqrt{\lambda_k(A^\dagger A)}$.
- **$U \in \mathbb{C}^{M \times M}$ (Unitary, $U^\dagger U = I_M$):** Columns of $U$ are orthonormal **left singular vectors** $\{|u_1\rangle, \dots, |u_M\rangle\}$ (eigenvectors of $A A^\dagger$).

### 1.2 Geometric Meaning & Matrix Action
$$A |v_k\rangle = \sigma_k |u_k\rangle, \qquad A^\dagger |u_k\rangle = \sigma_k |v_k\rangle$$
Geometrically, $A$ takes any vector $x$:
1. $V^\dagger x$ rotates $x$ into the input singular basis.
2. $\Sigma$ stretches/shrinks each coordinate by $\sigma_k$.
3. $U$ rotates into the output singular basis.

### 1.3 Condition Number $\kappa$ & Pseudoinverse $A^{-1}$
- **Condition number:** $\kappa = \sigma_{\max} / \sigma_{\min}$. If $\kappa$ is large, small errors in $b$ blow up by $\kappa$ when solving $Ax = b$.
- **Inversion via SVD:** If $A$ is invertible ($r = N = M$), then:
  $$A^{-1} = V \Sigma^{-1} U^\dagger = \sum_{k=1}^{N} \frac{1}{\sigma_k} |v_k\rangle \langle u_k|$$
  Notice how **inverting a matrix simply means applying $f(\sigma) = 1/\sigma$ to its singular values**! This is the exact conceptual bridge to QSVT.

---

## Part 2: Schmidt Decomposition & Quantum Entanglement

### 2.1 From Matrix SVD to Bipartite Quantum States
Suppose a quantum system has two parts $A$ (dimension $d_A$) and $B$ (dimension $d_B$). Any pure state on $\mathcal{H}_A \otimes \mathcal{H}_B$ is:
$$|\psi\rangle_{AB} = \sum_{i=0}^{d_A-1} \sum_{j=0}^{d_B-1} C_{ij} |i\rangle_A |j\rangle_B$$
The coefficients $C_{ij}$ form a $d_A \times d_B$ matrix $C$. Taking its SVD $C = U \Sigma V^\dagger$ ($C_{ij} = \sum_k U_{ik} \sigma_k V^\dagger_{kj}$) and absorbing $U$ into $|u_k\rangle_A = \sum_i U_{ik}|i\rangle_A$ and $V^\dagger$ into $|v_k\rangle_B = \sum_j V^\dagger_{kj}|j\rangle_B$ gives the **Schmidt Decomposition**:
$$|\psi\rangle_{AB} = \sum_{k=1}^{r} \sigma_k |u_k\rangle_A |v_k\rangle_B$$
- **Normalization:** $\langle \psi | \psi \rangle = 1 \implies \sum_{k=1}^r \sigma_k^2 = 1$.
- **Schmidt Rank $r$:** Number of non-zero singular values.
  - $r = 1 \implies |\psi\rangle_{AB} = |u_1\rangle_A \otimes |v_1\rangle_B$ (**separable / product state**, zero entanglement).
  - $r > 1 \implies$ **entangled** (cannot be written as a single tensor product).
- **Entanglement Spectrum:** The probabilities $p_k = \sigma_k^2$ (which are also the eigenvalues of the reduced density matrix $\rho_A = \mathrm{Tr}_B(|\psi\rangle\langle\psi|) = U \Sigma^2 U^\dagger$).
- **Von Neumann Entropy:**
  $$S_{\mathrm{vN}} = -\mathrm{Tr}(\rho_A \log_2 \rho_A) = -\sum_{k=1}^{r} \sigma_k^2 \log_2(\sigma_k^2)$$

### 2.2 Bell State $|\Phi^+\rangle$ vs. Product State $|+0\rangle$
- **Bell State $|\Phi^+\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)$:**
  $$C = \begin{pmatrix} 1/\sqrt{2} & 0 \\ 0 & 1/\sqrt{2} \end{pmatrix}$$
  Here $C$ is already diagonal with $U = V = I_2$ and $\sigma_1 = \sigma_2 = 1/\sqrt{2}$. Rank $r = 2$ (inseparable!) and $S_{\mathrm{vN}} = -\frac{1}{2}\log_2\frac{1}{2} - \frac{1}{2}\log_2\frac{1}{2} = 1.0\text{ bit}$.
- **Product State $|+0\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |10\rangle)$:**
  $$C = \begin{pmatrix} 1/\sqrt{2} & 0 \\ 1/\sqrt{2} & 0 \end{pmatrix}$$
  Its singular values are $\sigma = [1, 0]$ (rank $r = 1$, $S_{\mathrm{vN}} = 0.0\text{ bits}$).

---

## Part 3: $n = 16$ 1D Transverse-Field Ising Model (TFIM)

### 3.1 Physical Model
$$H = -\sum_{i=0}^{n-2} Z_i Z_{i+1} - g \sum_{i=0}^{n-1} X_i \qquad (n = 16 \implies \dim = 2^{16} = 65{,}536)$$
- $g \ll 1$ (Ordered / Ferromagnetic): Spins align along $Z$ ($|\uparrow\cdots\uparrow\rangle, |\downarrow\cdots\downarrow\rangle$).
- $g = g_c = 1$ (Quantum Critical Point): Scale-invariant, gapless phase transition.
- $g \gg 1$ (Disordered / Paramagnetic): Spins polarize along $+X$ ($|+\cdots+\rangle$, product state).

### 3.2 Interpreting `fig1` and `fig2`
- **Bipartition:** Cutting the 16-spin chain in half ($8 \mid 8$) turns the $65{,}536$-component ground state $|\psi_0\rangle$ into a $256 \times 256$ matrix $C$.
- **Why $h_z = 0$ gives $S \approx 1$ bit for $g < 1$:** Exact diagonalization preserves the global spin-flip $Z_2$ symmetry, producing the cat state $\frac{1}{\sqrt{2}}(|\uparrow\cdots\uparrow\rangle + |\downarrow\cdots\downarrow\rangle)$ which has $\lambda_1^2 \approx \lambda_2^2 \approx 0.5$ ($1$ bit of global symmetry entanglement). Adding a tiny symmetry-breaking field $h_z = 10^{-3}$ removes this cat degeneracy and reveals the true **critical entanglement peak** near $g_c = 1$ ($0.7749$ bits at $g=0.9$, $0.6068$ bits at $g=1.0$).
- **Why Truncation to $\chi$ Works (`fig2`):** Because 1D gapped ground states obey the **area law** ($S \le \text{const}$), the entanglement spectrum $\lambda_k^2$ decays exponentially. Keeping only $\chi = 4$ out of $256$ Schmidt values gives fidelity $0.999995$ and energy error $\Delta E = 2.17 \times 10^{-5}$ even at criticality $g = 1.0$! (This is the foundation of DMRG / MPS tensor networks.)

---

## Part 4: Intent of QSVT & HHL (Quantum Linear Solvers)

### 4.1 Creative Idea: Using Singular Values to Invert Matrices on a Quantum Computer
Classically, Gaussian elimination takes $\mathcal{O}(N^3)$ time. Quantum computers can prepare a **quantum state** $|x\rangle \propto A^{-1}|b\rangle$ in $\mathrm{poly}(\log N)$ time (for sparse, well-conditioned $A$).
- **How HHL (`arXiv:0811.3171`) works (Intent):** Uses Quantum Phase Estimation (QPE) to write eigenvalues $\lambda_k$ of $A$ into an ancilla register, applies a controlled rotation by $\arcsin(C/\lambda_k)$, and uncomputes QPE. Scales as $\tilde{\mathcal{O}}(\log(N) s^2 \kappa^2 / \varepsilon)$.
- **How QSVT (`arXiv:1806.01838`) works (Intent):**
  1. Embed $A/\alpha$ into the top-left block of a larger unitary matrix $U_A$ (**block encoding**).
  2. Interleave $U_A$ with simple single/ancilla-qubit phase rotations parameterized by precomputed **phase angles** $\Phi$. *(Important: we do NOT pass singular values into the circuit; we pass $U_A$ and $\Phi$!)*
  3. The angles $\Phi$ define an odd polynomial $P(x) \approx s/x$ on $[-1, -\delta]\cup[\delta, 1]$, transforming $A/\alpha \mapsto U P(\Sigma/\alpha) V^\dagger \approx (s\alpha) A^{-1}$.
  4. **Advantage:** No QPE register needed, and precision scaling improves exponentially from $1/\varepsilon$ to $\log(1/\varepsilon)$ (`arXiv:2503.21420` shows QSVT outperforms HHL by orders of magnitude in oracle query counts).

---

## Part 5: Walkthrough of Every Script & Plot in `scripts/` & `figures/`

| Script | What It Computes | Output Data & Figure |
| :--- | :--- | :--- |
| `01_svd_and_bell.py` | Verifies $3\times 2$ SVD ($1.3\times 10^{-15}$ err) and Schmidt decomposition of $|\Phi^+\rangle$ vs $|+0\rangle$. | `data/svd_and_bell.json` |
| `02_tfim_schmidt_ed.py` | Sparse ED of $n=16$ TFIM ($65{,}536$ dim) across $g \in [0.2, 2.0]$ + $\chi$-truncation. | `data/tfim_n16_schmidt.json` $\to$ `fig1`, `fig2` |
| `03_qsvt_phase_angles.py` | Fits odd Chebyshev poly $P(x) \approx s/x$ on $[0.3, 1]$ and optimizes symmetric QSP angles $\Phi$. | `data/qsvt_phase_angles.json` $\to$ `fig3` |
| `04_qsvt_8var_qiskit.py` | Builds 6-qubit LCU + QSVT circuit in Qiskit 2.6.2 for $8\times 8$ system ($\kappa=2.548$); gets $F=0.999967$ ($d=15$), $0.999996$ ($d=25$). | `data/qsvt_8var_qiskit.json` $\to$ `fig4`, `fig_qiskit_*`, `anim_qsvt_evolution.gif` |
| `05_hybrid_noise_study.py` | Tests mixed-state depolarizing noise $\rho = (1-\lambda)|x\rangle\langle x| + \lambda I/N$ + Aer gate noise ($d=7$). | `data/hybrid_noise_study.json` $\to$ `fig5` |
| `06_plot_and_assets.py` | Renders `fig1`–`fig5`, 5 arXiv paper cards (`paper_*.png`), and evolution GIF. | `figures/*` |
| `07_render_latex_slides.py` | Compiles crisp dark-theme LaTeX equations & 2D matrices via Tectonic for PPTX slides. | `figures/eq_*.png` |

---

## Part 6: Post-Presentation Viva Questions & Model Answers

1. **Q: What is the difference between Eigendecomposition and SVD?**  
   **A:** Eigendecomposition ($A = P D P^{-1}$) only exists for square, diagonalizable matrices and its basis $P$ need not be orthogonal. SVD ($A = U \Sigma V^\dagger$) exists for *any* $M \times N$ matrix, $U$ and $V$ are always unitary/orthogonal, and singular values $\sigma_k \ge 0$ are always real and non-negative.

2. **Q: How is Schmidt decomposition related to SVD?**  
   **A:** Reshaping a bipartite state $|\psi\rangle_{AB} = \sum_{i,j} C_{ij} |i\rangle_A |j\rangle_B$ into matrix $C$ and taking its SVD $C = U \Sigma V^\dagger$ directly gives the Schmidt decomposition $|\psi\rangle_{AB} = \sum_k \sigma_k |u_k\rangle_A |v_k\rangle_B$. The singular values $\sigma_k$ are the Schmidt coefficients, and $\sigma_k^2$ are the eigenvalues of the reduced density matrix $\rho_A$.

3. **Q: Why can't a Bell state $|\Phi^+\rangle$ be written as a product state?**  
   **A:** Its reshaped coefficient matrix is $C = \frac{1}{\sqrt{2}} I_2$, which has two non-zero singular values ($\sigma_1 = \sigma_2 = 1/\sqrt{2}$, Schmidt rank $2$). A product state $|a\rangle_A \otimes |b\rangle_B$ has $C = a b^T$, which is strictly rank $1$.

4. **Q: Why does the $n=16$ TFIM entropy sit at $1$ bit for $g < 1$ when $h_z = 0$?**  
   **A:** Because $H$ commutes with the global spin-flip operator $\prod_i X_i$, exact diagonalization returns the $Z_2$-symmetric cat state $\frac{1}{\sqrt{2}}(|\uparrow\cdots\uparrow\rangle + |\downarrow\cdots\downarrow\rangle)$, which has $\lambda_1^2 = \lambda_2^2 = 0.5$ ($S = 1$ bit). Adding a tiny symmetry-breaking field $h_z = 10^{-3}$ collapses the cat state and reveals the critical peak at $g = 1$.

5. **Q: Why is $\chi = 4$ sufficient to get $0.999995$ fidelity in $n=16$ TFIM?**  
   **A:** 1D local Hamiltonians obey the entanglement area law: entanglement entropy across a cut is bounded (or grows only logarithmically at criticality), so the singular values $\sigma_k$ decay exponentially. Most of the $256$ modes carry negligible weight.

6. **Q: In QSVT, do we compute the SVD on the quantum computer and pass singular values into the circuit?**  
   **A:** **No!** That would defeat the purpose. We supply a *block encoding* $U_A$ of $A/\alpha$ and precomputed classical *phase angles* $\Phi$ that define a polynomial $P(x) \approx s/x$. The circuit transforms all singular values simultaneously in superposition without ever measuring or extracting them.

7. **Q: Why does QSVT outperform HHL?**  
   **A:** HHL relies on Quantum Phase Estimation (QPE) and controlled rotations, giving $\tilde{\mathcal{O}}(\log(N) s^2 \kappa^2 / \varepsilon)$ complexity ($1/\varepsilon$ precision cost and large QPE ancilla overhead). QSVT eliminates QPE, achieving $\log(1/\varepsilon)$ precision scaling and lower query counts in benchmarks (`arXiv:2503.21420`).

8. **Q: Why can't we just read out the full solution vector $x$ from a QSVT solver?**  
   **A:** The output is an $n$-qubit amplitude-encoded quantum state $|x\rangle$ ($N = 2^n$ amplitudes). Full state tomography requires $\sim N/\varepsilon^2$ measurements, erasing the exponential speedup. Thus QSVT is only advantageous when we want a scalar functional $\langle x|M|x\rangle$ or a sparse/compressible output.

9. **Q: Why do you model hardware noise as a mixed state $\rho$ instead of adding Gaussian noise to $|x\rangle$?**  
   **A:** Gate decoherence and depolarizing errors entangle the system with the environment, producing a statistical mixture $\rho = (1-\lambda)|x\rangle\langle x| + \lambda I/N$ with purity $\mathrm{Tr}(\rho^2) < 1$, not a pure vector $|x + \delta x\rangle$. Classical post-processing (like depolarizing rescaling) must be designed around $\rho$.
