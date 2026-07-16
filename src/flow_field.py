import numpy as np
from scipy.interpolate import RegularGridInterpolator


class FlowField:
    def __init__(self, Nx=100, Ny=100,
                 x_bounds=(-5, 5),
                 y_bounds=(-5, 5),
                 dt=0.001):
        self.Nx = Nx
        self.Ny = Ny
        self.x_bounds = x_bounds
        self.y_bounds = y_bounds
        self.potential_flows = []
        self.time = 0.0
        self.dt = dt

        self.X, self.Y = self.initialize_domain()
        self.U = None
        self.V = None
        self.PHI = np.full_like(self.X, 0)

    def add(self, potential_flow):
        self.potential_flows.append(potential_flow)

    def initialize_domain(self):
        x_min = self.x_bounds[0]
        x_max = self.x_bounds[1]
        y_min = self.y_bounds[0]
        y_max = self.y_bounds[1]

        xx = np.linspace(x_min, x_max, num=self.Nx)
        yy = np.linspace(y_min, y_max, num=self.Ny)

        X, Y = np.meshgrid(xx, yy)
        return X, Y

    def interpolate_velocity(self, x_c, y_c):
        pass

    def build_interpolator(self):
        xx = self.X[0, :]  # 1D array of x-coordinates
        yy = self.Y[:, 0]  # 1D array of y-coordinates
        U_interpolator = RegularGridInterpolator((xx, yy), self.U.T)
        V_interpolator = RegularGridInterpolator((xx, yy), self.V.T)

        self.U_interpolator = U_interpolator
        self.V_interpolator = V_interpolator


    def compute(self):
        self.PHI = np.zeros_like(self.X)
        for potential_flow in self.potential_flows:
            self.PHI += potential_flow.potential(self.X, self.Y)

    def compute_velocity_excluding(self, exclude_element):
        phi_without = self.PHI - exclude_element.potential(self.X, self.Y)

        dx = self.X[0, 1] - self.X[0, 0]
        dy = self.Y[1, 0] - self.Y[0, 0]

        u_field, v_field = np.gradient(phi_without, dx, dy, edge_order=2)
        v_field, u_field = u_field, v_field

        xx = self.X[0, :]
        yy = self.Y[:, 0]

        u_interp = RegularGridInterpolator((xx, yy), u_field.T,
                                           bounds_error=False, fill_value=None)
        v_interp = RegularGridInterpolator((xx, yy), v_field.T,
                                           bounds_error=False, fill_value=None)

        point = np.array([[exclude_element.x0, exclude_element.y0]])
        u = float(u_interp(point)[0])
        v = float(v_interp(point)[0])
        return u, v

    def advect(self):
        velocities = [self.compute_velocity_excluding(element)
                      for element in self.potential_flows]

        for element, (u, v) in zip(self.potential_flows, velocities):
            element.x0 += u * self.dt
            element.y0 += v * self.dt

        x_min, x_max = self.x_bounds
        y_min, y_max = self.y_bounds
        self.potential_flows = [
            element for element in self.potential_flows
            if (x_min <= element.x0 <= x_max) and (y_min <= element.y0 <= y_max)
        ]

    def compute_velocity(self):
        dx = self.X[0, 1] - self.X[0, 0]
        dy = self.Y[1, 0] - self.Y[0, 0]

        self.U, self.V = np.gradient(self.PHI, dx, dy, edge_order=2)
        self.V, self.U = self.U, self.V  # np.gradient returns (d/dy, d/dx) — swap needed
        self.build_interpolator()

    def step(self):
        self.compute()
        self.compute_velocity()
        self.advect()
