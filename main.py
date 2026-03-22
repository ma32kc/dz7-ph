import matplotlib.pyplot as plt
import numpy as np

from dumbbell import Dumbbell, draw_dumbbell
from rotation_quaternions import multiply, norm, rotate_r

DELTA_T = 0.005
STEPS = 3600


def euler_rhs(dumbbell: Dumbbell, omega_body: np.ndarray, torque_body=None):
    if torque_body is None:
        torque_body = np.zeros(3, dtype=float)

    p_i, q_i, r_i = omega_body
    return np.array(
        [
            (torque_body[0] - (dumbbell.C - dumbbell.B) * q_i * r_i) / dumbbell.A,
            (torque_body[1] - (dumbbell.A - dumbbell.C) * p_i * r_i) / dumbbell.B,
            (torque_body[2] - (dumbbell.B - dumbbell.A) * p_i * q_i) / dumbbell.C,
        ],
        dtype=float,
    )


def quaternion_rhs(Q: np.ndarray, omega_body: np.ndarray):
    return 0.5 * multiply(Q, np.array([0.0, omega_body[0], omega_body[1], omega_body[2]]))


def rk2_step(dumbbell: Dumbbell, omega_body: np.ndarray, delta_t: float):
    k1_omega = euler_rhs(dumbbell, omega_body)
    omega_mid = omega_body + 0.5 * delta_t * k1_omega
    k2_omega = euler_rhs(dumbbell, omega_mid)
    omega_next = omega_body + delta_t * k2_omega

    k1_q = quaternion_rhs(dumbbell.Q, omega_body)
    q_mid = dumbbell.Q + 0.5 * delta_t * k1_q
    q_mid /= np.sqrt(norm(q_mid))
    k2_q = quaternion_rhs(q_mid, omega_mid)

    dumbbell.Q = dumbbell.Q + delta_t * k2_q
    dumbbell.Q /= np.sqrt(norm(dumbbell.Q))
    return omega_next


def angular_momentum_world(dumbbell: Dumbbell, omega_body: np.ndarray):
    inertia_times_omega = np.array(
        [dumbbell.A * omega_body[0], dumbbell.B * omega_body[1], dumbbell.C * omega_body[2]],
        dtype=float,
    )
    return rotate_r(dumbbell.Q, inertia_times_omega)


def kinetic_energy(dumbbell: Dumbbell, omega_body: np.ndarray):
    return 0.5 * (
        dumbbell.A * omega_body[0] ** 2
        + dumbbell.B * omega_body[1] ** 2
        + dumbbell.C * omega_body[2] ** 2
    )


def create_regular_precession_case():
    dumbbell = Dumbbell(l1=1.2, l2=0.35, m1=2.0, m2=2.0)
    dumbbell.r_c = np.array([0.0, 0.0, 0.0], dtype=float)

    # A = B and a dominant spin around the symmetry axis produce regular free precession.
    omega_body = np.array([0.8, 0.0, 8.0], dtype=float)
    return dumbbell, omega_body


def simulate(steps: int = STEPS, delta_t: float = DELTA_T, draw_every: int = 2):
    dumbbell, omega_body = create_regular_precession_case()
    initial_energy = kinetic_energy(dumbbell, omega_body)
    initial_momentum = np.linalg.norm(angular_momentum_world(dumbbell, omega_body))

    plt.ion()
    draw_dumbbell(dumbbell)
    plt.pause(0.001)

    for step in range(steps):
        omega_body = rk2_step(dumbbell, omega_body, delta_t)
        if step % draw_every == 0:
            draw_dumbbell(dumbbell)
            plt.pause(delta_t * draw_every)

    final_energy = kinetic_energy(dumbbell, omega_body)
    final_momentum = np.linalg.norm(angular_momentum_world(dumbbell, omega_body))
    print(f"A={dumbbell.A:.4f}, B={dumbbell.B:.4f}, C={dumbbell.C:.4f}")
    print(f"Energy drift: {abs(final_energy - initial_energy):.3e}")
    print(f"|L| drift: {abs(final_momentum - initial_momentum):.3e}")

    plt.ioff()
    plt.show()


if __name__ == "__main__":
    simulate()
