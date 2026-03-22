from rotation_quaternions import *

import numpy as np  # работа с линейной алгеброй (вектора, матрицы...)
import matplotlib.pyplot as plt  # графика и 3D-визуализация

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

class Hammer:
    def __init__(self, head_length: float, head_weight: float,
                 handle_length: float, handle_weight: float):
        self.head_length = head_length
        self.head_weight = head_weight
        self.handle_length = handle_length
        self.handle_weight = handle_weight
        self.head_thickness = head_length * 0.5  # толщина горизонтальной головки
        self.handle_thickness = handle_length * 0.05  # толщина вертикальной ручки

        total_mass = head_weight + handle_weight  # центр масс системы
        z_c_handle = handle_length / 2.0
        z_c_head = handle_length
        z_c = (head_weight / total_mass) * z_c_head + (handle_weight / total_mass) * z_c_handle
        z_c_handle -= z_c
        z_c_head -= z_c
        self._local_points = np.array([
            [head_length / 2, self.head_thickness / 2, z_c_head + self.head_thickness / 2],
            [head_length / 2, -self.head_thickness / 2, z_c_head + self.head_thickness / 2],
            [-head_length / 2, -self.head_thickness / 2, z_c_head + self.head_thickness / 2],
            [-head_length / 2, self.head_thickness / 2, z_c_head + self.head_thickness / 2],
            [head_length / 2, self.head_thickness / 2, z_c_head - self.head_thickness / 2],
            [head_length / 2, -self.head_thickness / 2, z_c_head - self.head_thickness / 2],
            [-head_length / 2, -self.head_thickness / 2, z_c_head - self.head_thickness / 2],
            [-head_length / 2, self.head_thickness / 2, z_c_head - self.head_thickness / 2],
            [self.handle_thickness / 2, self.handle_thickness / 2, z_c_handle + handle_length / 2],
            [self.handle_thickness / 2, -self.handle_thickness / 2, z_c_handle + handle_length / 2],
            [-self.handle_thickness / 2, -self.handle_thickness / 2, z_c_handle + handle_length / 2],
            [-self.handle_thickness / 2, self.handle_thickness / 2, z_c_handle + handle_length / 2],
            [self.handle_thickness / 2, self.handle_thickness / 2, z_c_handle - handle_length / 2],
            [self.handle_thickness / 2, -self.handle_thickness / 2, z_c_handle - handle_length / 2],
            [-self.handle_thickness / 2, -self.handle_thickness / 2, z_c_handle - handle_length / 2],
            [-self.handle_thickness / 2, self.handle_thickness / 2, z_c_handle - handle_length / 2]
        ]).T
        self.A = head_weight * z_c_head**2 + handle_weight * (z_c_head**3 + z_c**3)/(3*handle_length)
        self.B = head_weight * (z_c_head**2 + head_length**2 / 12) + handle_weight * (z_c_head**3 + z_c**3)/(3*handle_length)
        self.C = head_weight * (head_length**2 / 12)
        self.r_c = np.array([0.0, 0.0, 0.0])
        self.Q = np.array([1.0, 0.0, 0.0, 0.0])

    def get_world_points(self):
        return rotate(self.Q, self._local_points) + self.r_c.reshape(3, 1)


def draw_hammer(hammer: Hammer):
    ax.clear()

    def draw_cuboid(pts, color, linewidth=2):
        for i in range(4):
            j = (i + 1) % 4
            ax.plot([pts[0, i], pts[0, j]], [pts[1, i], pts[1, j]], [pts[2, i], pts[2, j]],
                    c=color, linewidth=linewidth)
        for i in range(4, 8):
            j = 4 + (i - 3) % 4 if i == 7 else i + 1
            ax.plot([pts[0, i], pts[0, j]], [pts[1, i], pts[1, j]], [pts[2, i], pts[2, j]],
                    c=color, linewidth=linewidth)
        for i in range(4):
            ax.plot([pts[0, i], pts[0, i + 4]], [pts[1, i], pts[1, i + 4]], [pts[2, i], pts[2, i + 4]],
                    c=color, linewidth=linewidth)

    points = hammer.get_world_points()
    draw_cuboid(points[:, 0:8], 'gray')
    draw_cuboid(points[:, 8:16], 'brown')
    ax.scatter([hammer.r_c[0]], [hammer.r_c[1]], [hammer.r_c[2]], c='red', s=2, marker='o')
    ax.set_xlim(-1, 1);
    ax.set_ylim(-1, 1);
    ax.set_zlim(-1, 1)
    plt.draw()

