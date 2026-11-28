"""
06_plot_and_assets.py - Generates all publication-grade plots, verbatim arXiv
paper-abstract cards, and the QSVT state-evolution animation GIF.
"""

import os
import json
import textwrap
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image

os.makedirs("figures", exist_ok=True)

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 11,
    'axes.labelsize': 11.5,
    'axes.titlesize': 12.5,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'legend.fontsize': 9.5,
    'lines.linewidth': 2.0,
    'axes.grid': True,
    'grid.alpha': 0.3,
    'grid.linestyle': '--'
})


def plot_fig1_tfim():
    with open("data/tfim_n16_schmidt.json") as f:
        d = json.load(f)

    gs = [r["g"] for r in d["g_sweep"]]
    s_sym = [r["entropy_bits"] for r in d["g_sweep"]]
    s_sb = [r["entropy_sb_bits"] for r in d["g_sweep"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=260)

    ax1.plot(gs, s_sym, 'o-', color='#0284c7', label=r"$Z_2$-Symmetric Ground State ($h_z=0$)")
    ax1.plot(gs, s_sb, 's--', color='#ef4444', label=r"Symmetry-Broken ($h_z=10^{-3}$)")
    ax1.axvline(1.0, color='#334155', linestyle='-.', linewidth=1.4, label=r"Critical Point $g_c = 1.0$")
    ax1.axhline(1.0, color='#06d6a0', linestyle=':', linewidth=1.3, label=r"Bell / Cat Limit ($1$ bit)")
    ax1.set_xlabel(r"Transverse Field $g$")
    ax1.set_ylabel(r"Von Neumann Entropy $S_{\mathrm{vN}}$ (bits)")
    ax1.set_title(r"(a) $n=16$ TFIM Half-Chain Entropy ($8 \mid 8$ Cut)", fontweight='bold')
    ax1.legend(loc='upper right', fontsize=8.8, framealpha=0.92)

    colors = {'0.4': '#06d6a0', '1.0': '#ef4444', '1.6': '#8b5cf6'}
    labels = {'0.4': '$g = 0.4$ (Ordered)', '1.0': '$g = 1.0$ (Critical)', '1.6': '$g = 1.6$ (Paramagnetic)'}
    for gk in ['0.4', '1.0', '1.6']:
        spec = np.array(d["entanglement_spectra_top40"][gk])
        ks = np.arange(1, len(spec) + 1)
        ax2.semilogy(ks, np.maximum(spec, 1e-16), 'o-', markersize=3.8, color=colors[gk], label=labels[gk])

    ax2.set_xlabel(r"Schmidt Index $k$")
    ax2.set_ylabel(r"Entanglement Spectrum $\lambda_k^2$")
    ax2.set_title(r"(b) Entanglement Spectrum Decay ($\chi_{\max}=256$)", fontweight='bold')
    ax2.set_ylim(1e-15, 2.0)
    ax2.legend(loc='upper right', fontsize=9, framealpha=0.92)

    plt.tight_layout()
    plt.savefig("figures/fig1_tfim_entropy_and_spectrum.png", dpi=260)
    plt.savefig("figures/fig1_tfim_entropy_and_spectrum.pdf")
    plt.close()


def plot_fig2_truncation():
    with open("data/tfim_n16_schmidt.json") as f:
        d = json.load(f)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=260)
    styles = {
        '0.5': ('o-', '#0284c7', '$g = 0.5$ (Ordered)'),
        '1.0': ('s-', '#ef4444', '$g = 1.0$ (Critical)'),
        '1.5': ('D-', '#10b981', '$g = 1.5$ (Disordered)')
    }

    for gk, (fmt, col, lbl) in styles.items():
        rows = d["truncation"][gk]["rows"]
        chis = [r["chi"] for r in rows]
        ents = [r["entropy_bits"] for r in rows]
        dEs = [max(r["energy_error"], 1e-15) for r in rows]
        ax1.semilogx(chis, ents, fmt, color=col, label=lbl, base=2)
        ax2.loglog(chis, dEs, fmt, color=col, label=lbl, base=2)

    ax1.set_xlabel(r"Retained Schmidt Rank $\chi$")
    ax1.set_ylabel(r"Truncated Entropy $S_\chi$ (bits)")
    ax1.set_title(r"(a) Entropy Convergence vs. Bond Dimension $\chi$", fontweight='bold')
    ax1.legend(loc='lower right', framealpha=0.92)

    ax2.set_xlabel(r"Retained Schmidt Rank $\chi$")
    ax2.set_ylabel(r"Variational Energy Error $\Delta E(\chi)$")
    ax2.set_title(r"(b) Ground-State Energy Error $\langle\psi_\chi|H|\psi_\chi\rangle - E_0$", fontweight='bold')
    ax2.set_ylim(1e-15, 10.0)
    ax2.legend(loc='upper right', framealpha=0.92)

    plt.tight_layout()
    plt.savefig("figures/fig2_tfim_truncation_chi.png", dpi=260)
    plt.savefig("figures/fig2_tfim_truncation_chi.pdf")
    plt.close()


def plot_fig3_qsvt_poly():
    with open("data/qsvt_phase_angles.json") as f:
        pd = json.load(f)
    with open("data/qsvt_8var_qiskit.json") as f:
        qd = json.load(f)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=260)
    x = np.array(pd["deg15"]["x_grid"])
    p15 = np.array(pd["deg15"]["p_qsp"])
    p25 = np.array(pd["deg25"]["p_qsp"])
    s15 = pd["deg15"]["scale"]
    delta = pd["delta"]

    mask_pos = x >= delta
    mask_neg = x <= -delta
    ax1.plot(x[mask_pos], s15 / x[mask_pos], 'k--', lw=1.6, label=r"Target $s / x$ ($|x| \geq \delta$)")
    ax1.plot(x[mask_neg], s15 / x[mask_neg], 'k--', lw=1.6)
    ax1.plot(x, p15, color='#0284c7', lw=2.1, label=r"QSVT Odd Poly ($d = 15$)")
    ax1.plot(x, p25, color='#10b981', lw=1.7, ls='-.', label=r"QSVT Odd Poly ($d = 25$)")
    ax1.axvspan(-delta, delta, color='#94a3b8', alpha=0.22, label=rf"Regularized Gap ($|x| < {delta}$)")

    evals = np.unique(np.round(qd["eigenvalues_lcu"], 4))
    for i, ev in enumerate(evals):
        ax1.axvline(ev, color='#ef4444', alpha=0.55, lw=1.1,
                    label=r"$\sigma_k(A_{\mathrm{LCU}})$" if i == 0 else None)

    ax1.set_xlabel(r"Singular Value $x$")
    ax1.set_ylabel(r"Polynomial Response $P(x)$")
    ax1.set_title(r"(a) QSVT Odd-Polynomial Inversion $P(x) \approx s/x$", fontweight='bold')
    ax1.set_ylim(-0.95, 0.95)
    ax1.legend(loc='upper left', fontsize=8.5, framealpha=0.92)

    phis15 = pd["deg15"]["phis"]
    ax2.stem(range(len(phis15)), phis15, linefmt='#0284c7', markerfmt='o', basefmt='k-')
    ax2.set_xlabel(r"Phase Index $k$")
    ax2.set_ylabel(r"Phase Angle $\phi_k$ (rad)")
    ax2.set_title(r"(b) Synthesized Symmetric QSP Phases ($d = 15$)", fontweight='bold')

    plt.tight_layout()
    plt.savefig("figures/fig3_qsvt_poly_inversion.png", dpi=260)
    plt.savefig("figures/fig3_qsvt_poly_inversion.pdf")
    plt.close()


def plot_fig4_qsvt_demo():
    with open("data/qsvt_8var_qiskit.json") as f:
        qd = json.load(f)

    x_ex = np.array(qd["x_exact_normalized"])
    x_q15 = np.array(qd["runs"]["deg15"]["x_qsvt_aligned"])
    fid15 = qd["runs"]["deg15"]["fidelity"]
    fid25 = qd["runs"]["deg25"]["fidelity"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=260)
    idx = np.arange(8)
    w = 0.36
    ax1.bar(idx - w / 2, x_ex, width=w, color='#334155', label="Exact Classical $A^{-1}b / \\|A^{-1}b\\|$")
    ax1.bar(idx + w / 2, x_q15, width=w, color='#0284c7', label=f"Qiskit QSVT ($d=15$, $F={fid15:.6f}$)")
    ax1.set_xticks(idx)
    ax1.set_xticklabels([f"$|{i:03b}\\rangle$" for i in range(8)], fontsize=9.5)
    ax1.set_xlabel("Basis State (8 Variables / 3 Qubits)")
    ax1.set_ylabel("Normalized Amplitude")
    ax1.set_title(f"(a) 8-Variable Solution Vector ($d=25$: $F={fid25:.6f}$)", fontweight='bold')
    ax1.legend(loc='upper right', fontsize=8.8, framealpha=0.92)

    trace = qd["runs"]["deg15"]["layer_trace"]
    steps = [t["step"] for t in trace]
    fids = [t["fidelity"] for t in trace]
    psucc = [t["p_succ"] * 100 for t in trace]
    ax2.plot(steps, fids, 'o-', color='#10b981', label=r"State Fidelity $|\langle x_{\mathrm{exact}}|x_k\rangle|^2$")
    ax2.set_xlabel(r"QSVT Layer $k$")
    ax2.set_ylabel(r"State Fidelity", color='#10b981')
    ax2.set_ylim(0.5, 1.03)
    ax2_r = ax2.twinx()
    ax2_r.plot(steps, psucc, 's--', color='#f97316', label=r"Post-Selection Prob (%)")
    ax2_r.set_ylabel(r"Success Probability (%)", color='#f97316')
    ax2_r.grid(False)
    ax2.set_title(r"(b) Fidelity Convergence Across QSVT Layers", fontweight='bold')

    plt.tight_layout()
    plt.savefig("figures/fig4_qsvt_8var_solution.png", dpi=260)
    plt.savefig("figures/fig4_qsvt_8var_solution.pdf")
    plt.close()


def plot_fig5_hybrid():
    with open("data/hybrid_noise_study.json") as f:
        hd = json.load(f)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=260)
    lams = [r["lambda"] * 100 for r in hd["noise_sweep"]]
    raw_rmse = [r["raw_scalar_rmse"] for r in hd["noise_sweep"]]
    mit_rmse = [r["mitigated_scalar_rmse"] for r in hd["noise_sweep"]]
    vec_l2 = [r["mitigated_prob_amp_l2"] for r in hd["noise_sweep"]]

    ax1.plot(lams, raw_rmse, 'o--', color='#ef4444', label=r"Unmitigated Scalar $\langle M \rangle$ RMSE")
    ax1.plot(lams, mit_rmse, 's-', color='#10b981', label=r"Mitigated Scalar Post-Processing RMSE")
    ax1.plot(lams, vec_l2, 'D:', color='#0284c7', label=r"Mitigated Full-Vector $|x|$ $L_2$ Error")
    ax1.set_xlabel(r"Depolarizing Noise Mixing $\lambda$ (%)")
    ax1.set_ylabel(r"Estimation Error ($N_{\mathrm{shots}} = 4000$)")
    ax1.set_title(r"(a) Noise Absorption: Scalar Readout vs. Full Vector", fontweight='bold')
    ax1.legend(loc='upper left', fontsize=8.8, framealpha=0.92)

    aer = hd["aer_noisy_d7"]
    p2s = [r["p_2q_depol"] * 100 for r in aer]
    fids = [r["fidelity"] for r in aer]
    purs = [r["purity"] for r in aer]
    ax2.plot(p2s, fids, 'o-', color='#0284c7', label=r"Post-Selected Fidelity $\langle x|\rho|x\rangle$")
    ax2.plot(p2s, purs, 's--', color='#8b5cf6', label=r"State Purity $\mathrm{Tr}(\rho^2)$")
    ax2.set_xlabel(r"2-Qubit Gate Depolarizing Error $p_{2q}$ (%)")
    ax2.set_ylabel(r"Fidelity / Purity")
    ax2.set_title(r"(b) Qiskit Aer Gate-Noise Mixed-State Decay ($d=7$)", fontweight='bold')
    ax2.set_ylim(0.55, 1.03)
    ax2.legend(loc='lower left', fontsize=9, framealpha=0.92)

    plt.tight_layout()
    plt.savefig("figures/fig5_hybrid_noise_absorption.png", dpi=260)
    plt.savefig("figures/fig5_hybrid_noise_absorption.pdf")
    plt.close()


def render_paper_card(out_path, arxiv_id, venue, title, authors, abstract_excerpt, takeaway):
    """Creates a clean screenshot-style paper card showing title, authors, and abstract."""
    fig, ax = plt.subplots(figsize=(9.2, 4.4), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')

    # Paper white card with arXiv red/slate accent bar
    card = patches.FancyBboxPatch((0.15, 0.15), 9.7, 4.7, boxstyle="round,pad=0.08",
                                  facecolor='#ffffff', edgecolor='#cbd5e1', linewidth=1.8)
    ax.add_patch(card)
    header_bar = patches.Rectangle((0.15, 4.35), 9.7, 0.5, facecolor='#b31b1b', edgecolor='none')
    ax.add_patch(header_bar)

    ax.text(0.38, 4.60, f"arXiv:{arxiv_id}   |   {venue}", color='white', fontsize=10.5,
            fontweight='bold', va='center')

    title_wrapped = textwrap.fill(title, width=72)
    ax.text(0.38, 3.85, title_wrapped, color='#0f172a', fontsize=12.5, fontweight='bold', va='top')

    authors_wrapped = textwrap.fill(authors, width=88)
    ax.text(0.38, 3.12, authors_wrapped, color='#334155', fontsize=9.8, style='italic', va='top')

    ax.plot([0.38, 9.6], [2.70, 2.70], color='#e2e8f0', lw=1.2)
    ax.text(0.38, 2.55, "Abstract:", color='#0f172a', fontsize=9.5, fontweight='bold', va='top')

    abs_wrapped = textwrap.fill(abstract_excerpt, width=96)
    ax.text(0.38, 2.28, abs_wrapped, color='#1e293b', fontsize=8.8, va='top', linespacing=1.32)

    if takeaway:
        note_box = patches.FancyBboxPatch((0.35, 0.30), 9.3, 0.58, boxstyle="round,pad=0.05",
                                          facecolor='#f1f5f9', edgecolor='#0284c7', linewidth=1.1)
        ax.add_patch(note_box)
        ax.text(0.50, 0.59, takeaway, color='#0369a1', fontsize=8.8, fontweight='bold', va='center')

    plt.tight_layout(pad=0.1)
    plt.savefig(out_path, dpi=220, facecolor='#0f172a')
    plt.close()


def build_paper_cards():
    with open("notes/arxiv_metadata.json") as f:
        meta = json.load(f)

    def clean_abs(s, max_chars=660):
        s = s.replace("&#39;", "'").replace("&#34;", '"')
        if len(s) > max_chars:
            s = s[:max_chars].rsplit(" ", 1)[0] + " ..."
        return s

    render_paper_card(
        "figures/paper_hhl.png", "0811.3171", "Phys. Rev. Lett. 103, 150502 (2009)",
        meta["0811.3171"]["title"], meta["0811.3171"]["authors"],
        clean_abs(meta["0811.3171"]["abstract"], 680),
        "Relevance: Original QLS algorithm using QPE + controlled rotation; outputs |x> for <x|M|x>."
    )
    render_paper_card(
        "figures/paper_qls_comp.png", "2503.21420", "IEEE Trans. Quantum Eng. (2025)",
        meta["2503.21420"]["title"], meta["2503.21420"]["authors"],
        clean_abs(meta["2503.21420"]["abstract"], 660),
        "Key Finding: Across random, MIPLIB, & Poisson instances, HHL underperforms while QSVT performs best."
    )
    render_paper_card(
        "figures/paper_em_scattering.png", "1301.2340", "Phys. Rev. Lett. 110, 250504 (2013) + Scherer et al. (1505.06552)",
        meta["1301.2340"]["title"], meta["1301.2340"]["authors"],
        clean_abs(meta["1301.2340"]["abstract"], 520),
        "Scherer et al. (1505.06552): N=3.32e8 FEM target requires ~10^8 qubits & ~10^29 depth with oracles."
    )
    render_paper_card(
        "figures/paper_greens_func.png", "2008.13295", "Phys. Rev. A 104, 032422 (2021)",
        meta["2008.13295"]["title"], meta["2008.13295"]["authors"],
        clean_abs(meta["2008.13295"]["abstract"], 530),
        "Caveat: Unpreconditioned kappa ~ ||H||/eta (not just 1/eta); fast inversion preconditions H = A + B."
    )
    render_paper_card(
        "figures/paper_qipm.png", "1808.09266", "arXiv:1808.09266 / ACM TQC (2020)",
        meta["1808.09266"]["title"], meta["1808.09266"]["authors"],
        clean_abs(meta["1808.09266"]["abstract"], 520),
        "Caveat: Full Newton-vector tomography limits speedup to polynomial; inexact steps need robust IPMs."
    )


def create_qsvt_evolution_gif():
    with open("data/qsvt_8var_qiskit.json") as f:
        qd = json.load(f)

    x_ex = np.array(qd["x_exact_normalized"])
    trace = qd["runs"]["deg15"]["layer_trace"]
    idx = np.arange(8)
    w = 0.36
    frames = []

    for t in trace:
        fig, ax = plt.subplots(figsize=(6.8, 4.2), dpi=130)
        ax.bar(idx - w / 2, x_ex, width=w, color='#334155', label="Exact $A^{-1}b / \\|A^{-1}b\\|$")
        ax.bar(idx + w / 2, t["amplitudes"], width=w, color='#0284c7', label="QSVT State $|x_k\\rangle$")
        ax.set_xticks(idx)
        ax.set_xticklabels([f"$|{i:03b}\\rangle$" for i in range(8)], fontsize=9)
        ax.set_ylim(-0.65, 0.75)
        ax.set_ylabel("Amplitude")
        ax.set_title(f"QSVT 8-Variable State Evolution | Layer $k = {t['step']}/15$ | "
                     f"Fidelity = {t['fidelity']:.5f}", fontweight='bold', fontsize=10.5)
        ax.legend(loc='upper right', fontsize=8.5)
        plt.tight_layout()
        fig.canvas.draw()
        buf = np.asarray(fig.canvas.buffer_rgba())
        frames.append(Image.fromarray(buf[:, :, :3]))
        plt.close(fig)

    # Hold final frame briefly
    frames.extend([frames[-1]] * 6)
    frames[0].save("figures/anim_qsvt_evolution.gif", save_all=True,
                   append_images=frames[1:], duration=320, loop=0)


def main():
    plot_fig1_tfim()
    plot_fig2_truncation()
    plot_fig3_qsvt_poly()
    plot_fig4_qsvt_demo()
    plot_fig5_hybrid()
    build_paper_cards()
    create_qsvt_evolution_gif()
    print("[+] All 5 figures, 5 paper cards, and anim_qsvt_evolution.gif saved to 'figures/'.")


if __name__ == "__main__":
    main()
