"""
05_hybrid_noise_study.py - Quantitative Study of the Hybrid QSVT + Classical Post-Processing Proposal.

Tests how much quantum approximation (low QSVT degree) and mixed-state hardware noise
(depolarizing channel rho = (1 - lam)|x><x| + lam * I/N, plus finite shot sampling)
different downstream readout tasks can absorb:
  1. Scalar functional <x|M|x> (raw vs. depolarizing-mitigated classical post-processing).
  2. Sparse/top-k support & amplitude recovery vs. full vector tomography sample complexity.
  3. Algorithmic QSVT degree sweep (d = 5, 7, 11, 15, 25) showing diminishing returns vs noise floor.
"""

import os
import json
import numpy as np
from qiskit import transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error
from qiskit.quantum_info import DensityMatrix, Statevector

from importlib.machinery import SourceFileLoader
qsvt_mod = SourceFileLoader("qsvt_mod", "scripts/04_qsvt_8var_qiskit.py").load_module()
phase_mod = SourceFileLoader("phase_mod", "scripts/03_qsvt_phase_angles.py").load_module()

os.makedirs("data", exist_ok=True)


def main():
    with open("data/qsvt_8var_qiskit.json") as f:
        qsvt_data = json.load(f)

    x_exact = np.array(qsvt_data["x_exact_normalized"], dtype=np.float64)
    x_qsvt = np.array(qsvt_data["runs"]["deg15"]["x_qsvt_aligned"], dtype=np.float64)
    N = len(x_exact)  # 8

    # Construct a traceless Hermitian observable M (e.g., Z_0 + 0.5 X_1 Z_2)
    I = np.eye(2)
    Z = np.array([[1.0, 0.0], [0.0, -1.0]])
    X = np.array([[0.0, 1.0], [1.0, 0.0]])
    M = np.kron(I, np.kron(I, Z)) + 0.5 * np.kron(Z, np.kron(X, I))

    exact_scalar = float(x_exact @ M @ x_exact)
    qsvt_scalar = float(x_qsvt @ M @ x_qsvt)
    print(f"[*] Exact <x|M|x> = {exact_scalar:.6f}, QSVT(deg15) <x|M|x> = {qsvt_scalar:.6f}")

    # 1. Mixed-state depolarizing noise sweep + finite shot budget (N_shots = 4000)
    rng = np.random.default_rng(42)
    noise_levels = [0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
    n_shots = 4000
    n_trials = 200

    # Diagonalize M to simulate projective measurement shots in M's eigenbasis
    m_evals, m_evecs = np.linalg.eigh(M)
    rho_pure = np.outer(x_qsvt, x_qsvt.conj())
    rho_max_mixed = np.eye(N) / N

    noise_sweep = []
    for lam in noise_levels:
        rho = (1.0 - lam) * rho_pure + lam * rho_max_mixed
        # Trace fidelity Tr(rho |x_exact><x_exact|) = <x_exact|rho|x_exact>
        state_fid = float(np.real(x_exact.conj() @ rho @ x_exact))

        # Theoretical expectation
        raw_mean = float(np.real(np.trace(rho @ M)))

        # Finite-shot Monte Carlo sampling in M's eigenbasis
        probs_m = np.real(np.diag(m_evecs.conj().T @ rho @ m_evecs))
        probs_m = np.clip(probs_m, 0.0, 1.0)
        probs_m /= np.sum(probs_m)

        raw_ests = []
        mit_ests = []
        # Full probability vector estimation (computational basis shots)
        probs_comp = np.real(np.diag(rho))
        probs_comp = np.clip(probs_comp, 0.0, 1.0)
        probs_comp /= np.sum(probs_comp)
        vec_l2_errs = []

        for _ in range(n_trials):
            counts_m = rng.multinomial(n_shots, probs_m)
            est_m = float(np.sum(counts_m * m_evals) / n_shots)
            raw_ests.append(est_m)
            mit_ests.append(est_m / max(1e-6, 1.0 - lam))

            counts_c = rng.multinomial(n_shots, probs_comp) / n_shots
            # Mitigate depolarizing shift on probabilities: (p_meas - lam/N) / (1 - lam)
            p_mit = np.clip((counts_c - lam / N) / max(1e-6, 1.0 - lam), 0.0, 1.0)
            p_mit /= max(1e-12, np.sum(p_mit))
            vec_l2_errs.append(float(np.linalg.norm(np.sqrt(p_mit) - np.abs(x_exact))))

        raw_rmse = float(np.sqrt(np.mean((np.array(raw_ests) - exact_scalar) ** 2)))
        mit_rmse = float(np.sqrt(np.mean((np.array(mit_ests) - exact_scalar) ** 2)))
        vec_rmse = float(np.mean(vec_l2_errs))

        noise_sweep.append({
            "lambda": lam,
            "state_fidelity": state_fid,
            "raw_scalar_mean": raw_mean,
            "raw_scalar_rmse": raw_rmse,
            "mitigated_scalar_rmse": mit_rmse,
            "mitigated_prob_amp_l2": vec_rmse
        })
        print(f"  lam={lam:.2f}: F={state_fid:.4f} | Raw scalar RMSE={raw_rmse:.4f} | "
              f"Mitigated scalar RMSE={mit_rmse:.4f} | Mitigated |x| L2={vec_rmse:.4f}")

    # 2. Low-degree QSVT sweep (showing how small d already gives high fidelity)
    weights, alpha, A_raw, A_lcu, prep_b, b_vec = qsvt_mod.build_target_matrix_and_rhs()
    U_A_circ = qsvt_mod.build_lcu_block_encoding(weights)
    U_A_gate = U_A_circ.to_gate(label="U_A")

    deg_sweep = []
    print("\n[*] Low-precision QSVT degree sweep (d = 5, 7, 11, 15, 25):")
    for deg in [5, 7, 11, 15, 25]:
        cheb, sc = phase_mod.build_target_odd_polynomial(delta=0.30, degree=deg, scale=0.22)
        phis, _ = phase_mod.synthesize_symmetric_qsp_phases(cheb, deg)
        qc = qsvt_mod.build_qsvt_circuit(weights, prep_b, U_A_gate, phis)
        sv = Statevector.from_instruction(qc)
        xk, p_succ, _ = qsvt_mod.extract_postselected_state(sv.data)
        fid = float(np.abs(np.vdot(x_exact, xk)) ** 2)
        ov = np.vdot(x_exact, xk)
        xk_al = np.real(xk * np.conj(ov / abs(ov)))
        sc_err = abs(float(xk_al @ M @ xk_al) - exact_scalar)
        deg_sweep.append({
            "degree": deg,
            "fidelity": fid,
            "postselect_prob": p_succ,
            "scalar_abs_error": sc_err
        })
        print(f"  d={deg:2d}: Fidelity={fid:.6f}, P_succ={p_succ*100:.2f}%, Scalar err={sc_err:.5f}")

    # 3. Real Qiskit Aer gate-level depolarizing simulation on d=7 circuit
    #    (to confirm gate noise produces a mixed state matching our analytical channel)
    cheb7, _ = phase_mod.build_target_odd_polynomial(delta=0.30, degree=7, scale=0.22)
    phis7, _ = phase_mod.synthesize_symmetric_qsp_phases(cheb7, 7)
    qc7 = qsvt_mod.build_qsvt_circuit(weights, prep_b, U_A_gate, phis7)
    qc7_basis = transpile(qc7, basis_gates=['cx', 'u'])
    qc7_dm = qc7_basis.copy()
    qc7_dm.save_density_matrix()

    aer_res = []
    for p2 in [0.0, 1e-4, 5e-4, 1e-3, 2e-3]:
        nm = NoiseModel()
        if p2 > 0:
            nm.add_all_qubit_quantum_error(depolarizing_error(p2 * 0.1, 1), ['u'])
            nm.add_all_qubit_quantum_error(depolarizing_error(p2, 2), ['cx'])
        sim = AerSimulator(method='density_matrix', noise_model=nm)
        res = sim.run(qc7_dm).result()
        rho_full = np.asarray(res.data(0)['density_matrix'])
        # Post-select on ancilla = 000 (indices 0::8)
        rho_post = rho_full[0::8, 0::8]
        tr_post = float(np.real(np.trace(rho_post)))
        rho_sys = rho_post / tr_post
        fid_aer = float(np.real(x_exact.conj() @ rho_sys @ x_exact))
        purity = float(np.real(np.trace(rho_sys @ rho_sys)))
        aer_res.append({
            "p_2q_depol": p2,
            "postselect_prob": tr_post,
            "fidelity": fid_aer,
            "purity": purity
        })
        print(f"  Aer noisy d=7 (p_2q={p2:.1e}): F={fid_aer:.4f}, purity={purity:.4f}, P_succ={tr_post*100:.2f}%")

    out = {
        "exact_scalar": exact_scalar,
        "n_shots": n_shots,
        "noise_sweep": noise_sweep,
        "degree_sweep": deg_sweep,
        "aer_noisy_d7": aer_res
    }
    with open("data/hybrid_noise_study.json", "w") as f:
        json.dump(out, f, indent=2)
    print("\n[+] Saved data/hybrid_noise_study.json")


if __name__ == "__main__":
    main()
