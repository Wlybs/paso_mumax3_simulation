#!/usr/bin/env python3
"""
Device-Level Dynamics Plotting for Half Adder
==============================================
Shows detailed magnetization dynamics for each device with full time resolution.
Similar to single-gate waveforms, displays complete switching dynamics.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
from matplotlib.gridspec import GridSpec
import os
import sys
import glob
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Set English font
rcParams['font.family'] = 'sans-serif'
rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
rcParams['font.size'] = 9
rcParams['axes.linewidth'] = 0.8

def load_table_data(table_path):
    """Load table.txt file with full time series"""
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

def plot_device_dynamics(A, B, save_path=None):
    """
    Plot detailed dynamics for each device with original time resolution
    Shows complete magnetization switching dynamics similar to single-gate plots
    """

    # Load existing device data from mumax3 output
    work_dir = "./tmp/mumax3"
    devices_data = {}
    device_configs = {
        1: {'type': 'NAND', 'I_ctrl': -16.0, 'label': 'Device 1 (NAND)'},
        2: {'type': 'NOR', 'I_ctrl': 16.0, 'label': 'Device 2 (NOR)'},
        3: {'type': 'NOT', 'I_ctrl': 0.0, 'label': 'Device 3 (NOT)'},
        4: {'type': 'NOT', 'I_ctrl': 16.0, 'label': 'Device 4 (NOT)'}
    }

    for i in range(1, 5):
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

    print(f"[INFO] Creating device-level dynamics for A={A}, B={B}...")

    # Create figure with 4 rows (one per device)
    fig = plt.figure(figsize=(12, 10))
    fig.patch.set_facecolor('white')

    # Add overall title
    fig.suptitle(f'PASO Half Adder: Device-Level Dynamics (A={A}, B={B})',
                 fontsize=12, fontweight='bold', y=0.995)

    # Create GridSpec: 4 rows x 1 column, each row has 4 subplots
    gs = GridSpec(4, 4, figure=fig, hspace=0.35, wspace=0.3,
                  left=0.08, right=0.95, top=0.96, bottom=0.06)

    color_blue = '#3498DB'
    color_red = '#E74C3C'
    color_green = '#27AE60'

    # Parameters
    CURRENT_0 = -8.0
    CURRENT_1 = 8.0

    # Input currents for each device (based on A, B)
    input_currents = {
        1: (CURRENT_1 if A == 1 else CURRENT_0) + (CURRENT_1 if B == 1 else CURRENT_0),  # NAND
        2: (CURRENT_1 if A == 1 else CURRENT_0) + (CURRENT_1 if B == 1 else CURRENT_0),  # NOR
        3: 0.0,  # NOT (gets input from dev1 later)
        4: 0.0   # NOT (gets input from dev2/dev3 later)
    }

    # Plot each device
    for dev_id in range(1, 5):
        if dev_id not in devices_data:
            print(f"[WARNING] No data for device {dev_id}")
            continue

        data = devices_data[dev_id]
        t = data[:, 0] * 1e9  # Convert to ns
        mx = data[:, 1]
        my = data[:, 2]
        mz = data[:, 3]

        config = device_configs[dev_id]
        row = dev_id - 1

        # Subplot 1: Control Current (I_c)
        ax1 = fig.add_subplot(gs[row, 0])

        # Reconstruct control current pulse (0.5ns duration)
        I_c = np.zeros_like(t)
        # Control pulse is in the first phase (reset phase)
        # Typically starts early and lasts 0.5ns
        if abs(config['I_ctrl']) > 1e-6:
            # Find where the dynamics start changing (rough estimate of pulse)
            pulse_end_idx = min(int(len(t) * 0.3), len(t))
            I_c[:pulse_end_idx] = config['I_ctrl']

        ax1.plot(t, I_c, color=color_blue, linewidth=1.5)
        ax1.axhline(y=0, color='black', linewidth=0.8, alpha=0.3)
        ax1.set_ylabel('$I_c$ (mA)', fontsize=9)
        ax1.set_ylim(-20, 20)
        ax1.set_facecolor('#F7F7F7')
        ax1.grid(True, alpha=0.25, linewidth=0.5)
        ax1.tick_params(labelsize=8)
        ax1.text(0.02, 0.95, config['label'], transform=ax1.transAxes,
                fontsize=9, fontweight='bold', va='top', ha='left')
        if row == 3:
            ax1.set_xlabel('Time (ns)', fontsize=9)
        else:
            ax1.set_xticklabels([])

        # Subplot 2: Input Current (I_in)
        ax2 = fig.add_subplot(gs[row, 1])

        # Reconstruct input current pulse (0.5ns duration)
        I_in = np.zeros_like(t)
        if dev_id in [1, 2]:  # NAND and NOR get direct inputs
            # Input pulse comes after control (roughly middle section)
            pulse_start_idx = int(len(t) * 0.3)
            pulse_end_idx = int(len(t) * 0.5)
            I_in[pulse_start_idx:pulse_end_idx] = input_currents[dev_id]

        ax2.plot(t, I_in, color=color_red, linewidth=1.5)
        ax2.axhline(y=0, color='black', linewidth=0.8, alpha=0.3)
        ax2.set_ylabel('$I_{in}$ (mA)', fontsize=9)
        ax2.set_ylim(-20, 20)
        ax2.set_facecolor('#F7F7F7')
        ax2.grid(True, alpha=0.25, linewidth=0.5)
        ax2.tick_params(labelsize=8)
        if row == 3:
            ax2.set_xlabel('Time (ns)', fontsize=9)
        else:
            ax2.set_xticklabels([])

        # Subplot 3: Total Current (I_c + I_in)
        ax3 = fig.add_subplot(gs[row, 2])

        I_total = I_c + I_in
        ax3.plot(t, I_total, color=color_green, linewidth=1.5)
        ax3.axhline(y=0, color='black', linewidth=0.8, alpha=0.3)
        ax3.set_ylabel('$I_{total}$ (mA)', fontsize=9)
        ax3.set_ylim(-20, 20)
        ax3.set_facecolor('#F7F7F7')
        ax3.grid(True, alpha=0.25, linewidth=0.5)
        ax3.tick_params(labelsize=8)
        if row == 3:
            ax3.set_xlabel('Time (ns)', fontsize=9)
        else:
            ax3.set_xticklabels([])

        # Subplot 4: Magnetization mz (OUTPUT)
        ax4 = fig.add_subplot(gs[row, 3])

        ax4.plot(t, mz, color=color_red, linewidth=2.0)
        ax4.axhline(y=0, color='gray', linestyle='--', alpha=0.5, linewidth=0.8)
        ax4.axhline(y=1, color='gray', linestyle=':', alpha=0.3, linewidth=0.6)
        ax4.axhline(y=-1, color='gray', linestyle=':', alpha=0.3, linewidth=0.6)

        # Add state labels
        ax4.text(0.98, 0.95, 'State 1', transform=ax4.transAxes,
                fontsize=7, ha='right', va='top', color='gray')
        ax4.text(0.98, 0.05, 'State 0', transform=ax4.transAxes,
                fontsize=7, ha='right', va='bottom', color='gray')

        ax4.set_ylabel('OUTPUT $m_z$', fontsize=9, fontweight='bold')
        ax4.set_ylim(-1.2, 1.2)
        ax4.set_facecolor('#F7F7F7')
        ax4.grid(True, alpha=0.25, linewidth=0.5)
        ax4.tick_params(labelsize=8)

        # Show expected output
        if dev_id == 3:
            expected = 1 if (A and B) else 0
            expected_mz = 1 if expected == 1 else -1
            ax4.text(0.02, 0.5, f'CARRY={expected}\n(mz={expected_mz:+.0f})',
                    transform=ax4.transAxes, fontsize=8,
                    ha='left', va='center',
                    bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.3))
        elif dev_id == 4:
            expected = (A ^ B)  # XOR
            expected_mz = 1 if expected == 1 else -1
            ax4.text(0.02, 0.5, f'SUM={expected}\n(mz={expected_mz:+.0f})',
                    transform=ax4.transAxes, fontsize=8,
                    ha='left', va='center',
                    bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.3))

        if row == 3:
            ax4.set_xlabel('Time (ns)', fontsize=9)
        else:
            ax4.set_xticklabels([])

    # Save
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=200, bbox_inches='tight', facecolor='white')
        print(f"[Saved] {save_path}")

    plt.close()

def main():
    """Generate device-level dynamics for A=1, B=1"""

    print("\n" + "="*70)
    print("Generating Device-Level Dynamics (Full Time Resolution)")
    print("="*70)

    save_path = "./results/mumax3/A1B1_waveform_dynamics.png"

    plot_device_dynamics(A=1, B=1, save_path=save_path)

    print("\nComplete!")
    print(f"Saved: {save_path}")

if __name__ == '__main__':
    main()
