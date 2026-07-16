import matplotlib.pyplot as plt
import numpy as np

from src.doublet import Doublet
from src.source import Source
from src.flow_field import FlowField

np.random.seed(42)

field = FlowField(Nx=150, Ny=150,
                  x_bounds=(-8,8),
                  y_bounds=(-8,8),
                  dt=0.01)

N_random_doublets = 15

x_0_s = np.random.uniform(low=field.x_bounds[0], high=field.x_bounds[1], size=N_random_doublets)
y_0_s = np.random.uniform(low=field.y_bounds[0], high=field.y_bounds[1], size=N_random_doublets)

signs = np.random.choice([-1.0, 1.0], size=N_random_doublets)
magnitudes = np.random.uniform(low=5.0, high=15.0, size=N_random_doublets)
strengths = signs * magnitudes

for i in range(N_random_doublets):
    field.add(Doublet(strengths[i], x_0_s[i], y_0_s[i]))

import os

import matplotlib.pyplot as plt
import numpy as np

from src.doublet import Doublet
from src.source import Source
from src.flow_field import FlowField

np.random.seed(42)

field = FlowField(Nx=150, Ny=150,
                   x_bounds=(-8, 8),
                   y_bounds=(-8, 8),
                   dt=0.01)

N_random_doublets = 15

x_0_s = np.random.uniform(low=field.x_bounds[0], high=field.x_bounds[1],
                           size=N_random_doublets)
y_0_s = np.random.uniform(low=field.y_bounds[0], high=field.y_bounds[1],
                           size=N_random_doublets)

signs = np.random.choice([-1.0, 1.0], size=N_random_doublets)
magnitudes = np.random.uniform(low=5.0, high=15.0, size=N_random_doublets)
strengths = signs * magnitudes

for i in range(N_random_doublets):
    field.add(Doublet(strengths[i], x_0_s[i], y_0_s[i]))


def save_frame(field, step, quiver_stride=4):

    x0s = [element.x0 for element in field.potential_flows]
    y0s = [element.y0 for element in field.potential_flows]
    n_active = len(field.potential_flows)

    fig, (ax_quiver, ax_stream) = plt.subplots(1, 2, figsize=(14, 6))

    ax_quiver.pcolormesh(field.X, field.Y, field.PHI, cmap="RdBu_r", shading="auto")
    sl = slice(None, None, quiver_stride)
    ax_quiver.quiver(field.X[sl, sl], field.Y[sl, sl],
                      field.U[sl, sl], field.V[sl, sl])
    ax_quiver.plot(x0s, y0s, "ko", markersize=4)
    ax_quiver.set_xlabel("x")
    ax_quiver.set_ylabel("y")
    ax_quiver.set_aspect("equal")
    ax_quiver.set_title(f"Quiver — passo {step} — {n_active} dubletos ativos")

    ax_stream.pcolormesh(field.X, field.Y, field.PHI, cmap="RdBu_r", shading="auto")
    ax_stream.streamplot(field.X, field.Y, field.U, field.V, color="black")
    ax_stream.plot(x0s, y0s, "ko", markersize=4)
    ax_stream.set_xlabel("x")
    ax_stream.set_ylabel("y")
    ax_stream.set_aspect("equal")
    ax_stream.set_title(f"Streamplot — passo {step} — {n_active} dubletos ativos")

    fig.tight_layout()
    fig.savefig(f"output/frame_{step:04d}.png", dpi=150)
    plt.close(fig)


os.makedirs("output", exist_ok=True)

N_steps = 200
for i_step in range(N_steps):
    field.step()

    if i_step % 20 == 0:
        save_frame(field, i_step)