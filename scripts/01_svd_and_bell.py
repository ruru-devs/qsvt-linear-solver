"""
01_svd_and_bell.py - Explicit numerical verification of SVD (A = U Sigma V^dagger)
and Schmidt decomposition of the Bell state |Phi^+> = (|00> + |11>)/sqrt(2)
versus a separable product state |+0>.
"""

import os
import json
import numpy as np

os.makedirs("data", exist_ok=True)


def analyze_matrix_svd():
    # Example non-square 3x2 matrix to show full/thin U, Sigma, V^dagger explicitly
    A = np.array([
        [3.0, 1.0],
        [1.0, 3.0],
        [0.0, 0.0]
    ], dtype=np.float64)
    U, s, Vt = np.linalg.svd(A, full_matrices=True)
    Sigma = np.zeros_like(A)
    np.fill_diagonal(Sigma, s)
    recon_err = float(np.linalg.norm(A - U @ Sigma @ Vt))
    return {
        "A": A.tolist(),
        "U": np.round(U, 6).tolist(),
        "singular_values": np.round(s, 6).tolist(),
        "V_dagger": np.round(Vt, 6).tolist(),
        "reconstruction_error": recon_err
    }


def schmidt_analysis(state_vec, dA=2, dB=2):
    C = state_vec.reshape(dA, dB)
    U, s, Vt = np.linalg.svd(C, full_matrices=True)
    probs = s ** 2
    nonzero = probs[probs > 1e-14]
    S_bits = float(-np.sum(nonzero * np.log2(nonzero)))
    S_nats = float(-np.sum(nonzero * np.log(nonzero)))
    rank = int(np.sum(s > 1e-12))
    return {
        "C": np.round(C, 6).tolist(),
        "U": np.round(U, 6).tolist(),
        "schmidt_coeffs": np.round(s, 6).tolist(),
        "V_dagger": np.round(Vt, 6).tolist(),
        "entanglement_spectrum": np.round(probs, 6).tolist(),
        "schmidt_rank": rank,
        "entropy_bits": S_bits,
        "entropy_nats": S_nats
    }


def main():
    svd_demo = analyze_matrix_svd()
    bell = np.array([1.0, 0.0, 0.0, 1.0]) / np.sqrt(2.0)
    product = np.array([1.0, 0.0, 1.0, 0.0]) / np.sqrt(2.0)  # |+>|0>

    bell_res = schmidt_analysis(bell)
    prod_res = schmidt_analysis(product)

    out = {
        "svd_example": svd_demo,
        "bell_phi_plus": bell_res,
        "separable_plus_zero": prod_res
    }
    with open("data/svd_and_bell.json", "w") as f:
        json.dump(out, f, indent=2)

    print("=== SVD Example (3x2) ===")
    print("Singular values:", svd_demo["singular_values"], "Recon err:", svd_demo["reconstruction_error"])
    print("\n=== Bell State |Phi^+> Schmidt Decomposition ===")
    print("C =\n", np.array(bell_res["C"]))
    print("Schmidt coefficients:", bell_res["schmidt_coeffs"])
    print("Schmidt rank:", bell_res["schmidt_rank"], "| S_vN (bits):", bell_res["entropy_bits"])
    print("\n=== Separable State |+0> Schmidt Decomposition ===")
    print("Schmidt coefficients:", prod_res["schmidt_coeffs"])
    print("Schmidt rank:", prod_res["schmidt_rank"], "| S_vN (bits):", prod_res["entropy_bits"])


if __name__ == "__main__":
    main()
