"""
04_qsvt_8var_qiskit.py - Concrete 8-Variable (3-Qubit Solution Register) Linear System
Solved with an Explicit QSVT Circuit in Qiskit 2.6.2.

System: A x = b (8 x 8), where A is a sparse Hermitian matrix constructed as an
explicit Linear Combination of 4 Pauli operators on 3 system qubits:
  A_raw = 0.60 I + 0.15 X_0 + 0.10 Z_1 + 0.05 X_1 Z_2   (alpha = 0.90)
  A_lcu = A_raw / 0.90  (condition number kappa ~ 2.55, eigenvalues in [0.376, 0.958])

Circuit Registers:
  - real_anc (1 qubit): LCU ancilla to extract Re[P(A)] = 0.5 * (U_Phi + U_{-Phi})
  - lcu_anc (2 qubits): Block-encoding ancilla for PREP / SELECT / PREP^dagger
  - sys (3 qubits): 8-dimensional solution register |b> -> |x>
Total: 6 qubits!

Outputs:
  - data/qsvt_8var_qiskit.json (fidelity, L2 error, success prob, amplitudes, circuit metrics)
  - figures/fig_qiskit_block_encoding.png (circuit.draw(output='mpl') of U_A)
  - figures/fig_qiskit_qsvt_circuit.png (circuit.draw(output='mpl') of QSVT overview)
"""

import os
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit.library import StatePreparation
from qiskit.quantum_info import Statevector, Operator

os.makedirs("data", exist_ok=True)
os.makedirs("figures", exist_ok=True)


def build_target_matrix_and_rhs():
    """Constructs the 8x8 sparse Hermitian matrix A_raw and normalized RHS |b>."""
    I = np.eye(2, dtype=np.complex128)
    X = np.array([[0, 1], [1, 0]], dtype=np.complex128)
    Z = np.array([[1, 0], [0, -1]], dtype=np.complex128)

    def kron3(op2, op1, op0):
        # Qiskit little-endian ordering: q2 (MSB) kron q1 kron q0 (LSB)
        return np.kron(op2, np.kron(op1, op0))

    weights = np.array([0.60, 0.15, 0.10, 0.05], dtype=np.float64)
    alpha = float(np.sum(weights))
    A_raw = (
        weights[0] * kron3(I, I, I)
        + weights[1] * kron3(I, I, X)
        + weights[2] * kron3(I, Z, I)
        + weights[3] * kron3(Z, X, I)
    )
    A_lcu = A_raw / alpha

    # Non-trivial entangled 3-qubit RHS |b> prepared by Ry + CX circuit
    prep_b = QuantumCircuit(3, name="Prep_b")
    prep_b.ry(0.9, 0)
    prep_b.ry(1.3, 1)
    prep_b.ry(0.7, 2)
    prep_b.cx(0, 1)
    prep_b.cx(1, 2)
    b_vec = Statevector.from_instruction(prep_b).data

    return weights, alpha, A_raw, A_lcu, prep_b, b_vec


def build_lcu_block_encoding(weights):
    """
    Constructs the exact 5-qubit LCU block encoding U_A on (lcu_anc[2], sys[3]):
      U_A = PREP^dagger . SELECT . PREP
    such that <00|_lcu U_A |00>_lcu = A_lcu = A_raw / alpha.
    Note: SELECT consists purely of controlled-Pauli terms, so U_A = U_A^dagger!
    """
    lcu = QuantumRegister(2, "lcu")
    sys = QuantumRegister(3, "sys")
    qc = QuantumCircuit(lcu, sys, name="U_A")

    alpha = float(np.sum(weights))
    amps = np.sqrt(weights / alpha)
    prep = StatePreparation(amps)

    # PREP
    qc.append(prep, lcu)

    # SELECT:
    # j = 0 (00): I (identity, no gates needed)
    # j = 1 (01 -> lcu[1]=0, lcu[0]=1): X on sys[0]
    qc.x(lcu[1])
    qc.mcx([lcu[0], lcu[1]], sys[0])
    qc.x(lcu[1])

    # j = 2 (10 -> lcu[1]=1, lcu[0]=0): Z on sys[1]
    qc.x(lcu[0])
    qc.h(sys[1])
    qc.mcx([lcu[0], lcu[1]], sys[1])
    qc.h(sys[1])
    qc.x(lcu[0])

    # j = 3 (11 -> lcu[1]=1, lcu[0]=1): X on sys[1], Z on sys[2]
    qc.mcx([lcu[0], lcu[1]], sys[1])
    qc.h(sys[2])
    qc.mcx([lcu[0], lcu[1]], sys[2])
    qc.h(sys[2])

    # PREP^dagger
    qc.append(prep.inverse(), lcu)
    return qc


def add_projector_phase(qc, lcu_reg, angle, ctrl_qubit=None, ctrl_val=1):
    """
    Applies the projector-controlled phase rotation exp(i * angle * (2*Pi - I))
    on the |00>_lcu subspace, i.e., |00> gets phase exp(+i*angle) and
    |01>, |10>, |11> get phase exp(-i*angle).
    Wait: up to a global phase exp(-i*angle), this is diag(exp(2*i*angle), 1, 1, 1) on lcu!
    Wait: for controlled-U_Phi vs U_{-Phi}, global phase MATTERS relative to the control qubit!
    So we apply exact exp(i*angle*(2*Pi - I)) = exp(-i*angle) * C00_Phase(2*angle):
      1. Global/controlled phase exp(-i*angle)
      2. On |00>_lcu: phase exp(+2*i*angle) via X(0), X(1), mcp(2*angle), X(0), X(1).
    """
    if ctrl_qubit is None:
        # Exact 2-qubit unitary phase via global_phase + mcp
        qc.global_phase -= angle
        qc.x(lcu_reg[0])
        qc.x(lcu_reg[1])
        qc.cp(2.0 * angle, lcu_reg[0], lcu_reg[1])
        qc.x(lcu_reg[0])
        qc.x(lcu_reg[1])
    else:
        # Controlled by ctrl_qubit == ctrl_val
        if ctrl_val == 0:
            qc.x(ctrl_qubit)
        # Controlled exp(-i * angle) on ctrl_qubit == 1
        qc.p(-angle, ctrl_qubit)
        # Controlled exp(+2*i * angle) on ctrl_qubit==1 AND lcu==00
        qc.x(lcu_reg[0])
        qc.x(lcu_reg[1])
        qc.mcp(2.0 * angle, [ctrl_qubit, lcu_reg[0]], lcu_reg[1])
        qc.x(lcu_reg[0])
        qc.x(lcu_reg[1])
        if ctrl_val == 0:
            qc.x(ctrl_qubit)


def build_qsvt_circuit(weights, prep_b, U_A_gate, phis):
    """
    Builds the full 6-qubit QSVT circuit implementing Re[P(A_lcu)] |b>:
      - real_anc (1 qubit): Hadamard-test LCU of +phis (on |0>) and -phis (on |1>)
      - lcu (2 qubits): block-encoding ancillas
      - sys (3 qubits): 8-variable solution register

    Converts W(x)-convention phases phis to R(x)-convention phases via:
      phi_tilde[0] = phis[0] - pi/4
      phi_tilde[k] = phis[k] - pi/2  (1 <= k <= d-1)
      phi_tilde[d] = phis[d] - pi/4
    """
    d = len(phis) - 1
    phis_R = np.array(phis, dtype=np.float64)
    phis_R[0] -= np.pi / 4.0
    phis_R[1:d] -= np.pi / 2.0
    phis_R[d] -= np.pi / 4.0

    real_anc = QuantumRegister(1, "real")
    lcu = QuantumRegister(2, "lcu")
    sys = QuantumRegister(3, "sys")
    qc = QuantumCircuit(real_anc, lcu, sys, name="QSVT_Solver")

    # Prepare |0>_real |00>_lcu |b>_sys
    qc.append(prep_b, sys)
    qc.h(real_anc[0])

    # Apply alternating projector-phase rotations (controlled by real_anc) and U_A
    # For |0>_real: apply +phis_R; for |1>_real: apply -phis_R (Wait: only the original W(x)
    # phis flip sign for U_{-Phi}! The -pi/4, -pi/2 conversion offsets stay the SAME!)
    phis_neg_R = -np.array(phis, dtype=np.float64)
    phis_neg_R[0] -= np.pi / 4.0
    phis_neg_R[1:d] -= np.pi / 2.0
    phis_neg_R[d] -= np.pi / 4.0

    for k in range(d + 1):
        add_projector_phase(qc, lcu, float(phis_R[k]), ctrl_qubit=real_anc[0], ctrl_val=0)
        add_projector_phase(qc, lcu, float(phis_neg_R[k]), ctrl_qubit=real_anc[0], ctrl_val=1)
        if k < d:
            qc.append(U_A_gate, list(lcu) + list(sys))

    qc.h(real_anc[0])
    return qc


def extract_postselected_state(sv_data, n_sys=3):
    """
    Post-selects on real_anc = 0 and lcu = 00.
    In Qiskit little-endian ordering (real=q0, lcu[0]=q1, lcu[1]=q2, sys=q3..q5),
    ancilla = 000 corresponds to indices where (idx & 0b111) == 0, i.e. idx = 0, 8, 16, ..., 56!
    Wait: sys qubits are q3 (LSB of sys) .. q5 (MSB of sys), so idx // 8 runs 0..7 in standard order!
    """
    raw_amp = sv_data[0::8]  # indices with q0=q1=q2=0
    prob_success = float(np.sum(np.abs(raw_amp) ** 2))
    x_qsvt = raw_amp / np.sqrt(prob_success)
    return x_qsvt, prob_success, raw_amp


def main():
    with open("data/qsvt_phase_angles.json") as f:
        phase_data = json.load(f)

    weights, alpha, A_raw, A_lcu, prep_b, b_vec = build_target_matrix_and_rhs()
    evals = np.linalg.eigvalsh(A_lcu)
    kappa = float(np.max(np.abs(evals)) / np.min(np.abs(evals)))
    print(f"[*] 8x8 Matrix A_lcu eigenvalues: {np.round(evals, 4).tolist()} (kappa = {kappa:.3f})")

    # Verify LCU block encoding U_A numerically
    U_A_circ = build_lcu_block_encoding(weights)
    U_A_op = Operator(U_A_circ).data
    # Top-left 8x8 block (lcu = 00 -> indices 0, 4, 8, ..., 28)
    top_left = U_A_op[0::4, 0::4]
    lcu_err = float(np.linalg.norm(top_left - A_lcu))
    herm_err = float(np.linalg.norm(U_A_op - U_A_op.conj().T))
    print(f"[*] LCU Block Encoding check: ||<00|U_A|00> - A_lcu|| = {lcu_err:.3e}, ||U_A - U_A^dag|| = {herm_err:.3e}")

    # Exact classical solution
    x_exact_raw = np.linalg.solve(A_raw, b_vec)
    x_exact_norm = x_exact_raw / np.linalg.norm(x_exact_raw)

    results = {
        "matrix_weights": weights.tolist(),
        "alpha": alpha,
        "eigenvalues_lcu": evals.tolist(),
        "kappa": kappa,
        "lcu_block_encoding_error": lcu_err,
        "b_vector": np.real(b_vec).tolist(),
        "x_exact_normalized": np.real(x_exact_norm).tolist(),
        "runs": {}
    }

    U_A_gate = U_A_circ.to_gate(label="U_A")

    for tag in ["deg15", "deg25"]:
        phis = phase_data[tag]["phis"]
        scale = phase_data[tag]["scale"]
        qc = build_qsvt_circuit(weights, prep_b, U_A_gate, phis)

        # Simulate full 6-qubit statevector (64 amplitudes)
        sv = Statevector.from_instruction(qc)
        x_qsvt, p_succ, raw_amp = extract_postselected_state(sv.data)

        # Align global phase with x_exact_norm
        overlap = np.vdot(x_exact_norm, x_qsvt)
        fidelity = float(np.abs(overlap) ** 2)
        phase_factor = overlap / np.abs(overlap) if np.abs(overlap) > 1e-12 else 1.0
        x_qsvt_aligned = x_qsvt * np.conj(phase_factor)
        l2_err = float(np.linalg.norm(x_qsvt_aligned - x_exact_norm))

        # Circuit gate metrics (decomposed to standard basis)
        qc_decomp = qc.decompose(reps=2)
        ops = qc_decomp.count_ops()
        total_gates = int(sum(ops.values()))
        depth = int(qc_decomp.depth())

        print(f"\n[*] QSVT 8-Var Solver ({tag}, degree={phase_data[tag]['degree']}):")
        print(f"    Fidelity |<x_exact|x_QSVT>|^2 = {fidelity:.6f}")
        print(f"    L2 state error                = {l2_err:.5f}")
        print(f"    Post-selection success prob   = {p_succ:.5f} ({p_succ*100:.2f}%)")
        print(f"    Decomposed depth / gates      = {depth} / {total_gates}")

        # Track layer-by-layer ancilla & system fidelity evolution for deg15
        layer_trace = []
        if tag == "deg15":
            d = len(phis) - 1
            phis_R = np.array(phis, dtype=np.float64)
            phis_R[0] -= np.pi / 4.0
            phis_R[1:d] -= np.pi / 2.0
            phis_R[d] -= np.pi / 4.0
            phis_neg_R = -np.array(phis, dtype=np.float64)
            phis_neg_R[0] -= np.pi / 4.0
            phis_neg_R[1:d] -= np.pi / 2.0
            phis_neg_R[d] -= np.pi / 4.0

            qc_step = QuantumCircuit(6)
            qc_step.append(prep_b, [3, 4, 5])
            qc_step.h(0)
            for k in range(d + 1):
                add_projector_phase(qc_step, [1, 2], float(phis_R[k]), ctrl_qubit=0, ctrl_val=0)
                add_projector_phase(qc_step, [1, 2], float(phis_neg_R[k]), ctrl_qubit=0, ctrl_val=1)
                if k < d:
                    qc_step.append(U_A_gate, [1, 2, 3, 4, 5])
                # Snapshot after applying final H tentatively for readout check
                qc_snap = qc_step.copy()
                qc_snap.h(0)
                sv_snap = Statevector.from_instruction(qc_snap).data
                xk, pk, _ = extract_postselected_state(sv_snap)
                fid_k = float(np.abs(np.vdot(x_exact_norm, xk)) ** 2)
                ov_k = np.vdot(x_exact_norm, xk)
                ph_k = ov_k / np.abs(ov_k) if np.abs(ov_k) > 1e-12 else 1.0
                xk_al = np.real(xk * np.conj(ph_k))
                layer_trace.append({
                    "step": k,
                    "fidelity": fid_k,
                    "p_succ": pk,
                    "amplitudes": xk_al.tolist()
                })

        results["runs"][tag] = {
            "degree": phase_data[tag]["degree"],
            "fidelity": fidelity,
            "l2_error": l2_err,
            "postselect_prob": p_succ,
            "decomposed_depth": depth,
            "decomposed_gates": total_gates,
            "x_qsvt_aligned": np.real(x_qsvt_aligned).tolist(),
            "layer_trace": layer_trace
        }

    with open("data/qsvt_8var_qiskit.json", "w") as f:
        json.dump(results, f, indent=2)

    # Render authentic Qiskit circuit.draw(output="mpl") figures
    fig_ua = U_A_circ.decompose(reps=1).draw(output="mpl", fold=30, style="iqp")
    fig_ua.savefig("figures/fig_qiskit_block_encoding.png", dpi=240, bbox_inches="tight")
    plt.close(fig_ua)

    # Compact 1-row d=3 QSVT circuit diagram for crystal-clear slide display
    phis_15 = phase_data["deg15"]["phis"]
    qc_unit_vis = build_qsvt_circuit(weights, prep_b, U_A_gate, phis_15[:4])
    fig_unit = qc_unit_vis.draw(output="mpl", fold=40, style="iqp")
    fig_unit.savefig("figures/fig_qiskit_qsvt_unit.png", dpi=240, bbox_inches="tight")
    plt.close(fig_unit)

    # Full d=15 folded QSVT circuit diagram
    qc_full_vis = build_qsvt_circuit(weights, prep_b, U_A_gate, phis_15)
    fig_qsvt = qc_full_vis.draw(output="mpl", fold=32, style="iqp")
    fig_qsvt.savefig("figures/fig_qiskit_qsvt_circuit.png", dpi=220, bbox_inches="tight")
    plt.close(fig_qsvt)

    print("\n[+] Saved data/qsvt_8var_qiskit.json and Qiskit MPL circuit figures.")


if __name__ == "__main__":
    main()
