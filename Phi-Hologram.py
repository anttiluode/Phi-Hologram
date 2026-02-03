"""
PhiHologram.py
==============
The "Impossible" Experiment: Reconstructing the Neural Hologram.

THEORY:
If the brain encodes information via phase interference (Ephaptic Fields),
then we can mathematically reverse-project those phase differences onto a 
2D plane to reveal the "Interference Geometry" or "Hologram" of the current state.

MECHANISM:
1. Treat electrodes as "emitters" on a 2D plane (top-down view).
2. For every pixel on the canvas, calculate the phase sum from all electrodes.
3. WAVE INTERFERENCE: 
   Intensity(x,y) = | Sum( Amplitude_i * exp(j * (Phase_i - Distance_i * k)) ) |
   
   Where:
   - Phase_i is the instantaneous phase of electrode i (via Hilbert).
   - Distance_i is distance from electrode i to pixel (x,y).
   - k is the "Spatial Frequency" (a tuning parameter).

THE "PHI" TWIST:
We apply a rotation to the phase based on the "Golden Angle" or user-selected 
offset (e.g., 45 degrees) to see if the image "snaps" into focus.
"""

import numpy as np
import scipy.signal
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import filedialog, ttk
import mne
import warnings

warnings.filterwarnings('ignore')

# Approximate 2D positions (normalized -1 to 1)
ELECTRODE_POS = {
    'Fp1': (-0.3, 0.9), 'Fp2': (0.3, 0.9),
    'F7': (-0.7, 0.6), 'F3': (-0.35, 0.6), 'Fz': (0, 0.6), 'F4': (0.35, 0.6), 'F8': (0.7, 0.6),
    'T3': (-0.9, 0.0), 'C3': (-0.4, 0.0), 'Cz': (0, 0.0), 'C4': (0.4, 0.0), 'T4': (0.9, 0.0),
    'T5': (-0.7, -0.5), 'P3': (-0.35, -0.5), 'Pz': (0, -0.5), 'P4': (0.35, -0.5), 'T6': (0.7, -0.5),
    'O1': (-0.3, -0.85), 'Oz': (0, -0.85), 'O2': (0.3, -0.85)
}

class PhiHologram:
    def __init__(self, root):
        self.root = root
        self.root.title("PHI HOLOGRAM // The Neural Interferometer")
        self.root.geometry("1200x900")
        self.root.configure(bg="#050510")
        
        self.raw = None
        self.data = {}
        self.phases = {} # Hilbert phases
        self.electrodes = []
        self.times = None
        self.sfreq = 256
        
        self.current_time_idx = 0
        self.is_playing = False
        
        self.setup_ui()
        
    def setup_ui(self):
        # Top Controls
        top = ttk.Frame(self.root)
        top.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(top, text="📂 LOAD EDF", command=self.load_file).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(top, text="Freq Band:", foreground="cyan", background="#050510").pack(side=tk.LEFT, padx=(20,5))
        self.band_var = tk.StringVar(value='Alpha')
        band_combo = ttk.Combobox(top, textvariable=self.band_var, values=['Delta', 'Theta', 'Alpha', 'Beta', 'Gamma'], width=8)
        band_combo.pack(side=tk.LEFT, padx=5)
        band_combo.bind('<<ComboboxSelected>>', lambda e: self.recompute_phases())
        
        ttk.Label(top, text="Phase Rotation (°):", foreground="magenta", background="#050510").pack(side=tk.LEFT, padx=(20,5))
        self.rot_var = tk.DoubleVar(value=0)
        self.scale_rot = tk.Scale(top, variable=self.rot_var, from_=-90, to=90, orient=tk.HORIZONTAL, 
                                 length=150, bg="#050510", fg="white", highlightthickness=0, command=lambda v: self.update_plot())
        self.scale_rot.pack(side=tk.LEFT, padx=5)

        ttk.Label(top, text="Spatial Freq (k):", foreground="yellow", background="#050510").pack(side=tk.LEFT, padx=(20,5))
        self.k_var = tk.DoubleVar(value=10.0)
        tk.Scale(top, variable=self.k_var, from_=1.0, to=50.0, orient=tk.HORIZONTAL, 
                 length=150, bg="#050510", fg="white", highlightthickness=0, command=lambda v: self.update_plot()).pack(side=tk.LEFT)
        
        # Playback
        self.btn_play = ttk.Button(top, text="▶ PLAY", command=self.toggle_play)
        self.btn_play.pack(side=tk.LEFT, padx=20)
        
        # Main Hologram Canvas
        self.fig = plt.Figure(figsize=(10, 8), dpi=100, facecolor="#050510")
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor("black")
        self.ax.axis('off')
        
        self.canvas = FigureCanvasTkAgg(self.fig, self.root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.lbl_status = ttk.Label(self.root, text="Load data to visualize the interference pattern", 
                                   font=("Consolas", 12), foreground="gray", background="#050510")
        self.lbl_status.pack(pady=5)

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("EEG", "*.edf *.set *.fif")])
        if not path: return
        
        try:
            self.lbl_status.config(text="Loading & Computing Hilbert Transform...")
            self.root.update()
            
            raw = mne.io.read_raw_edf(path, preload=True, verbose=False)
            self.raw = raw
            self.sfreq = raw.info['sfreq']
            self.times = raw.times
            
            # Extract channels
            self.electrodes = []
            self.data = {}
            for ch in raw.ch_names:
                for std_elec in ELECTRODE_POS:
                    if std_elec in ch or ch in std_elec:
                        if std_elec not in self.electrodes:
                            self.electrodes.append(std_elec)
                            self.data[std_elec] = raw.get_data(picks=[ch])[0]
            
            self.recompute_phases()
            self.lbl_status.config(text=f"Hologram Ready: {len(self.electrodes)} sensors acting as aperture array")
            
        except Exception as e:
            self.lbl_status.config(text=f"Error: {str(e)}")

    def recompute_phases(self):
        if not self.data: return
        
        # Filter band
        band_map = {'Delta':(1,4), 'Theta':(4,8), 'Alpha':(8,12), 'Beta':(12,30), 'Gamma':(30,50)}
        lo, hi = band_map[self.band_var.get()]
        
        self.phases = {}
        for elec in self.electrodes:
            # Bandpass
            sig = self.data[elec]
            b, a = scipy.signal.butter(3, [lo/(self.sfreq/2), hi/(self.sfreq/2)], btype='band')
            filt = scipy.signal.filtfilt(b, a, sig)
            # Hilbert
            analytic = scipy.signal.hilbert(filt)
            self.phases[elec] = np.angle(analytic) # Instantaneous phase (-pi to pi)
            
        self.update_plot()

    def generate_hologram(self, time_idx):
        # Resolution of visual field
        res = 100 
        x = np.linspace(-1.5, 1.5, res)
        y = np.linspace(-1.5, 1.5, res)
        X, Y = np.meshgrid(x, y)
        
        # The Interference Field (Complex Sum)
        field = np.zeros((res, res), dtype=np.complex128)
        
        k = self.k_var.get() # Spatial frequency (wave number)
        rot_rad = np.deg2rad(self.rot_var.get()) # User rotation
        
        for elec in self.electrodes:
            if elec not in ELECTRODE_POS: continue
            ex, ey = ELECTRODE_POS[elec]
            
            # Get phase at this moment
            phi_t = self.phases[elec][time_idx]
            
            # Distance from electrode to every point on canvas
            dist = np.sqrt((X - ex)**2 + (Y - ey)**2)
            
            # Wave propagation: exp(j * (Phase - k*Distance + Rotation))
            # We add rotation to "tune" the interference angle
            wave = np.exp(1j * (phi_t - k * dist + rot_rad))
            
            # Superposition
            field += wave
            
        # Intensity = Amplitude squared
        intensity = np.abs(field)**2
        return intensity

    def update_plot(self):
        if not self.electrodes: return
        
        intensity = self.generate_hologram(self.current_time_idx)
        
        self.ax.clear()
        # Plot hologram
        # Use 'inferno' or 'magma' for that ethereal look
        im = self.ax.imshow(intensity, cmap='inferno', extent=[-1.5, 1.5, -1.5, 1.5], origin='lower')
        
        # Overlay electrode positions
        for elec in self.electrodes:
            if elec in ELECTRODE_POS:
                ex, ey = ELECTRODE_POS[elec]
                self.ax.plot(ex, ey, 'o', color='cyan', markersize=3, alpha=0.5)
        
        t_sec = self.times[self.current_time_idx]
        self.ax.set_title(f"NEURAL HOLOGRAM | T={t_sec:.2f}s | Band: {self.band_var.get()}", color="white")
        self.canvas.draw()

    def toggle_play(self):
        self.is_playing = not self.is_playing
        if self.is_playing:
            self.btn_play.config(text="⏸ PAUSE")
            self.play_loop()
        else:
            self.btn_play.config(text="▶ PLAY")

    def play_loop(self):
        if not self.is_playing: return
        
        # Advance 5 steps per frame for speed
        self.current_time_idx += 5
        if self.current_time_idx >= len(self.times):
            self.current_time_idx = 0
            
        self.update_plot()
        self.root.after(50, self.play_loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = PhiHologram(root)
    root.mainloop()