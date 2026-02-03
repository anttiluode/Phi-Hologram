![Phi Hologram](phi-hologram.png)

# PHI HOLOGRAM // The Neural Interferometer (lol) (It looks pretty cool tho) (Ignore the ai slop here) 

> *"If the brain encodes information via phase interference, we should be able to mathematically reverse-project those phases to reveal the hidden geometry of the mind."*

**Phi Hologram** is an experimental neuroscience visualization tool that treats standard EEG data not as independent 1D signals, but as a **2D phased-array antenna**. By computing constructive and destructive interference between electrode phases on a virtual plane, it reconstructs a **Neural Hologram** — a standing-wave representation of the brain’s electric field geometry.

---

## 🧠 The Theory

Traditional EEG analysis focuses on **amplitude** (power) or **connectivity** (correlation).  
Phi Hologram focuses on **geometry**.

### The Brain as an Interferometer
- Cortical dipoles generate oscillating electric fields.
- These fields propagate through brain volume and tissue.

### The Brainstem as the Screen
- Midline structures act as a convergence zone for propagating fields.

### The Hologram
- Where waves meet, they interfere.
- **Constructive interference** → stable, bright geometric regions.
- **Destructive interference** → nulls, voids, phase cancellation.

Phi Hologram mathematically **reverses** this process:
> Phase data measured at the scalp is back-projected onto a 2D plane to visualize the underlying field geometry itself.

---

## 🎛 Controls & Usage

### 1. Frequency Band — *The Carrier Wave*
Selects which oscillatory regime to visualize.

- **Alpha (8–12 Hz)** — *The Grid*  
  Most stable and symmetric standing waves. Structural or idle-state scaffolding.

- **Theta (4–8 Hz)** — *Memory / Integration*  
  Often shows rotating or spiral interference patterns.

- **Gamma (30–50 Hz)** — *The Data*  
  Highly volatile, diagonal or mixed interference fringes.

---

### 2. Phase Rotation — *The Tuning Knob*
Core experimental control.

If one hemisphere or region is physiologically delayed (e.g., unilateral damage), its signal may arrive **out of phase**.

- **0°** — Raw projection
- **±45°** — *Phi Offset*

**Hypothesis:**  
A disordered or blurry hologram at 0° may suddenly *snap* into geometric coherence when the correct compensatory phase offset is applied.

> Slide slowly. Look for sudden emergence of symmetry.

---

### 3. Spatial Frequency (k)
Controls projection wavelength.

- **Low k** — Global field gradients
- **High k** — Fine interference fringes / moiré patterns

---

## 🚀 Installation

### Dependencies
```bash
pip install numpy scipy matplotlib mne
```

### Running the Tool
1. Place `phi-hologram.py` in your working directory
2. Run:
```bash
python phi-hologram.py
```
3. Click **LOAD EDF** and select your EEG file  
   Supported formats: `.edf`, `.set`, `.fif`

---

## 👁️ Interpretation Guide

### What You May See

- **Static / Noise**  
  Uncorrelated fields. No coherent binding in this band.

- **Symmetry / Standing Waves**  
  Crosses, rings, radial lines — high coherence (often Alpha).

- **The Snap**  
  A sudden transition from chaos to structure when adjusting Phase Rotation.  
  This suggests a constant physiological phase lag that has been mathematically corrected.

> Think of it as *focusing* a phase lens.

---

## ⚠️ Disclaimer

This software is **experimental** and intended for **research and visualization only**.  
It is **not a medical device** and must not be used for diagnosis or clinical decision-making.

---

> *"The wind is invisible, but we see the trees move.  
> The field is invisible, but we see the phase align."*
