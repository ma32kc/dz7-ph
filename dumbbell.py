import matplotlib.pyplot as plt
import numpy as np

from rotation_quaternions import rotate

fig = plt.figure()
ax = fig.add_subplot(111, projection="3d")


def _make_cuboid(size_x: float, size_y: float, size_z: float, center: np.ndarray):
    hx = size_x / 2.0
    hy = size_y / 2.0
    hz = size_z / 2.0
    return np.array(
        [
            [hx, hy, hz],
            [hx, -hy, hz],
            [-hx, -hy, hz],
            [-hx, hy, hz],
            [hx, hy, -hz],
            [hx, -hy, -hz],
            [-hx, -hy, -hz],
            [-hx, hy, -hz],
        ],
        dtype=float,
    ).T + center.reshape(3, 1)


class Dumbbell:
    """Rigid dumbbell with two cubic weights and a light handle."""

    def __init__(self, l1: float, l2: float, m1: float, m2: float):
        if min(l1, l2, m1, m2) <= 0.0:
            raise ValueError("All geometric parameters and masses must be positive.")

        self.l1 = float(l1)
        self.l2 = float(l2)
        self.m1 = float(m1)
        self.m2 = float(m2)
        self.total_mass = self.m1 + self.m2
        self.handle_thickness = 0.3 * self.l2

        center_distance = self.l1 + self.l2
        z1_geom = center_distance / 2.0
        z2_geom = -center_distance / 2.0
        z_com_geom = (self.m1 * z1_geom + self.m2 * z2_geom) / self.total_mass

        self.weight_1_center_body = np.array([0.0, 0.0, z1_geom - z_com_geom])
        self.weight_2_center_body = np.array([0.0, 0.0, z2_geom - z_com_geom])
        self.handle_center_body = np.array([0.0, 0.0, -z_com_geom])

        cube_inertia = self.l2 * self.l2 / 6.0
        self.A = (
            self.m1 * (cube_inertia + self.weight_1_center_body[2] ** 2)
            + self.m2 * (cube_inertia + self.weight_2_center_body[2] ** 2)
        )
        self.B = self.A
        self.C = (self.m1 + self.m2) * cube_inertia

        self.local_points = {
            "weight_1": _make_cuboid(self.l2, self.l2, self.l2, self.weight_1_center_body),
            "weight_2": _make_cuboid(self.l2, self.l2, self.l2, self.weight_2_center_body),
            "handle": _make_cuboid(
                self.handle_thickness,
                self.handle_thickness,
                self.l1,
                self.handle_center_body,
            ),
        }

        self.center_of_mass_body = np.array([0.0, 0.0, 0.0], dtype=float)
        self.r_c = np.array([0.0, 0.0, 0.0], dtype=float)
        self.Q = np.array([1.0, 0.0, 0.0, 0.0], dtype=float)

    def get_world_points(self):
        return {
            name: rotate(self.Q, points) + self.r_c.reshape(3, 1)
            for name, points in self.local_points.items()
        }


def _draw_cuboid(points: np.ndarray, color: str, linewidth: float = 2.0):
    edges = (
        (0, 1),
        (1, 2),
        (2, 3),
        (3, 0),
        (4, 5),
        (5, 6),
        (6, 7),
        (7, 4),
        (0, 4),
        (1, 5),
        (2, 6),
        (3, 7),
    )
    for i, j in edges:
        ax.plot(
            [points[0, i], points[0, j]],
            [points[1, i], points[1, j]],
            [points[2, i], points[2, j]],
            c=color,
            linewidth=linewidth,
        )


def _set_equal_limits(all_points: np.ndarray):
    mins = np.min(all_points, axis=1)
    maxs = np.max(all_points, axis=1)
    center = 0.5 * (mins + maxs)
    radius = max(np.max(maxs - mins) * 0.7, 0.5)

    ax.set_xlim(center[0] - radius, center[0] + radius)
    ax.set_ylim(center[1] - radius, center[1] + radius)
    ax.set_zlim(center[2] - radius, center[2] + radius)
    ax.set_box_aspect((1.0, 1.0, 1.0))


def draw_dumbbell(dumbbell: Dumbbell):
    ax.clear()

    points = dumbbell.get_world_points()
    _draw_cuboid(points["weight_1"], "steelblue")
    _draw_cuboid(points["weight_2"], "slategray")
    _draw_cuboid(points["handle"], "saddlebrown", linewidth=2.5)

    ax.scatter(
        [dumbbell.r_c[0]],
        [dumbbell.r_c[1]],
        [dumbbell.r_c[2]],
        c="crimson",
        s=30,
        marker="o",
    )

    all_points = np.hstack(
        [
            points["weight_1"],
            points["weight_2"],
            points["handle"],
            dumbbell.r_c.reshape(3, 1),
        ]
    )
    _set_equal_limits(all_points)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.set_title("Free rotation of a dumbbell")
    ax.view_init(elev=25, azim=35)
    plt.draw()
