"""
build_presentation.py - Builds presentation.pptx (16 slides) for:
"QSVT-Based Quantum Linear Solvers: From SVD & Schmidt Decomposition to Hybrid Post-Processing"
"""

import os
import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

BG_DARK = RGBColor(0x0F, 0x17, 0x2A)
CARD_DARK = RGBColor(0x1E, 0x29, 0x3B)
BORDER_DARK = RGBColor(0x33, 0x41, 0x55)
TEXT_MAIN = RGBColor(0xF8, 0xFA, 0xFC)
TEXT_LIGHT = RGBColor(0xE2, 0xE8, 0xF0)
TEXT_MUTED = RGBColor(0x94, 0xA3, 0xB8)
ACCENT_CYAN = RGBColor(0x38, 0xBD, 0xF8)
ACCENT_TEAL = RGBColor(0x06, 0xD6, 0xA0)
ACCENT_AMBER = RGBColor(0xFF, 0xD1, 0x66)
ACCENT_ORANGE = RGBColor(0xF9, 0x73, 0x16)


def set_dark_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK


def add_header(slide, title_text, subtitle_text=None):
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(12.1), Inches(0.92))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(25)
    p.font.bold = True
    p.font.color.rgb = TEXT_MAIN
    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.size = Pt(13)
        p2.font.color.rgb = ACCENT_CYAN
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.20), Inches(12.1), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER_DARK
    line.line.fill.background()


def add_card(slide, left, top, width, height, title=None, lines=None, font_size=14, title_color=ACCENT_CYAN):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_DARK
    card.line.color.rgb = BORDER_DARK
    card.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(left + Inches(0.22), top + Inches(0.18), width - Inches(0.44), height - Inches(0.36))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    if title:
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(font_size + 2)
        p.font.bold = True
        p.font.color.rgb = title_color
        p.space_after = Pt(8)
        first = False
    if lines:
        for line in lines:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.text = line
            p.font.size = Pt(font_size)
            p.font.color.rgb = TEXT_LIGHT
            p.space_after = Pt(8)


def add_styled_table(slide, left, top, width, height, headers, rows, font_size=12):
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), left, top, width, height)
    table = table_shape.table
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0x16, 0x22, 0x35)
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.alignment = PP_ALIGN.CENTER
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD_DARK if r_idx % 2 == 0 else RGBColor(0x19, 0x23, 0x34)
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.alignment = PP_ALIGN.CENTER
            p.font.size = Pt(font_size)
            p.font.color.rgb = TEXT_LIGHT


def safe_add_picture(slide, img_path, left, top, width=None, height=None):
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, left, top, width=width, height=height)


def add_footer(slide, num, total=16):
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(7.14), Inches(12.1), Inches(0.28))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = f"QSVT-Based Quantum Linear Solvers   |   Omm Biswal (2411122)   |   Slide {num} / {total}"
    p.alignment = PP_ALIGN.RIGHT
    p.font.size = Pt(10)
    p.font.color.rgb = TEXT_MUTED


def main():
    with open("data/qsvt_8var_qiskit.json") as f:
        qd = json.load(f)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 16

    # Slide 1: Title Page with NISER Logo
    s1 = prs.slides.add_slide(blank)
    set_dark_bg(s1)
    safe_add_picture(s1, "figures/niser_logo.png", Inches(0.8), Inches(0.65), width=Inches(1.55))

    tb_inst = s1.shapes.add_textbox(Inches(2.55), Inches(0.95), Inches(9.8), Inches(0.9))
    tf_inst = tb_inst.text_frame
    p_inst = tf_inst.paragraphs[0]
    p_inst.text = "National Institute of Science Education and Research (NISER)"
    p_inst.font.size = Pt(18)
    p_inst.font.bold = True
    p_inst.font.color.rgb = ACCENT_CYAN
    p_inst2 = tf_inst.add_paragraph()
    p_inst2.text = "School of Physical Sciences  |  P341 / 745 Computational Physics Laboratory"
    p_inst2.font.size = Pt(13)
    p_inst2.font.color.rgb = TEXT_MUTED

    tb_title = s1.shapes.add_textbox(Inches(0.8), Inches(2.5), Inches(11.7), Inches(2.1))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.text = "QSVT-Based Quantum Linear Solvers"
    pt.font.size = Pt(42)
    pt.font.bold = True
    pt.font.color.rgb = TEXT_MAIN
    pt2 = tf_t.add_paragraph()
    pt2.text = "From Singular Value & Schmidt Decomposition to Noise-Tolerant Hybrid Post-Processing"
    pt2.font.size = Pt(19)
    pt2.font.color.rgb = ACCENT_TEAL

    add_card(s1, Inches(0.8), Inches(5.05), Inches(11.7), Inches(1.55), None, [
        "Presented by:  Omm Biswal   |   3rd Year Int. MSc (SPS)   |   Roll No: 2411122",
        "Presented to:  Prof. Subhasish Basak"
    ], font_size=16)
    add_footer(s1, 1, TOTAL)

    # Slide 2: SVD Explicit Math
    s2 = prs.slides.add_slide(blank)
    set_dark_bg(s2)
    add_header(s2, "1. Singular Value Decomposition (SVD)",
               "Fundamental matrix factorization A = U Σ V†")
    add_card(s2, Inches(0.6), Inches(1.5), Inches(12.1), Inches(1.3), "Core Factorization", [
        "A  =  U  Σ  V†       for any A ∈ ℂ^(M × N)  of rank r ≤ min(M, N)",
        "Action on right singular vector:   A |v_k⟩ = σ_k |u_k⟩      and      A† |u_k⟩ = σ_k |v_k⟩"
    ], font_size=16, title_color=ACCENT_TEAL)

    add_card(s2, Inches(0.6), Inches(3.05), Inches(3.85), Inches(3.6), "U ∈ ℂ^(M × M)  (Unitary)", [
        "• U† U = U U† = I_M",
        "• Columns {|u_1⟩, ..., |u_M⟩} are orthonormal left singular vectors.",
        "• Eigenvectors of A A†."
    ], font_size=14, title_color=ACCENT_CYAN)
    add_card(s2, Inches(4.73), Inches(3.05), Inches(3.85), Inches(3.6), "Σ ∈ ℝ^(M × N)  (Diagonal)", [
        "• Σ = diag(σ_1, σ_2, ..., σ_r, 0, ...)",
        "• Singular values σ_1 ≥ σ_2 ≥ ... ≥ σ_r > 0.",
        "• σ_k = √λ_k(A† A) ≥ 0.",
        "• Condition number: κ = σ_max / σ_min."
    ], font_size=14, title_color=ACCENT_AMBER)
    add_card(s2, Inches(8.86), Inches(3.05), Inches(3.85), Inches(3.6), "V† ∈ ℂ^(N × N)  (Unitary)", [
        "• V† V = V V† = I_N",
        "• Rows of V† (columns of V) are orthonormal right singular vectors.",
        "• Eigenvectors of A† A."
    ], font_size=14, title_color=ACCENT_ORANGE)
    add_footer(s2, 2, TOTAL)

    # Slide 3: Schmidt Decomposition & Bell State Singular Matrix (Explicit Math)
    s3 = prs.slides.add_slide(blank)
    set_dark_bg(s3)
    add_header(s3, "2. Schmidt Decomposition & Bell State Singular Matrix",
               "SVD of a bipartite pure state coefficient matrix C")
    add_card(s3, Inches(0.6), Inches(1.45), Inches(12.1), Inches(1.65), "Bipartite State Reshaping → SVD", [
        "|ψ⟩_AB = ∑_{i,j} C_{ij} |i⟩_A |j⟩_B     with coefficient matrix C ∈ ℂ^(d_A × d_B)",
        "C = U Σ V†   ⟹   |ψ⟩_AB = ∑_{k=1}^r σ_k |u_k⟩_A |v_k⟩_B     (Schmidt coefficients σ_k,  ∑ σ_k² = 1)",
        "Von Neumann Entanglement Entropy:   S_vN = − ∑_k σ_k² log₂(σ_k²)"
    ], font_size=15, title_color=ACCENT_CYAN)

    add_card(s3, Inches(0.6), Inches(3.35), Inches(6.2), Inches(3.45), "Maximally Entangled Bell State |Φ⁺⟩", [
        "|Φ⁺⟩ = (1/√2)(|00⟩ + |11⟩)",
        "C = [ 1/√2   0 ;  0   1/√2 ]  =  I_2 · Σ · I_2",
        "Singular Matrix:   Σ = [ 1/√2   0 ;  0   1/√2 ]",
        "Schmidt rank r = 2  (Inseparable!)",
        "Entanglement spectrum: {1/2, 1/2}  ⟹  S_vN = 1.0 bit"
    ], font_size=14.5, title_color=ACCENT_TEAL)

    add_card(s3, Inches(7.05), Inches(3.35), Inches(5.65), Inches(3.45), "Contrast: Separable Product State |+0⟩", [
        "|+0⟩ = (1/√2)(|00⟩ + |10⟩) = |+⟩_A ⊗ |0⟩_B",
        "C = [ 1/√2   0 ;  1/√2   0 ]",
        "Singular Matrix:   Σ = [ 1   0 ;  0   0 ]",
        "Schmidt rank r = 1  (Factorizable)",
        "Entanglement spectrum: {1, 0}  ⟹  S_vN = 0.0 bits"
    ], font_size=14.5, title_color=ACCENT_AMBER)
    add_footer(s3, 3, TOTAL)

    # Slide 4: n=16 TFIM Entanglement Spectrum
    s4 = prs.slides.add_slide(blank)
    set_dark_bg(s4)
    add_header(s4, "3. Application: n = 16 Transverse-Field Ising Model (TFIM)",
               "Exact diagonalization (dim = 65,536), 8 | 8 bipartition (256 × 256 SVD), critical point g_c = 1")
    safe_add_picture(s4, "figures/fig1_tfim_entropy_and_spectrum.png", Inches(0.7), Inches(1.5), width=Inches(11.9))
    add_footer(s4, 4, TOTAL)

    # Slide 5: Truncation vs Bond Dimension chi
    s5 = prs.slides.add_slide(blank)
    set_dark_bg(s5)
    add_header(s5, "4. Schmidt Truncation (Bond Dimension χ) Across g = 1",
               "Truncated fidelity & variational energy error vs. χ (n = 16 TFIM)")
    safe_add_picture(s5, "figures/fig2_tfim_truncation_chi.png", Inches(0.7), Inches(1.5), width=Inches(11.9))
    add_footer(s5, 5, TOTAL)

    # Slide 6: QSVT Matrix Representation & Inverse (Explicit Math)
    s6 = prs.slides.add_slide(blank)
    set_dark_bg(s6)
    add_header(s6, "5. QSVT: Matrix Representation & Matrix Inversion",
               "Polynomial transformation on singular values via block encoding + phase angles")
    add_card(s6, Inches(0.6), Inches(1.42), Inches(6.05), Inches(5.35), "Explicit Mathematical Formulation", [
        "1. Block Encoding U_A of A/α  (||A/α||₂ ≤ 1):",
        "     U_A = [ A/α   · ;  ·   · ]   ⟺   Π̃ U_A Π = A / α",
        "   (Supply U_A and phase angles Φ — NOT singular values!)",
        "2. Alternating Phase-Rotation Sequence (odd d):",
        "     U_Φ^QSVT = Π_{φ₀} U_A ∏_k (Π_{φ_{2k-1}} U_A† Π_{φ_{2k}} U_A)",
        "     Π_φ = exp(i φ (2Π − I))",
        "3. Singular Value Transformation:",
        "     Π̃ U_Φ^QSVT Π = U  P(Σ/α)  V†",
        "4. Matrix Inversion via Odd Polynomial P(x) ≈ s / x:",
        "     |x| ≥ δ:  U P(Σ/α) V† ≈ (sα) V Σ⁻¹ U† = (sα) A⁻¹"
    ], font_size=13.5, title_color=ACCENT_CYAN)
    safe_add_picture(s6, "figures/fig3_qsvt_poly_inversion.png", Inches(6.8), Inches(1.65), width=Inches(6.0))
    add_footer(s6, 6, TOTAL)

    # Slide 7: QSVT Circuit Structure (Qiskit MPL Diagrams)
    s7 = prs.slides.add_slide(blank)
    set_dark_bg(s7)
    add_header(s7, "6. QSVT Quantum Circuit Architecture (Qiskit)",
               "LCU block encoding U_A + alternating projector-controlled phase rotations")
    add_card(s7, Inches(0.6), Inches(1.38), Inches(12.1), Inches(2.55), "Block Encoding Circuit U_A = PREP† · SELECT · PREP (2 LCU + 3 Sys Qubits)", None, font_size=12, title_color=ACCENT_TEAL)
    safe_add_picture(s7, "figures/fig_qiskit_block_encoding.png", Inches(0.8), Inches(1.85), width=Inches(11.7))

    add_card(s7, Inches(0.6), Inches(4.08), Inches(12.1), Inches(2.85), "QSVT Alternating Phase-Rotation Unit (Real-Part LCU + Π_φ + U_A)", None, font_size=12, title_color=ACCENT_AMBER)
    safe_add_picture(s7, "figures/fig_qiskit_qsvt_unit.png", Inches(0.8), Inches(4.55), width=Inches(11.7))
    add_footer(s7, 7, TOTAL)

    # Slide 8: Complexity Comparison
    s8 = prs.slides.add_slide(blank)
    set_dark_bg(s8)
    add_header(s8, "7. Asymptotic Complexity Comparison",
               "Stated query/time formulas and underlying assumptions (N × N, s-sparse, condition κ, precision ε)")
    add_styled_table(s8, Inches(0.6), Inches(1.6), Inches(12.1), Inches(3.8),
                     ["Algorithm", "Complexity Formula", "Output Type", "Key Assumptions"],
                     [
                         ["Gaussian Elimination", "O(N³)", "Full vector x ∈ ℂ^N", "Dense matrix, exact classical arithmetic"],
                         ["Conjugate Gradient (CG)", "O(N s κ log(1/ε))", "Full vector x ∈ ℂ^N", "s-sparse symmetric positive-definite"],
                         ["HHL (arXiv:0811.3171)", "Õ(log(N) s² κ² / ε)", "State |x⟩ → ⟨x|M|x⟩", "QPE + controlled R_y; sparse Hamiltonian sim."],
                         ["QSVT (arXiv:1806.01838)", "Õ(α κ log(1/ε)) [VTAA]\nÕ(α κ² log(1/ε)) [direct]", "State |x⟩ → ⟨x|M|x⟩", "Block encoding (α ≥ ||A||); no QPE register"]
                     ], font_size=13)
    add_card(s8, Inches(0.6), Inches(5.65), Inches(12.1), Inches(1.2), None, [
        "Key Improvement: QSVT replaces HHL's QPE + controlled rotation, improving precision dependence exponentially from 1/ε to log(1/ε)."
    ], font_size=14.5)
    add_footer(s8, 8, TOTAL)

    # Slide 9: HHL & QLS Comparison Papers
    s9 = prs.slides.add_slide(blank)
    set_dark_bg(s9)
    add_header(s9, "8. Connection to HHL & Functional QLS Benchmarking",
               "Harrow-Hassidim-Lloyd (2009) and Lefterovici et al. (arXiv:2503.21420)")
    safe_add_picture(s9, "figures/paper_hhl.png", Inches(0.55), Inches(1.55), width=Inches(6.05))
    safe_add_picture(s9, "figures/paper_qls_comp.png", Inches(6.75), Inches(1.55), width=Inches(6.05))
    add_card(s9, Inches(0.55), Inches(4.75), Inches(12.25), Inches(2.05), "Primary-Source Verification Notes", [
        "• arXiv:2503.21420 benchmarks 4 functional QLS (HHL, 2× LCU, QSVT) via explicit oracle query-count formulas.",
        "• Across random, MIPLIB simplex, and Poisson systems, HHL underperforms by orders of magnitude while QSVT performs best.",
        "• Scope caveat: compares functional inversion query counts (excluding adiabatic QLS & full fault-tolerant compilation)."
    ], font_size=13.5, title_color=ACCENT_AMBER)
    add_footer(s9, 9, TOTAL)

    # Slide 10: 8-Variable Qiskit Demo
    s10 = prs.slides.add_slide(blank)
    set_dark_bg(s10)
    add_header(s10, "9. Concrete 8-Variable (3-Qubit) QSVT Demo in Qiskit",
               f"A_raw = 0.60 I + 0.15 X₀ + 0.10 Z₁ + 0.05 X₁Z₂  (α = 0.90, κ = {qd['kappa']:.3f})  |  6 Qubits Total")
    safe_add_picture(s10, "figures/fig4_qsvt_8var_solution.png", Inches(0.55), Inches(1.55), width=Inches(7.7))
    safe_add_picture(s10, "figures/anim_qsvt_evolution.gif", Inches(8.4), Inches(1.55), width=Inches(4.4))
    add_card(s10, Inches(0.55), Inches(5.0), Inches(12.2), Inches(1.85), "Verified Qiskit 2.6.2 Metrics", [
        f"• Degree d = 15:  Fidelity = {qd['runs']['deg15']['fidelity']:.6f}   |   L2 Error = {qd['runs']['deg15']['l2_error']:.5f}   |   Success Prob = {qd['runs']['deg15']['postselect_prob']*100:.2f}%",
        f"• Degree d = 25:  Fidelity = {qd['runs']['deg25']['fidelity']:.6f}   |   L2 Error = {qd['runs']['deg25']['l2_error']:.5f}   |   Success Prob = {qd['runs']['deg25']['postselect_prob']*100:.2f}%"
    ], font_size=14, title_color=ACCENT_TEAL)
    add_footer(s10, 10, TOTAL)

    # Slide 11: Hybrid Proposal & Constraints
    s11 = prs.slides.add_slide(blank)
    set_dark_bg(s11)
    add_header(s11, "10. Proposal: Low-Precision Hybrid QSVT + Classical Post-Processing",
               "Using noisy/approximate QSVT states when target outputs are structured")
    add_card(s11, Inches(0.6), Inches(1.45), Inches(12.1), Inches(1.35), "Core Idea", [
        "• Solve sparse, well-conditioned linear systems too large to store classically using low-precision QSVT.",
        "• Offload refinement and readout to classical post-processing; measure how much noise the classical stage absorbs."
    ], font_size=15, title_color=ACCENT_TEAL)
    add_card(s11, Inches(0.6), Inches(3.05), Inches(5.9), Inches(3.75), "Output & Cost Constraints", [
        "• Output is a quantum state |x⟩, not a vector.",
        "• Full tomography needs ~N/ε² samples → target scalars ⟨x|M|x⟩, sparse, or compressible outputs.",
        "• Cost drivers are κ, block-encoding normalization α, and readout — not sparsity alone."
    ], font_size=14, title_color=ACCENT_CYAN)
    add_card(s11, Inches(6.8), Inches(3.05), Inches(5.9), Inches(3.75), "Noise & Error-Correction Framing", [
        "• Hardware noise yields a mixed state ρ, not 'a nearby vector' — classical post-processing must model ρ.",
        "• Error mitigation is already classical post-processing.",
        "• QEC protects qubits/gates, not amplitudes (non-uniform gate-precision budgeting is separate)."
    ], font_size=14, title_color=ACCENT_AMBER)
    add_footer(s11, 11, TOTAL)

    # Slide 12: Hybrid Noise Numerics
    s12 = prs.slides.add_slide(blank)
    set_dark_bg(s12)
    add_header(s12, "10b. Noise Absorption: Depolarizing Channels & Qiskit Aer",
               "Scalar functional post-processing vs. full-vector readout under mixed-state noise")
    safe_add_picture(s12, "figures/fig5_hybrid_noise_absorption.png", Inches(0.7), Inches(1.55), width=Inches(11.9))
    add_footer(s12, 12, TOTAL)

    # Slide 13: App 1 - EM Scattering
    s13 = prs.slides.add_slide(blank)
    set_dark_bg(s13)
    add_header(s13, "11. Candidate Application 1: Electromagnetic Scattering",
               "FEM discretization + scalar radar cross section + quantum preconditioning")
    safe_add_picture(s13, "figures/paper_em_scattering.png", Inches(1.45), Inches(1.45), width=Inches(10.4))
    add_card(s13, Inches(1.45), Inches(5.55), Inches(10.4), Inches(1.35), None, [
        "• Clader, Jacobs, Sprouse (2013): scalar RCS readout + preconditioner; Scherer et al. (2015): ~10⁸ qubits & ~10²⁹ depth with explicit oracles at N = 3.32 × 10⁸."
    ], font_size=13.5)
    add_footer(s13, 13, TOTAL)

    # Slide 14: App 2 - Green's Functions
    s14 = prs.slides.add_slide(blank)
    set_dark_bg(s14)
    add_header(s14, "12. Candidate Application 2: Green's Functions & Linear Response",
               "Solving (H − E₀ − ω − iη)x = b for scalar spectral observables")
    safe_add_picture(s14, "figures/paper_greens_func.png", Inches(1.45), Inches(1.45), width=Inches(10.4))
    add_card(s14, Inches(1.45), Inches(5.55), Inches(10.4), Inches(1.35), None, [
        "• Tong, An, Wiebe, Lin (2021): H block-encoded naturally; unpreconditioned κ ~ ||H||/η (fast inversion removes ||A||); ground-state preparation remains hard."
    ], font_size=13.5)
    add_footer(s14, 14, TOTAL)

    # Slide 15: App 3 - Inexact Newton Steps
    s15 = prs.slides.add_slide(blank)
    set_dark_bg(s15)
    add_header(s15, "13. Candidate Application 3: Inexact Newton Steps in QIPMs",
               "Quantum Interior Point Methods for LPs and SDPs (Kerenidis & Prakash)")
    safe_add_picture(s15, "figures/paper_qipm.png", Inches(1.45), Inches(1.45), width=Inches(10.4))
    add_card(s15, Inches(1.45), Inches(5.55), Inches(10.4), Inches(1.35), None, [
        "• Best match for noisy/inexact steps, but full Newton-vector tomography limits speedup to polynomial & requires inexact-feasible IPM convergence."
    ], font_size=13.5)
    add_footer(s15, 15, TOTAL)

    # Slide 16: Thank You & References
    s16 = prs.slides.add_slide(blank)
    set_dark_bg(s16)
    tb_ty = s16.shapes.add_textbox(Inches(0.6), Inches(0.55), Inches(12.1), Inches(1.3))
    tf_ty = tb_ty.text_frame
    p_ty = tf_ty.paragraphs[0]
    p_ty.text = "Thank You"
    p_ty.alignment = PP_ALIGN.CENTER
    p_ty.font.size = Pt(54)
    p_ty.font.bold = True
    p_ty.font.color.rgb = TEXT_MAIN

    add_card(s16, Inches(0.8), Inches(2.15), Inches(11.7), Inches(4.75), "References", [
        "1. A. W. Harrow, A. Hassidim, and S. Lloyd, \"Quantum algorithm for solving linear systems of equations,\" Phys. Rev. Lett. 103, 150502 (2009), arXiv:0811.3171.",
        "2. A.-I. Lefterovici, M. Perk, D. Ramacciotti, A. F. Rotundo, S. E. Skelton, and M. Steinbach, \"Beyond asymptotic scaling: Comparing functional quantum linear solvers,\" IEEE Trans. Quantum Eng. (2025), arXiv:2503.21420.",
        "3. B. D. Clader, B. C. Jacobs, and C. R. Sprouse, \"Preconditioned quantum linear system algorithm,\" Phys. Rev. Lett. 110, 250504 (2013), arXiv:1301.2340; A. Scherer et al., arXiv:1505.06552.",
        "4. Y. Tong, D. An, N. Wiebe, and L. Lin, \"Fast inversion, preconditioned quantum linear system solvers, and fast evaluation of matrix functions,\" Phys. Rev. A 104, 032422 (2021), arXiv:2008.13295.",
        "5. I. Kerenidis and A. Prakash, \"A Quantum Interior Point Method for LPs and SDPs,\" ACM Trans. Quantum Comput. (2020), arXiv:1808.09266.",
        "6. A. Gilyén, Y. Su, G. H. Low, and N. Wiebe, \"Quantum singular value transformation and beyond,\" STOC (2019), arXiv:1806.01838.",
        "7. Google Gemini (AI research & computational verification assistant)."
    ], font_size=12.5, title_color=ACCENT_CYAN)
    add_footer(s16, 16, TOTAL)

    prs.save("presentation.pptx")
    print("[+] Saved presentation.pptx (16 slides).")


if __name__ == "__main__":
    main()
