"""
build_presentation.py - Builds presentation.pptx (13 slides) with:
  - Real Tectonic-rendered LaTeX equations & 2D matrices (no single-line matrices)
  - Exchanged Slide 6 (Qiskit Circuit) & Slide 7 (QSVT Intent & Inversion)
  - Slide 8: HHL (arXiv:0811.3171) immediately after
  - Slide 9: Asymptotic Complexity Comparison + Beyond Asymptotic Scaling (arXiv:2503.21420)
  - Slide 10: 8-Variable Qiskit Demo
  - Slide 11: Hybrid Proposal (Slide 10b removed)
  - Slide 12: All 3 candidate application papers (1 top-centered, 2 bottom-aligned)
  - Slide 13: Thank You + References (5 papers + Gemini)
"""

import os
import json
from PIL import Image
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


def set_dark_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK


def add_header(slide, title_text, subtitle_text=None):
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.24), Inches(12.1), Inches(0.88))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = TEXT_MAIN
    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.size = Pt(12.5)
        p2.font.color.rgb = ACCENT_CYAN
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.14), Inches(12.1), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER_DARK
    line.line.fill.background()


def add_card(slide, left, top, width, height, title=None, lines=None, font_size=14, title_color=ACCENT_CYAN):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_DARK
    card.line.color.rgb = BORDER_DARK
    card.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(left + Inches(0.22), top + Inches(0.16), width - Inches(0.44), height - Inches(0.32))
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
    return card


def safe_add_picture(slide, img_path, left, top, width=None, height=None):
    if os.path.exists(img_path):
        return slide.shapes.add_picture(img_path, left, top, width=width, height=height)
    return None


def fit_picture_in_box(slide, img_path, left, top, width, height, pad=Inches(0.12)):
    """Scales and centers an image strictly inside (left, top, width, height) preserving aspect ratio."""
    if not os.path.exists(img_path):
        return None
    with Image.open(img_path) as im:
        iw, ih = im.size
    max_w = max(Inches(0.5), width - 2 * pad)
    max_h = max(Inches(0.5), height - 2 * pad)
    scale = min(max_w / iw, max_h / ih)
    draw_w = int(iw * scale)
    draw_h = int(ih * scale)
    x = int(left + (width - draw_w) / 2)
    y = int(top + (height - draw_h) / 2)
    return slide.shapes.add_picture(img_path, x, y, width=draw_w, height=draw_h)


def add_footer(slide, num, total=14):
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
    TOTAL = 14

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
    pt.text = "From SVD & Schmidt Decomposition to QSVT Quantum Linear Solvers"
    pt.font.size = Pt(38)
    pt.font.bold = True
    pt.font.color.rgb = TEXT_MAIN
    pt2 = tf_t.add_paragraph()
    pt2.text = "Entanglement Spectra, Quantum Matrix Inversion, and Hybrid Post-Processing"
    pt2.font.size = Pt(18)
    pt2.font.color.rgb = ACCENT_TEAL

    add_card(s1, Inches(0.8), Inches(5.05), Inches(11.7), Inches(1.55), None, [
        "Presented by:  Omm Biswal   |   3rd Year Int. MSc (SPS)   |   Roll No: 2411122",
        "Presented to:  Prof. Subhasish Basak"
    ], font_size=16)
    add_footer(s1, 1, TOTAL)

    # Slide 2: Singular Value Decomposition (LaTeX + 2D Matrices)
    s2 = prs.slides.add_slide(blank)
    set_dark_bg(s2)
    add_header(s2, "1. Singular Value Decomposition (SVD)",
               "Decomposing any matrix into orthogonal rotations and non-negative scaling")
    add_card(s2, Inches(0.6), Inches(1.30), Inches(12.1), Inches(2.45))
    fit_picture_in_box(s2, "figures/eq_svd_main.png", Inches(0.6), Inches(1.30), Inches(12.1), Inches(2.45))

    add_card(s2, Inches(0.6), Inches(3.92), Inches(12.1), Inches(3.02))
    fit_picture_in_box(s2, "figures/eq_svd_components.png", Inches(0.6), Inches(3.92), Inches(12.1), Inches(3.02))
    add_footer(s2, 2, TOTAL)

    # Slide 3: Schmidt Decomposition & Bell State Singular Matrix (LaTeX + 2D Matrices)
    s3 = prs.slides.add_slide(blank)
    set_dark_bg(s3)
    add_header(s3, "2. Schmidt Decomposition & Bell State Singular Matrix",
               "SVD of a bipartite pure state coefficient matrix C")
    add_card(s3, Inches(0.6), Inches(1.28), Inches(12.1), Inches(2.35))
    fit_picture_in_box(s3, "figures/eq_schmidt_general.png", Inches(0.6), Inches(1.28), Inches(12.1), Inches(2.35))

    add_card(s3, Inches(0.6), Inches(3.80), Inches(5.9), Inches(3.15))
    fit_picture_in_box(s3, "figures/eq_bell_matrix.png", Inches(0.6), Inches(3.80), Inches(5.9), Inches(3.15))

    add_card(s3, Inches(6.83), Inches(3.80), Inches(5.87), Inches(3.15))
    fit_picture_in_box(s3, "figures/eq_product_matrix.png", Inches(6.83), Inches(3.80), Inches(5.87), Inches(3.15))
    add_footer(s3, 3, TOTAL)

    # Slide 4: 2-Qubit Entanglement Entropy Calculation (Bell vs Separable)
    s4_calc = prs.slides.add_slide(blank)
    set_dark_bg(s4_calc)
    add_header(s4_calc, "2b. Computing Entanglement Entropy from Schmidt Coefficients",
               "2-qubit calculation: why Schmidt decomposition directly quantifies entanglement")
    add_card(s4_calc, Inches(0.6), Inches(1.40), Inches(5.9), Inches(5.40))
    fit_picture_in_box(s4_calc, "figures/eq_calc_bell.png", Inches(0.6), Inches(1.40), Inches(5.9), Inches(5.40))

    add_card(s4_calc, Inches(6.83), Inches(1.40), Inches(5.9), Inches(5.40))
    fit_picture_in_box(s4_calc, "figures/eq_calc_sep.png", Inches(6.83), Inches(1.40), Inches(5.9), Inches(5.40))
    add_footer(s4_calc, 4, TOTAL)

    # Slide 5: n=16 TFIM Entanglement Spectrum
    s4 = prs.slides.add_slide(blank)
    set_dark_bg(s4)
    add_header(s4, "3. Application: n = 16 Transverse-Field Ising Model (TFIM)",
               "Exact diagonalization (dim = 65,536), 8 | 8 bipartition (256 × 256 SVD), critical point g = 1")
    safe_add_picture(s4, "figures/fig1_tfim_entropy_and_spectrum.png", Inches(0.7), Inches(1.45), width=Inches(11.9))
    add_footer(s4, 5, TOTAL)

    # Slide 6: Truncation vs Bond Dimension chi
    s5 = prs.slides.add_slide(blank)
    set_dark_bg(s5)
    add_header(s5, "4. Schmidt Truncation (Bond Dimension χ) Across g = 1",
               "Truncated entropy & variational energy error vs. χ (n = 16 TFIM)")
    fit_picture_in_box(s5, "figures/fig2_tfim_truncation_chi.png", Inches(0.6), Inches(1.26), Inches(12.1), Inches(4.55), pad=Inches(0.04))
    add_card(s5, Inches(0.6), Inches(5.88), Inches(12.1), Inches(1.16), None, [
        "• χ = 4 / 256 modes:  ΔE = 3.86×10⁻⁷ (g=0.5),  3.26×10⁻⁷ (g=1.5),  and 2.17×10⁻⁵ with 99.9995% fidelity at criticality (g=1.0).",
        "• Takeaway: Out of 65,536 amplitudes (256 Schmidt modes), just χ = 4 modes recover 99.9995% of the critical ground state."
    ], font_size=12.5)
    add_footer(s5, 6, TOTAL)

    # Slide 7: QSVT Quantum Circuit Architecture (EXCHANGED to come before QSVT Math!)
    s6 = prs.slides.add_slide(blank)
    set_dark_bg(s6)
    add_header(s6, "5. QSVT Quantum Circuit Architecture (Qiskit — 8-Variable System)",
               "Exact 6-qubit Qiskit circuit for our 8-equation system: LCU block encoding U_A + alternating phase rotations")
    add_card(s6, Inches(0.6), Inches(1.26), Inches(12.1), Inches(2.74),
             "Block Encoding U_A of the 8×8 Matrix A_raw (2 LCU Ancillas + 3 System Qubits)", None, font_size=12, title_color=ACCENT_TEAL)
    fit_picture_in_box(s6, "figures/fig_qiskit_block_encoding.png", Inches(0.6), Inches(1.66), Inches(12.1), Inches(2.30), pad=Inches(0.06))

    add_card(s6, Inches(0.6), Inches(4.10), Inches(12.1), Inches(2.90),
             "6-Qubit QSVT Circuit for the 8-Equation System (Prep_b + Alternating Π_φ & U_A; first 3 of 15 layers shown)", None, font_size=12, title_color=ACCENT_CYAN)
    fit_picture_in_box(s6, "figures/fig_qiskit_qsvt_unit.png", Inches(0.6), Inches(4.50), Inches(12.1), Inches(2.45), pad=Inches(0.06))
    add_footer(s6, 7, TOTAL)

    # Slide 8: QSVT Intent & Matrix Inversion (EXCHANGED)
    s7 = prs.slides.add_slide(blank)
    set_dark_bg(s7)
    add_header(s7, "6. QSVT: Intent & Matrix Inversion via Singular Values",
               "Supplying a block encoding U_A and phase angles Φ (not singular values) to approximate A⁻¹")
    add_card(s7, Inches(0.6), Inches(1.40), Inches(5.95), Inches(5.35))
    fit_picture_in_box(s7, "figures/eq_qsvt_intent.png", Inches(0.6), Inches(1.40), Inches(5.95), Inches(5.35))
    fit_picture_in_box(s7, "figures/fig3_qsvt_poly_inversion.png", Inches(6.70), Inches(1.40), Inches(6.05), Inches(5.35), pad=Inches(0.04))
    add_footer(s7, 8, TOTAL)

    # Slide 9: HHL Paper (IMMEDIATELY AFTER!)
    s8 = prs.slides.add_slide(blank)
    set_dark_bg(s8)
    add_header(s8, "7. Connection to HHL (Harrow, Hassidim, Lloyd, 2009)",
               "QSVT performs the same linear-system task without Quantum Phase Estimation")
    safe_add_picture(s8, "figures/paper_hhl.png", Inches(1.35), Inches(1.45), width=Inches(10.6))
    add_card(s8, Inches(1.35), Inches(5.60), Inches(10.6), Inches(1.25), None, [
        "• HHL uses QPE + controlled rotation; QSVT replaces both with block encoding + phase angles."
    ], font_size=14.5)
    add_footer(s8, 9, TOTAL)

    # Slide 10: Asymptotic Complexity Comparison + Beyond Asymptotic Scaling Paper underneath
    s9 = prs.slides.add_slide(blank)
    set_dark_bg(s9)
    add_header(s9, "8. Asymptotic Complexity Comparison",
               "Stated query/time complexities and empirical benchmarking (arXiv:2503.21420)")
    add_card(s9, Inches(0.9), Inches(1.28), Inches(11.5), Inches(2.55))
    safe_add_picture(s9, "figures/eq_complexity_table.png", Inches(1.25), Inches(1.38), width=Inches(10.8))
    safe_add_picture(s9, "figures/paper_qls_comp.png", Inches(2.55), Inches(3.98), width=Inches(8.2))
    add_footer(s9, 10, TOTAL)

    # Slide 11: Concrete 8-Variable Qiskit Demo + 8 Equations Box (Success Prob removed)
    s10 = prs.slides.add_slide(blank)
    set_dark_bg(s10)
    add_header(s10, "9. Concrete 8-Variable (3-Qubit) QSVT Demo in Qiskit",
               f"6-Qubit Circuit (κ = {qd['kappa']:.3f})  |  Fidelity = {qd['runs']['deg15']['fidelity']:.6f} (d=15), {qd['runs']['deg25']['fidelity']:.6f} (d=25)")

    add_card(s10, Inches(0.45), Inches(1.30), Inches(4.25), Inches(3.85), "The 8 Linear Equations (Ax = b)", [
        "0.70 x₀ + 0.15 x₁ + 0.05 x₂ = 0.673",
        "0.15 x₀ + 0.70 x₁ + 0.05 x₃ = 0.247",
        "0.05 x₀ + 0.50 x₂ + 0.15 x₃ = 0.187",
        "0.05 x₁ + 0.15 x₂ + 0.50 x₃ = 0.119",
        "0.70 x₄ + 0.15 x₅ − 0.05 x₆ = 0.246",
        "0.15 x₄ + 0.70 x₅ − 0.05 x₇ = 0.090",
        "−0.05 x₄ + 0.50 x₆ + 0.15 x₇ = 0.512",
        "−0.05 x₅ + 0.15 x₆ + 0.50 x₇ = 0.325"
    ], font_size=11.5, title_color=ACCENT_TEAL)

    fit_picture_in_box(s10, "figures/fig4_qsvt_8var_solution.png", Inches(4.80), Inches(1.28), Inches(4.85), Inches(3.88), pad=Inches(0.03))
    fit_picture_in_box(s10, "figures/anim_qsvt_evolution.gif", Inches(9.72), Inches(1.28), Inches(3.25), Inches(3.88), pad=Inches(0.03))
    add_card(s10, Inches(0.45), Inches(5.30), Inches(12.43), Inches(1.55), None, [
        f"• Degree d = 15:  Fidelity = {qd['runs']['deg15']['fidelity']:.6f}   |   L2 Error = {qd['runs']['deg15']['l2_error']:.5f}",
        f"• Degree d = 25:  Fidelity = {qd['runs']['deg25']['fidelity']:.6f}   |   L2 Error = {qd['runs']['deg25']['l2_error']:.5f}"
    ], font_size=14)
    add_footer(s10, 11, TOTAL)

    # Slide 12: Hybrid Proposal
    s11 = prs.slides.add_slide(blank)
    set_dark_bg(s11)
    add_header(s11, "10. Proposal: Low-Precision Hybrid QSVT + Classical Post-Processing",
               "Pairing noisy/approximate QSVT states with classical recovery for structured outputs")
    add_card(s11, Inches(0.6), Inches(1.42), Inches(12.1), Inches(1.38), "Core Idea", [
        "• Use low-precision QSVT on a large, sparse, well-conditioned system; recover a usable answer classically.",
        "• Question: How much quantum noise can the classical post-processing stage absorb?"
    ], font_size=15, title_color=ACCENT_TEAL)
    add_card(s11, Inches(0.6), Inches(3.05), Inches(5.9), Inches(3.75), "Output & Cost Constraints", [
        "• Output is a quantum state |x⟩, not a vector.",
        "• Full tomography costs ~N/ε² samples → target scalars ⟨x|M|x⟩, sparse, or compressible outputs.",
        "• Cost drivers: condition number κ, block-encoding cost α, and readout — not sparsity alone."
    ], font_size=14, title_color=ACCENT_CYAN)
    add_card(s11, Inches(6.8), Inches(3.05), Inches(5.9), Inches(3.75), "Noise & Error-Correction Framing", [
        "• Hardware noise yields a mixed state ρ, not 'a nearby vector' — post-processing must model ρ.",
        "• Error mitigation is already a form of classical post-processing.",
        "• QEC protects qubits and gates, not individual amplitudes."
    ], font_size=14, title_color=ACCENT_CYAN)
    add_footer(s11, 12, TOTAL)

    # Slide 13: All 3 Candidate Applications (1 top centered, 2 bottom aligned justified)
    s12 = prs.slides.add_slide(blank)
    set_dark_bg(s12)
    add_header(s12, "11. Candidate Applications",
               "EM Scattering (Clader et al.), Green's Functions (Tong et al.), & Inexact Newton QIPMs (Kerenidis & Prakash)")
    safe_add_picture(s12, "figures/paper_em_scattering.png", Inches(3.85), Inches(1.26), width=Inches(5.6))
    safe_add_picture(s12, "figures/paper_greens_func.png", Inches(0.65), Inches(4.18), width=Inches(5.8))
    safe_add_picture(s12, "figures/paper_qipm.png", Inches(6.88), Inches(4.18), width=Inches(5.8))
    add_footer(s12, 13, TOTAL)

    # Slide 14: Thank You & References
    s13 = prs.slides.add_slide(blank)
    set_dark_bg(s13)
    tb_ty = s13.shapes.add_textbox(Inches(0.6), Inches(0.55), Inches(12.1), Inches(1.25))
    tf_ty = tb_ty.text_frame
    p_ty = tf_ty.paragraphs[0]
    p_ty.text = "Thank You"
    p_ty.alignment = PP_ALIGN.CENTER
    p_ty.font.size = Pt(54)
    p_ty.font.bold = True
    p_ty.font.color.rgb = TEXT_MAIN

    add_card(s13, Inches(0.8), Inches(2.10), Inches(11.7), Inches(4.80), "References", [
        "1. A. W. Harrow, A. Hassidim, and S. Lloyd, \"Quantum algorithm for solving linear systems of equations,\" Phys. Rev. Lett. 103, 150502 (2009), arXiv:0811.3171.",
        "2. A.-I. Lefterovici, M. Perk, D. Ramacciotti, A. F. Rotundo, S. E. Skelton, and M. Steinbach, \"Beyond asymptotic scaling: Comparing functional quantum linear solvers,\" IEEE Trans. Quantum Eng. (2025), arXiv:2503.21420.",
        "3. B. D. Clader, B. C. Jacobs, and C. R. Sprouse, \"Preconditioned quantum linear system algorithm,\" Phys. Rev. Lett. 110, 250504 (2013), arXiv:1301.2340; A. Scherer et al., arXiv:1505.06552.",
        "4. Y. Tong, D. An, N. Wiebe, and L. Lin, \"Fast inversion, preconditioned quantum linear system solvers, and fast evaluation of matrix functions,\" Phys. Rev. A 104, 032422 (2021), arXiv:2008.13295.",
        "5. I. Kerenidis and A. Prakash, \"A Quantum Interior Point Method for LPs and SDPs,\" ACM Trans. Quantum Comput. (2020), arXiv:1808.09266.",
        "6. A. Gilyén, Y. Su, G. H. Low, and N. Wiebe, \"Quantum singular value transformation and beyond,\" STOC (2019), arXiv:1806.01838.",
        "7. Google Gemini (AI research & computational verification assistant)."
    ], font_size=12.5, title_color=ACCENT_CYAN)
    add_footer(s13, 14, TOTAL)

    prs.save("presentation.pptx")
    print("[+] Saved presentation.pptx (14 slides).")


if __name__ == "__main__":
    main()
