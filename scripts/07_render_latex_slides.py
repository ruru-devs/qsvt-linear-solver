"""
07_render_latex_slides.py - Renders crisp, dark-theme LaTeX equation & 2D matrix
PNGs using Tectonic + pdftoppm for embedding in presentation.pptx.
"""

import os
import subprocess
import tempfile
from PIL import Image, ImageChops

os.makedirs("figures", exist_ok=True)
TECTONIC = os.path.expanduser("~/.local/bin/tectonic")

TEX_PREAMBLE = r"""
\documentclass[border=10pt,varwidth=14cm]{standalone}
\usepackage{amsmath,amssymb,amsfonts,xcolor,booktabs,array}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\pagecolor[HTML]{1E293B}
\color[HTML]{F8FAFC}
\begin{document}
\sffamily
"""


def render_tex_to_png(body_tex, out_png, dpi=300, width_cm="13cm"):
    tex_src = (
        f"\\documentclass[border=8pt,varwidth={width_cm}]{{standalone}}\n"
        "\\usepackage{amsmath,amssymb,amsfonts,xcolor,booktabs,array}\n"
        "\\usepackage[T1]{fontenc}\n"
        "\\usepackage{lmodern}\n"
        "\\pagecolor[HTML]{1E293B}\n"
        "\\color[HTML]{F8FAFC}\n"
        "\\begin{document}\n\\sffamily\n"
        + body_tex
        + "\n\\end{document}\n"
    )
    with tempfile.TemporaryDirectory() as tmp:
        tex_path = os.path.join(tmp, "eq.tex")
        pdf_path = os.path.join(tmp, "eq.pdf")
        png_prefix = os.path.join(tmp, "eq")
        with open(tex_path, "w") as f:
            f.write(tex_src)
        subprocess.run([TECTONIC, tex_path], cwd=tmp, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-singlefile", pdf_path, png_prefix],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        im = Image.open(png_prefix + ".png").convert("RGB")
        # Trim outer uniform padding slightly while keeping a clean margin
        bg = Image.new("RGB", im.size, (0x1E, 0x29, 0x3B))
        diff = ImageChops.difference(im, bg)
        bbox = diff.getbbox()
        if bbox:
            pad = 14
            x0 = max(0, bbox[0] - pad)
            y0 = max(0, bbox[1] - pad)
            x1 = min(im.width, bbox[2] + pad)
            y1 = min(im.height, bbox[3] + pad)
            im = im.crop((x0, y0, x1, y1))
        im.save(out_png)
        print(f"[+] Rendered {out_png} ({im.size[0]}x{im.size[1]})")


def main():
    # 1. Slide 2: SVD Main Equation
    render_tex_to_png(r"""
    \centering\large
    {\color[HTML]{06D6A0}\textbf{Singular Value Decomposition (SVD)}}\\[6pt]
    $A = U\,\Sigma\,V^\dagger \qquad \bigl(A \in \mathbb{C}^{M \times N},\;\; \operatorname{rank}(A)=r \le \min(M,N)\bigr)$\\[6pt]
    $A|v_k\rangle = \sigma_k |u_k\rangle, \qquad A^\dagger |u_k\rangle = \sigma_k |v_k\rangle, \qquad \kappa = \dfrac{\sigma_{\max}}{\sigma_{\min}}$
    """, "figures/eq_svd_main.png", width_cm="16cm")

    # 2. Slide 2: SVD 3-Matrix Visual
    render_tex_to_png(r"""
    \centering\normalsize
    $\underbrace{\begin{pmatrix} | & & | \\ u_1 & \cdots & u_M \\ | & & | \end{pmatrix}}_{U \in \mathbb{C}^{M\times M}\text{ (unitary)}}
    \;\;
    \underbrace{\begin{pmatrix} \sigma_1 & 0 & \cdots & 0 \\ 0 & \sigma_2 & \cdots & 0 \\ \vdots & \vdots & \ddots & \vdots \\ 0 & 0 & \cdots & 0 \end{pmatrix}}_{\Sigma \in \mathbb{R}^{M\times N}\;(\sigma_1 \ge \dots \ge \sigma_r > 0)}
    \;\;
    \underbrace{\begin{pmatrix} \text{---} & v_1^\dagger & \text{---} \\ & \vdots & \\ \text{---} & v_N^\dagger & \text{---} \end{pmatrix}}_{V^\dagger \in \mathbb{C}^{N\times N}\text{ (unitary)}}$
    """, "figures/eq_svd_components.png", width_cm="18cm")

    # 3. Slide 3: General Schmidt Decomposition
    render_tex_to_png(r"""
    \centering\normalsize
    {\color[HTML]{38BDF8}\textbf{Bipartite State Reshaping $\to$ SVD}}\\[6pt]
    $|\psi\rangle_{AB} = \displaystyle\sum_{i,j} C_{ij}\,|i\rangle_A|j\rangle_B
    \;\;\xrightarrow{\;C = U\Sigma V^\dagger\;}\;\;
    |\psi\rangle_{AB} = \sum_{k=1}^{r} \sigma_k\,|u_k\rangle_A|v_k\rangle_B \quad \Bigl(\sum_{k=1}^r \sigma_k^2 = 1\Bigr)$\\[6pt]
    $S_{\mathrm{vN}} = -\displaystyle\sum_{k=1}^{r} \sigma_k^2 \log_2(\sigma_k^2)$
    """, "figures/eq_schmidt_general.png", width_cm="18cm")

    # 4. Slide 3: Bell State Singular Matrix
    render_tex_to_png(r"""
    \centering\normalsize
    {\color[HTML]{06D6A0}\textbf{Maximally Entangled Bell State $|\Phi^+\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)$}}\\[8pt]
    $C = \begin{pmatrix} 1/\sqrt{2} & 0 \\[4pt] 0 & 1/\sqrt{2} \end{pmatrix}
    = I_2 \begin{pmatrix} 1/\sqrt{2} & 0 \\[4pt] 0 & 1/\sqrt{2} \end{pmatrix} I_2$\\[8pt]
    $\text{Schmidt rank } r = 2\text{ (Inseparable)} \qquad S_{\mathrm{vN}} = 1.0\text{ bit}$
    """, "figures/eq_bell_matrix.png", width_cm="11.5cm")

    # 5. Slide 3: Separable Product State Matrix
    render_tex_to_png(r"""
    \centering\normalsize
    {\color[HTML]{FFD166}\textbf{Separable Product State $|+0\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |10\rangle)$}}\\[8pt]
    $C = \begin{pmatrix} 1/\sqrt{2} & 0 \\[4pt] 1/\sqrt{2} & 0 \end{pmatrix}
    = U \begin{pmatrix} 1 & 0 \\[4pt] 0 & 0 \end{pmatrix} V^\dagger$\\[8pt]
    $\text{Schmidt rank } r = 1\text{ (Factorizable)} \qquad S_{\mathrm{vN}} = 0.0\text{ bits}$
    """, "figures/eq_product_matrix.png", width_cm="11.5cm")

    # 5b. Slide 4 (Left): Explicit Entanglement Entropy Calculation - Bell State (2 qubits)
    render_tex_to_png(r"""
    \raggedright\normalsize
    {\color[HTML]{06D6A0}\textbf{Fully Entangled: Bell State $|\Phi^+\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)$}}\\[8pt]
    $\bullet\;\text{Schmidt coeffs:}\quad \sigma_1 = \dfrac{1}{\sqrt{2}},\;\; \sigma_2 = \dfrac{1}{\sqrt{2}}$\\[6pt]
    $\bullet\;\text{Spectrum ($\rho_A = \Sigma^2$):}\quad p_1 = \sigma_1^2 = \dfrac{1}{2},\;\; p_2 = \sigma_2^2 = \dfrac{1}{2}$\\[8pt]
    $\bullet\;\text{Von Neumann Entropy:}$\\[4pt]
    $\quad S_{\mathrm{vN}} = -\displaystyle\sum_{k=1}^{2} p_k \log_2 p_k = -\dfrac{1}{2}\log_2\!\left(\dfrac{1}{2}\right) - \dfrac{1}{2}\log_2\!\left(\dfrac{1}{2}\right) = \mathbf{1.0\text{ bit}}$\\[8pt]
    $\bullet\;\text{Subsystem Purity:}\quad \operatorname{Tr}(\rho_A^2) = p_1^2 + p_2^2 = \dfrac{1}{4} + \dfrac{1}{4} = \dfrac{1}{2} < 1$
    """, "figures/eq_calc_bell.png", width_cm="13.5cm")

    # 5c. Slide 4 (Right): Explicit Entanglement Entropy Calculation - Separable State (2 qubits)
    render_tex_to_png(r"""
    \raggedright\normalsize
    {\color[HTML]{FFD166}\textbf{Non-Entangled: Separable State $|+0\rangle = |+\rangle_A \otimes |0\rangle_B$}}\\[8pt]
    $\bullet\;\text{Schmidt coeffs:}\quad \sigma_1 = 1,\;\; \sigma_2 = 0$\\[6pt]
    $\bullet\;\text{Spectrum ($\rho_A = \Sigma^2$):}\quad p_1 = \sigma_1^2 = 1,\;\; p_2 = \sigma_2^2 = 0$\\[8pt]
    $\bullet\;\text{Von Neumann Entropy:}$\\[4pt]
    $\quad S_{\mathrm{vN}} = -\displaystyle\sum_{k=1}^{2} p_k \log_2 p_k = -1\cdot\log_2(1) - 0 = \mathbf{0.0\text{ bits}}$\\[8pt]
    $\bullet\;\text{Subsystem Purity:}\quad \operatorname{Tr}(\rho_A^2) = p_1^2 + p_2^2 = 1^2 + 0^2 = 1$
    """, "figures/eq_calc_sep.png", width_cm="13.5cm")

    # 6. Slide 7: QSVT Intent & Matrix Inverse (Handwaved, Clear 2D Matrices)
    render_tex_to_png(r"""
    \raggedright\normalsize
    {\color[HTML]{38BDF8}\textbf{1. Block Encoding of $A/\alpha$ ($\|A/\alpha\|_2 \le 1$):}}\\[4pt]
    \centering
    $U_A = \begin{pmatrix} A/\alpha & * \\[3pt] * & * \end{pmatrix} \quad \Longleftrightarrow \quad \tilde{\Pi}\,U_A\,\Pi = \dfrac{A}{\alpha}$\\[8pt]
    \raggedright
    {\color[HTML]{06D6A0}\textbf{2. Polynomial Action via Phase Angles $\Phi$:}}\\[4pt]
    \centering
    $\tilde{\Pi}\,U_{\Phi}^{\mathrm{QSVT}}\,\Pi = U\,P(\Sigma/\alpha)\,V^\dagger$\\[8pt]
    \raggedright
    {\color[HTML]{FFD166}\textbf{3. Matrix Inversion ($P(x) \approx s/x$ on $|x| \ge \delta$):}}\\[4pt]
    \centering
    $U\,P(\Sigma/\alpha)\,V^\dagger \;\approx\; (s\alpha)\,V\,\Sigma^{-1}\,U^\dagger \;=\; (s\alpha)\,A^{-1}$
    """, "figures/eq_qsvt_intent.png", width_cm="11.5cm")

    # 7. Slide 9: Complexity Table (LaTeX-typeset)
    render_tex_to_png(r"""
    \centering\small
    \begin{tabular}{llll}
    \toprule
    {\color[HTML]{38BDF8}\textbf{Solver}} & {\color[HTML]{38BDF8}\textbf{Complexity}} & {\color[HTML]{38BDF8}\textbf{Output}} & {\color[HTML]{38BDF8}\textbf{Key Assumptions}} \\
    \midrule
    Gauss.\ Elim. & $\mathcal{O}(N^3)$ & Full $x \in \mathbb{C}^N$ & Dense matrix, exact arithmetic \\[4pt]
    Sparse CG & $\mathcal{O}(N s \kappa \log(1/\varepsilon))$ & Full $x \in \mathbb{C}^N$ & $s$-sparse symmetric pos.-def. \\[4pt]
    HHL (0811.3171) & $\tilde{\mathcal{O}}(\log(N)\, s^2 \kappa^2 / \varepsilon)$ & $|x\rangle \to \langle x|M|x\rangle$ & QPE + ctrl-$R_y$; sparse Ham.\ sim. \\[4pt]
    QSVT (1806.01838) & $\tilde{\mathcal{O}}(\alpha \kappa \log(1/\varepsilon))$ {\scriptsize(VTAA)} & $|x\rangle \to \langle x|M|x\rangle$ & Block enc.\ ($\alpha \ge \|A\|$); no QPE \\
    \bottomrule
    \end{tabular}
    """, "figures/eq_complexity_table.png", width_cm="18cm")


if __name__ == "__main__":
    main()
