# OOPotential_class

A Python framework for 2D potential flow simulation using Object-Oriented Programming principles.

**Course:** EMC410235 — Scientific Programming for Thermal Engineering and Science

## Project Structure

```
OOPotential_class/
├── src/
│   ├── potential_flow.py    # Abstract base class for flow elements
│   ├── source.py            # Source element (radial outflow)
│   ├── doublet.py           # Doublet element (dipole)
│   └── flow_field.py        # Flow field container and solver
├── output/                  # Generated frames 
├── main.py                  # Random doublet simulation with quiver/streamplot visualization
├── requirements.txt         # Pinned dependencies
└── README.md
```

## Classes

### `PotentialFlow`
Abstract base class for flow elements.

### `Source`
Radial flow element. Constructor: `Source(strength, x0=0.0, y0=0.0)`

### `Doublet`
Dipole flow element. Constructor: `Doublet(strength, x0=0.0, y0=0.0)`

### `FlowField`
Container for flow elements and solver.

**Methods:**
- `add(potential_flow)` — Add element
- `compute()` — Compute total potential from all elements (resets `PHI` at the start of each call)
- `compute_velocity()` — Calculate velocity field over the grid
- `compute_velocity_excluding(exclude_element)` — Velocity induced by every element *except* `exclude_element`, evaluated at that element's own position; used to avoid self-induced (singular) velocity during advection
- `advect()` — Advance every element one Euler step using self-excluded velocity, then remove elements that left the domain bounds
- `step()` — Execute one time step (`compute` → `compute_velocity` → `advect`)

**Attributes:**
- `X, Y` — Grid coordinates
- `PHI` — Velocity potential
- `U, V` — Velocity components

## Installation

```bash
git clone https://github.com/rafacerq/OOPotential_class.git
cd OOPotential_class
```

### Reproducible environment setup

**Option 1: pip + venv**

```bash
python -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Option 2: conda**

```bash
conda create -n oopotential python=3.10
conda activate oopotential
pip install -r requirements.txt
```

Either option installs the pinned dependencies listed in `requirements.txt`
(`numpy`, `scipy`, `matplotlib`). The project has been verified to run
without errors from a clean environment set up this way.

## Usage

```python
import matplotlib.pyplot as plt
from src.doublet import Doublet
from src.flow_field import FlowField

field = FlowField(Nx=100, Ny=100)
doublet = Doublet(strength=10, x0=-1, y0=0)
field.add(doublet)
field.step()

plt.pcolormesh(field.X, field.Y, field.PHI, cmap='RdBu_r')
plt.streamplot(field.X, field.Y, field.U, field.V, color='black')
plt.show()
```

Run `python main.py` to execute the full simulation: it seeds 15 random
doublets (`np.random.seed(42)`), advances the field for 200 Euler steps with
self-excluded velocity advection and boundary removal, and saves a
quiver + streamplot figure every 20 steps to `output/frame_XXXX.png`.

## Physical Interpretation

- **Streamlines**: Represent flow paths; fluid particles move tangent to these lines
- **Potential field**: Velocity potential φ; velocity magnitude is proportional to ∇φ
- **Velocity**: Computed as **u** = ∂φ/∂x and **v** = ∂φ/∂y using finite differences

## Implementation Notes

1. **Singularity Handling**: Floor value (1e-10) applied to r² to avoid division by zero.
2. **Velocity Computation**: `np.gradient` returns (∂φ/∂y, ∂φ/∂x); code applies swap to correct axis ordering.
3. **Interpolation**: `RegularGridInterpolator` for smooth velocity queries.
4. **PHI reset**: `compute()` re-zeroes `PHI` at the start of every call, since `step()` is called repeatedly in the time loop.
5. **Self-exclusion via superposition**: `compute_velocity_excluding` subtracts a single element's potential from the already-computed total (`PHI - element.potential(X, Y)`) instead of resumming the other N−1 elements, then interpolates the resulting velocity field at that element's exact position.

---


