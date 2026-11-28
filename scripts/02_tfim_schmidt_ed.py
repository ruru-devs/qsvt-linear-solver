"""
02_tfim_schmidt_ed.py - Exact Diagonalization of the 1D Transverse-Field Ising Model (n = 16)
H = -sum_{i=0}^{n-2} Z_i Z_{i+1} - g sum_{i=0}^{n-1} X_i (open boundary conditions).

Computes:
  1. Ground state |psi_0> across transverse fields g in [0.2, 2.0] (around critical point g = 1.0).
  2. Symmetric bipartition (8 | 8 qubits -> 256 x 256 matrix) SVD / Schmidt decomposition.
  3. Entanglement spectrum {lambda_k^2} and von Neumann entropy S_vN(g).
  4. Bond-dimension truncation (chi = 1..256) at g = 0.5, 1.0, 1.5:
     truncated state fidelity |<psi_0 | psi_chi>|^2, truncated entropy S_chi,
     and variational energy error <psi_chi | H | psi_chi> - E_0.
"""

import os
import json
import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

os.makedirs("data", exist_ok=True)


def build_tfim_sparse(n=16, g=1.0, hz=0.0):
    """
    Constructs sparse CSR Hamiltonian for 1D TFIM with open boundary conditions
    using bitwise operations on basis states 0 .. 2^n - 1 (O(n * 2^n) fast).
    Optional tiny longitudinal field hz breaks Z2 cat-state degeneracy in the ordered phase.
    """
    dim = 1 << n
    idx = np.arange(dim, dtype=np.int32)

    # Diagonal ZZ interaction: -sum_{i=0}^{n-2} Z_i Z_{i+1}
    diag = np.zeros(dim, dtype=np.float64)
    for i in range(n - 1):
        b1 = (idx >> i) & 1
        b2 = (idx >> (i + 1)) & 1
        zz = np.where(b1 == b2, 1.0, -1.0)
        diag -= zz

    if abs(hz) > 0:
        for i in range(n):
            bi = (idx >> i) & 1
            diag -= hz * np.where(bi == 0, 1.0, -1.0)

    rows = [idx]
    cols = [idx]
    vals = [diag]

    # Off-diagonal transverse field: -g sum_{i=0}^{n-1} X_i
    if abs(g) > 0:
        neg_g_vec = np.full(dim, -g, dtype=np.float64)
        for i in range(n):
            flipped = idx ^ (1 << i)
            rows.append(idx)
            cols.append(flipped)
            vals.append(neg_g_vec)

    H = sp.csr_matrix(
        (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
        shape=(dim, dim),
        dtype=np.float64
    )
    return H


def ground_state_ed(n=16, g=1.0, hz=0.0):
    H = build_tfim_sparse(n, g, hz=hz)
    evals, evecs = spla.eigsh(H, k=1, which='SA', tol=1e-10)
    E0 = float(evals[0])
    psi0 = evecs[:, 0]
    psi0 /= np.linalg.norm(psi0)
    return H, E0, psi0


def main():
    t0 = time.time()
    n = 16
    half_dim = 1 << (n // 2)  # 256

    g_sweep = [0.2, 0.4, 0.6, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4, 1.6, 1.8, 2.0]
    sweep_results = []
    spectra = {}

    print(f"[*] Running n={n} TFIM Exact Diagonalization sweep (dim={1<<n})...")
    for g in g_sweep:
        t_g = time.time()
        H, E0, psi0 = ground_state_ed(n, g, hz=0.0)
        C = psi0.reshape(half_dim, half_dim)
        U, s, Vt = np.linalg.svd(C, full_matrices=False)
        probs = s ** 2
        nz = probs[probs > 1e-15]
        S_nats = float(-np.sum(nz * np.log(nz)))
        S_bits = float(-np.sum(nz * np.log2(nz)))

        # Symmetry-broken ground state (tiny longitudinal field hz=1e-3) showing critical peak at g=1
        _, E0_sb, psi0_sb = ground_state_ed(n, g, hz=1e-3)
        C_sb = psi0_sb.reshape(half_dim, half_dim)
        _, s_sb, _ = np.linalg.svd(C_sb, full_matrices=False)
        probs_sb = s_sb ** 2
        nz_sb = probs_sb[probs_sb > 1e-15]
        S_sb_bits = float(-np.sum(nz_sb * np.log2(nz_sb)))
        S_sb_nats = float(-np.sum(nz_sb * np.log(nz_sb)))

        sweep_results.append({
            "g": g,
            "E0": E0,
            "entropy_nats": S_nats,
            "entropy_bits": S_bits,
            "entropy_sb_nats": S_sb_nats,
            "entropy_sb_bits": S_sb_bits,
            "max_schmidt_prob": float(probs[0]),
            "effective_rank_1e-6": int(np.sum(probs > 1e-6))
        })
        if g in (0.4, 1.0, 1.6):
            spectra[str(g)] = probs[:40].tolist()

        print(f"  g={g:.1f}: E0={E0:.6f}, S_sym={S_bits:.4f} bits, S_sb={S_sb_bits:.4f} bits ({time.time()-t_g:.2f}s)")

    # Truncation vs chi study at g = 0.5 (ordered), g = 1.0 (critical), g = 1.5 (disordered)
    chi_list = [1, 2, 4, 8, 16, 32, 64, 128, 256]
    trunc_results = {}

    print("\n[*] Running Schmidt truncation analysis at g = 0.5, 1.0, 1.5...")
    for g in [0.5, 1.0, 1.5]:
        H, E0, psi0 = ground_state_ed(n, g)
        C = psi0.reshape(half_dim, half_dim)
        U, s, Vt = np.linalg.svd(C, full_matrices=False)

        rows_g = []
        for chi in chi_list:
            s_trunc = s[:chi]
            norm_sq = float(np.sum(s_trunc ** 2))
            s_renorm = s_trunc / np.sqrt(norm_sq)

            # Reconstruct normalized truncated state |psi_chi>
            C_chi = (U[:, :chi] * s_renorm) @ Vt[:chi, :]
            psi_chi = C_chi.reshape(-1)
            E_chi = float(psi_chi @ (H @ psi_chi))
            dE = E_chi - E0
            rel_dE = abs(dE / E0)

            probs_chi = s_renorm ** 2
            nz = probs_chi[probs_chi > 1e-15]
            S_chi_bits = float(-np.sum(nz * np.log2(nz)))

            rows_g.append({
                "chi": chi,
                "fidelity": norm_sq,
                "infidelity": max(0.0, 1.0 - norm_sq),
                "entropy_bits": S_chi_bits,
                "energy": E_chi,
                "energy_error": dE,
                "rel_energy_error": rel_dE
            })
        trunc_results[str(g)] = {"E0": E0, "rows": rows_g}
        print(f"  g={g:.1f}: E0={E0:.6f} | chi=4 fidelity={rows_g[2]['fidelity']:.6f}, "
              f"dE={rows_g[2]['energy_error']:.2e} | chi=16 fidelity={rows_g[4]['fidelity']:.8f}")

    out = {
        "n_spins": n,
        "bipartition": [n // 2, n // 2],
        "g_sweep": sweep_results,
        "entanglement_spectra_top40": spectra,
        "truncation": trunc_results
    }
    with open("data/tfim_n16_schmidt.json", "w") as f:
        json.dump(out, f, indent=2)

    print(f"\n[+] Saved data/tfim_n16_schmidt.json in {time.time()-t0:.2f}s.")


if __name__ == "__main__":
    main()
