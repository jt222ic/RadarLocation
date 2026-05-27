import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

C = 3e8  # ljusets hastighet (för range resolution)


def compute_range_resolution(bandwidth_hz):
    return C / (2 * bandwidth_hz)


def draw_scene(ax, bandwidth, num_tx, num_rx, base_angle_deg=0):
    ax.clear()

    car_w, car_l = 2, 4
    radar_pos = (0, car_l / 2)

    # Objekt
    objects = {
        'Motorcykel 1': {'pos': (3, 6), 'size': (1.5, 2)},
        'Motorcykel 2': {'pos': (-2, 7), 'size': (1.5, 2)},
        'Bil 1': {'pos': (5, 3), 'size': (2, 4.5)},
        'Bil 2': {'pos': (-4, 5), 'size': (2, 4.5)}
    }

    # Rita bil
    car = plt.Rectangle((-car_w / 2, -car_l / 2), car_w, car_l, color='gray', alpha=0.8)
    ax.add_patch(car)
    ax.plot(*radar_pos, 'ro', label='Radar')

    # Virtuella antennelement
    num_virtual_antennas = num_tx * num_rx
    # Centrera antennfläkten kring basvinkeln (styrd av slider), fläktbredd ±45°
    antenna_angles = np.linspace(-45, 45, num_virtual_antennas) + base_angle_deg
    for angle in antenna_angles:
        rad = np.deg2rad(angle)
        x_end = radar_pos[0] + 10 * np.cos(rad)
        y_end = radar_pos[1] + 10 * np.sin(rad)
        ax.plot([radar_pos[0], x_end], [radar_pos[1], y_end], 'cyan', alpha=0.25)

    # Rita objekt och generera radar-punkter
    for name, obj in objects.items():
        x, y = obj['pos']
        w, l = obj['size']
        obj_center = np.array([x, y])

        # Rita objekt
        rect = plt.Rectangle((x - w / 2, y - l / 2), w, l, color='black', alpha=0.6)
        ax.add_patch(rect)
        ax.text(x + 0.2, y, name, fontsize=8)

        # Antal punkter = proportionellt mot objektlängd och bandbredd
        num_points = int((l / 2.0) * (bandwidth / 1e8))
        num_points = np.clip(num_points, 1, 30)

        # Vektor till radar
        vec_to_radar = np.array(radar_pos) - obj_center
        vec_to_radar = vec_to_radar / np.linalg.norm(vec_to_radar)

        # Placera punkter längs långsida mot radarn
        offset_x = (w / 2) * vec_to_radar[0]
        px = x + offset_x
        py = np.linspace(y - l / 2 + 0.1, y + l / 2 - 0.1, num_points)
        px_arr = np.full(num_points, px)

        # Rita punkter
        ax.scatter(px_arr, py, c='yellow', s=15, label='Radarpunkt' if name == 'Motorcykel 1' else "")

        # Reflektionslinjer
        for (pxi, pyi) in zip(px_arr, py):
            ax.plot([radar_pos[0], pxi], [radar_pos[1], pyi], 'r-', alpha=0.25)

    range_res = compute_range_resolution(bandwidth)
    ax.set_xlim(-10, 10)
    ax.set_ylim(-2, 12)
    ax.set_aspect('equal')
    ax.set_title(
        f'Radarbild\nBandbredd: {bandwidth / 1e6:.0f} MHz → Range resolution ≈ {range_res:.2f} m\nVirtuella antenner: {num_virtual_antennas}')
    ax.grid(True)
    ax.legend(loc='upper right')


# GUI-applikation
class RadarApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Realistisk Radarvisualisering")
        self.geometry("1020x720")

        # GUI-element
        input_frame = ttk.Frame(self)
        input_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        ttk.Label(input_frame, text="Bandbredd (MHz):").grid(row=0, column=0, sticky=tk.W)
        self.bandwidth_var = tk.DoubleVar(value=100)
        ttk.Entry(input_frame, textvariable=self.bandwidth_var, width=10).grid(row=0, column=1)

        ttk.Label(input_frame, text="Antal Tx:").grid(row=1, column=0, sticky=tk.W)
        self.tx_var = tk.IntVar(value=3)
        ttk.Entry(input_frame, textvariable=self.tx_var, width=10).grid(row=1, column=1)

        ttk.Label(input_frame, text="Antal Rx:").grid(row=2, column=0, sticky=tk.W)
        self.rx_var = tk.IntVar(value=4)
        ttk.Entry(input_frame, textvariable=self.rx_var, width=10).grid(row=2, column=1)

        ttk.Button(input_frame, text="Rita Radarbild", command=self.plot_radar).grid(row=3, column=0, columnspan=2,
                                                                                     pady=10)

        # Höger panel för slider
        right_frame = ttk.Frame(self)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)
        ttk.Label(right_frame, text="Riktning (°)").pack(side=tk.TOP)
        self.angle_var = tk.DoubleVar(value=0.0)  # Start pekar åt höger (0°)
        self.angle_slider = tk.Scale(right_frame, from_=-45, to=225, orient=tk.VERTICAL,
                                     resolution=1, variable=self.angle_var,
                                     command=lambda v: self.plot_radar())
        self.angle_slider.pack(side=tk.TOP, fill=tk.Y)

        # Matplotlib canvas
        self.fig, self.ax = plt.subplots(figsize=(7, 7))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)

        # Rita initial bild
        self.plot_radar()

    def plot_radar(self):
        bandwidth = self.bandwidth_var.get() * 1e6
        tx = self.tx_var.get()
        rx = self.rx_var.get()
        base_angle = self.angle_var.get()
        draw_scene(self.ax, bandwidth, tx, rx, base_angle_deg=base_angle)
        self.canvas.draw()


if __name__ == "__main__":
    app = RadarApp()
    app.mainloop()
