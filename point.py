import numpy as np  # работа с линейной алгеброй (вектора, матрицы...)
import matplotlib.pyplot as plt  # графика и 3D-визуализация

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

def draw_point(point):
    ax.clear()
    ax.scatter(point[0], point[1], point[2], c='red', s=40)
    ax.set_xlim(-2, 2)
    ax.set_ylim(-2, 2)
    ax.set_zlim(-2, 2)
    plt.draw()