#!/usr/bin/env python3
"""
Generate correct waveform plots with proper layout:
- Each device has its own subplot
- Output signals show real mz(t) dynamics
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
from matplotlib.gridspec import GridSpec
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Set English font
rcParams['font.family'] = 'sans-serif'
rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
rcParams['font.size'] = 9

def load_table_data(table_path):
    """Load table.txt file"""
    if not os.path.exists(table_path):
        return None

    data = []
    with open(table_path, 'r') as f:
        for line in f:
            if line.startswith('#'):
                continue
            values = line.strip().split()
            if len(values) >= 4:
                data.append([float(v) for v in values[:4]])
    return np.array(data)

def plot_correct_waveforms(work_dir, A, B, save_path=None):
    """
    Plot waveforms with correct layout

    Layout: Complex grid with proper separation
    - Control signals: 3 subplots (Dev 1, 2, 4)
    - Interconnection signals: 4 subplots (Dev 1, 2, 3, 4)
    - Input signals: 2 subplots (Logic state 1, 2)
    - Output signals: 2 subplots (Dev 3, 4) with REAL mz(t)
    """

    # Load device data
    devices_data = {}
    for i in range(1, 5):
        import glob
        pattern = f"dev{i}_*.out"
        out_dirs = glob.glob(os.path.join(work_dir, pattern))
        if out_dirs:
            latest = sorted(out_dirs)[-1]
            table_path = os.path.join(latest, "table.txt")
            data = load_table_data(table_path)
            if data is not None:
                devices_data[i] = data

    if not devices_data:
        print(f"[ERROR] No data found in {work_dir}")
        return

    # Create complex figure layout
    fig = plt.figure(figsize=(12, 8))
    fig.patch.set_facecolor('white')

    # Add title
    fig.text(0.02, 0.98, 'G', fontsize=14, fontweight='bold', va='top')
    fig.text(0.5, 0.98, f'A={A}, B={B}', fontsize=11, ha='center', va='top')

    # Define grid: 12 rows x 8 columns for flexible layout
    gs = GridSpec(12, 8, figure=fig, hspace=0.8, wspace=0.6)

    # Color
    color_red = '#E74C3C'

    # ========== LEFT COLUMN: Control signals (3 devices) ==========
    # Devices 1, 2, 4 have control signals
    control_devices = [(1, 'Device 1', -16), (2, 'Device 2', 16), (4, 'Device 4', 16)]

    for idx, (dev_id, dev_name, I_ctrl) in enumerate(control_devices):
        row_start = idx * 4
        ax = fig.add_subplot(gs[row_start:row_start+3, 0:3])

        if idx == 0:
            ax.set_title('Control signals', fontsize=10, pad=8, loc='left')

        # Plot control signal (idealized)
        t = np.linspace(0, 25, 1000)
        I_control = np.zeros_like(t)
        mask = (t >= 0) & (t <= 0.5)
        I_control[mask] = I_ctrl

        ax.plot(t, I_control, color=color_red, linewidth=1.2)
        ax.set_xlim(0, 25)
        ax.set_ylim(-20, 20)
        ax.set_facecolor('#F5F5F5')
        ax.grid(True, alpha=0.3, linewidth=0.5)
        ax.set_ylabel('$I_{control}$ (mA)', fontsize=9)
        ax.tick_params(labelsize=8)

        # Add device label
        ax.text(0.98, 0.95, dev_name, transform=ax.transAxes, fontsize=8,
               ha='right', va='top',
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                        edgecolor='none', alpha=0.8))

        if idx == 2:  # Last subplot
            ax.set_xlabel('Time (ns)', fontsize=9)

    # ========== TOP-RIGHT: Interconnection signals (4 devices) ==========
    for idx, dev_id in enumerate([1, 2, 3, 4]):
        row_start = idx * 3
        ax = fig.add_subplot(gs[row_start:row_start+2, 4:7])

        if idx == 0:
            ax.set_title('Interconnection signals', fontsize=10, pad=8, loc='left')

        # Plot interconnection/supply signal (idealized)
        t = np.linspace(0, 25, 1000)
        I_inter = np.zeros_like(t)

        # Simplified logic based on cascade
        if dev_id == 1:
            mask = (t >= 5) & (t <= 10)
            if A == 1 and B == 1:
                I_inter[mask] = 32  # Example
        elif dev_id == 2:
            mask = (t >= 10) & (t <= 15)
            if A == 1 and B == 1:
                I_inter[mask] = 16
        elif dev_id == 3:
            mask = (t >= 15) & (t <= 20)
            if A == 1 and B == 1:
                I_inter[mask] = 16
        elif dev_id == 4:
            mask = (t >= 20) & (t <= 25)
            if A == 1 and B == 1:
                I_inter[mask] = 16

        ax.plot(t, I_inter, color=color_red, linewidth=1.2)
        ax.set_xlim(0, 25)
        ax.set_ylim(-5, 40)
        ax.set_facecolor('#F5F5F5')
        ax.grid(True, alpha=0.3, linewidth=0.5)
        ax.set_ylabel('$I_{inter}$ (mA)', fontsize=9)
        ax.tick_params(labelsize=8)

        ax.text(0.98, 0.95, f'Device {dev_id}', transform=ax.transAxes, fontsize=8,
               ha='right', va='top',
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                        edgecolor='none', alpha=0.8))

        if idx == 3:  # Last subplot
            ax.set_xlabel('Time (ns)', fontsize=9)

    # ========== BOTTOM-LEFT: Input signals (2 logic states) ==========
    for idx, state_name in enumerate(['Logic state 1', 'Logic state 2']):
        row_start = 9 + idx * 1.5
        ax = fig.add_subplot(gs[int(row_start):int(row_start+1.5), 0:3])

        if idx == 0:
            ax.set_title('Input signals', fontsize=10, pad=8, loc='left')

        t = np.linspace(0, 25, 1000)
        I_input = np.zeros_like(t)
        mask = (t >= 5) & (t <= 10)

        if idx == 0:  # IA
            I_input[mask] = 8 if A == 1 else -8
        else:  # IB
            I_input[mask] = 8 if B == 1 else -8

        ax.plot(t, I_input, color=color_red, linewidth=1.2)
        ax.set_xlim(0, 25)
        ax.set_ylim(-12, 12)
        ax.set_facecolor('#F5F5F5')
        ax.grid(True, alpha=0.3, linewidth=0.5)
        ax.set_ylabel('$I_{input}$ (mA)', fontsize=9)
        ax.tick_params(labelsize=8)

        ax.text(0.98, 0.95, state_name, transform=ax.transAxes, fontsize=8,
               ha='right', va='top',
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                        edgecolor='none', alpha=0.8))

        if idx == 1:  # Last subplot
            ax.set_xlabel('Time (ns)', fontsize=9)

    # ========== BOTTOM-RIGHT: Output signals (REAL mz(t)) ==========
    output_devices = [(3, 'Device 3: AND'), (4, 'Device 4: XOR')]

    for idx, (dev_id, dev_label) in enumerate(output_devices):
        row_start = 9 + idx * 1.5
        ax = fig.add_subplot(gs[int(row_start):int(row_start+1.5), 4:7])

        if idx == 0:
            ax.set_title('Output signals', fontsize=10, pad=8, loc='left')

        # Plot REAL mz(t) from Mumax3 simulation
        if dev_id in devices_data:
            data = devices_data[dev_id]
            t = data[:, 0] * 1e9  # Convert to ns
            mz = data[:, 3]

            ax.plot(t, mz, color=color_red, linewidth=1.5)
            ax.axhline(y=0, color='gray', linestyle='--', alpha=0.4, linewidth=0.8)
            ax.axhline(y=1, color='gray', linestyle=':', alpha=0.3, linewidth=0.8)
            ax.axhline(y=-1, color='gray', linestyle=':', alpha=0.3, linewidth=0.8)

        ax.set_xlim(0, 25)
        ax.set_ylim(-1.2, 1.2)
        ax.set_facecolor('#F5F5F5')
        ax.grid(True, alpha=0.3, linewidth=0.5)
        ax.set_ylabel('$m_z$', fontsize=9)
        ax.tick_params(labelsize=8)

        ax.text(0.98, 0.95, dev_label, transform=ax.transAxes, fontsize=8,
               ha='right', va='top',
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                        edgecolor='none', alpha=0.8))

        if idx == 1:  # Last subplot
            ax.set_xlabel('Time (ns)', fontsize=9)

    # Adjust layout
    plt.subplots_adjust(top=0.95, bottom=0.05, left=0.08, right=0.98)

    # Save
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
        print(f"[Saved] {save_path}")

    plt.close()

def main():
    """Test with A=1, B=1"""

    print("\n" + "="*70)
    print("Generating Correct Layout Waveforms")
    print("="*70)

    work_dir = "./tmp/mumax3"
    save_path = "./results/mumax3/A1B1_waveform_correct.png"

    plot_correct_waveforms(work_dir, A=1, B=1, save_path=save_path)

    print("\nComplete!")

if __name__ == '__main__':
    main()
