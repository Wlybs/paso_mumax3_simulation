#!/usr/bin/env python3
"""
System-Level Waveform Plotting for Half Adder
==============================================
Shows complete 25ns timeline with all 4 devices and their interconnections.
Displays cascaded operation across the entire system.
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
rcParams['axes.linewidth'] = 0.8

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

def plot_system_waveforms(A, B, save_path=None):
    """
    Plot system-level waveforms with complete 25ns timeline
    Shows cascaded operation of all 4 devices
    """
    import glob

    # Load existing device data from mumax3 output
    work_dir = "./tmp/mumax3"
    devices_data = {}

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

    # Create 25ns timeline
    time = np.linspace(0, 25, 2500)

    print(f"[INFO] Creating system-level waveforms for A={A}, B={B}...")

    # Create figure with 4x4 grid structure
    fig = plt.figure(figsize=(10, 6))
    fig.patch.set_facecolor('white')

    # Create GridSpec: 9 rows x 8 columns (add gap row between top and bottom sections)
    gs = GridSpec(9, 8, figure=fig, hspace=0.6, wspace=0.15,
                  left=0.08, right=0.95, top=0.96, bottom=0.08)

    color_red = '#E74C3C'

    # Timing parameters from mumax3 config
    PULSE_DURATION = 0.5  # ns (from SimulationConfig)
    RESET_START = 3.5     # ns (Phase 1 start)

    # ========== Column 1: Control signals (4 devices: 1, 2, 3, 4) ==========
    control_configs = [
        (1, 'Device 1', -16, 0),
        (2, 'Device 2', 16, 1),
        (3, 'Device 3', 0, 2),   # Device 3 has no control current
        (4, 'Device 4', 16, 3)
    ]

    for dev_id, dev_name, I_ctrl, row_idx in control_configs:
        # Each device occupies 1 row (0, 1, 2, 3)
        ax = fig.add_subplot(gs[row_idx, 0:2])

        if row_idx == 0:
            ax.set_title('Control signals', fontsize=10, pad=5, loc='center', fontweight='bold')

        # Control signal with correct 0.5ns duration at Phase 1
        I_control = np.zeros_like(time)
        mask = (time >= RESET_START) & (time < RESET_START + PULSE_DURATION)
        I_control[mask] = I_ctrl

        ax.plot(time, I_control, color=color_red, linewidth=1.5)
        ax.set_xlim(0, 25)
        ax.set_ylim(-20, 20)
        ax.set_facecolor('#F7F7F7')
        ax.grid(True, alpha=0.25, linewidth=0.5, color='gray')
        ax.set_ylabel('$I_{c}$ (mA)', fontsize=9)
        ax.tick_params(labelsize=8)
        ax.axhline(y=0, color='black', linewidth=0.8, alpha=0.3)

        # Device label
        ax.text(0.97, 0.92, dev_name, transform=ax.transAxes, fontsize=8,
               ha='right', va='top')

        if row_idx == 3:
            ax.set_xlabel('Time (ns)', fontsize=9)

    # ========== Column 2: Interconnection signals (matching paper style) ==========
    # Note: Following the original paper's presentation style,
    # we show I_supply magnitude (always positive) during readout windows,
    # rather than the signed I_out values.
    # Physical background: I_out = (I_supply/2) × sign(m_z), but for clarity,
    # the paper shows only I_supply amplitude.

    supply_times = {
        1: (13.5, 14.5),  # Dev1 → Dev3
        2: (18.5, 19.5),  # Dev2 → Dev4
        3: (18.5, 19.5),  # Dev3 → Dev4
        4: (23.5, 24.5)   # Dev4 → output
    }

    supply_currents = {
        1: 32,  # I_supply for Dev1
        2: 16,  # I_supply for Dev2
        3: 16,  # I_supply for Dev3
        4: 16   # I_supply for Dev4
    }

    # Y-axis limits for each device (matching paper style)
    y_limits = {
        1: (-5, 40),   # Dev1: I_supply=32mA
        2: (-5, 20),   # Dev2: I_supply=16mA
        3: (-5, 20),   # Dev3: I_supply=16mA
        4: (-5, 20)    # Dev4: I_supply=16mA
    }

    for dev_id in range(1, 5):
        row_idx = dev_id - 1
        ax = fig.add_subplot(gs[row_idx, 3:5])

        if row_idx == 0:
            ax.set_title('Interconnection signals', fontsize=10, pad=5, loc='center', fontweight='bold')

        # Show I_supply magnitude during supply time (paper style)
        I_supply_signal = np.zeros_like(time)

        t_start, t_end = supply_times[dev_id]
        mask = (time >= t_start) & (time < t_end)

        # Display I_supply magnitude (always positive, matching paper Fig. 4)
        I_supply_signal[mask] = supply_currents[dev_id]

        ax.plot(time, I_supply_signal, color=color_red, linewidth=1.5)
        ax.set_xlim(0, 25)
        ax.set_ylim(y_limits[dev_id])  # Device-specific y-axis range
        ax.set_facecolor('#F7F7F7')
        ax.grid(True, alpha=0.25, linewidth=0.5, color='gray')
        ax.set_ylabel('$I_{supply}$ (mA)', fontsize=9)
        ax.tick_params(labelsize=8)
        ax.axhline(y=0, color='black', linewidth=0.8, alpha=0.3)

        ax.text(0.97, 0.92, f'Device {dev_id}', transform=ax.transAxes, fontsize=8,
               ha='right', va='top')

        if row_idx == 3:
            ax.set_xlabel('Time (ns)', fontsize=9)

    # ========== Column 3 (bottom): Input signals (Primary inputs A and B) ==========
    # Real pulse duration from mumax3 config: 0.5ns
    PULSE_DURATION = 0.5  # ns
    INPUT_START = 5.0     # ns (Phase 2 start)

    input_labels = ['Input A', 'Input B']
    y_labels = ['$I_A$ (mA)', '$I_B$ (mA)']

    for idx, (input_label, y_label) in enumerate(zip(input_labels, y_labels)):
        # Start from row 5 (skip row 4 as gap), each signal occupies 2 rows
        row_start = 5 + idx * 2
        row_end = 5 + (idx + 1) * 2
        ax = fig.add_subplot(gs[row_start:row_end, 0:2])

        if idx == 0:
            ax.set_title('Input signals', fontsize=10, pad=5, loc='center', fontweight='bold')

        # Create input pulse with correct 0.5ns duration
        I_input = np.zeros_like(time)
        mask = (time >= INPUT_START) & (time < INPUT_START + PULSE_DURATION)

        if idx == 0:  # Input A
            I_input[mask] = 8 if A == 1 else -8
        else:  # Input B
            I_input[mask] = 8 if B == 1 else -8

        ax.plot(time, I_input, color=color_red, linewidth=1.5)
        ax.set_xlim(0, 25)
        ax.set_ylim(-12, 12)
        ax.set_facecolor('#F7F7F7')
        ax.grid(True, alpha=0.25, linewidth=0.5, color='gray')
        ax.set_ylabel(y_label, fontsize=9)
        ax.tick_params(labelsize=8)
        ax.axhline(y=0, color='black', linewidth=0.8, alpha=0.3)

        ax.text(0.97, 0.92, input_label, transform=ax.transAxes, fontsize=8,
               ha='right', va='top')

        if idx == 1:
            ax.set_xlabel('Time (ns)', fontsize=9)

    # ========== Column 4 (bottom): Output signals (mz over 25ns timeline) ==========
    output_configs = [
        (3, 'Device 3: CARRY', (18.5, 19.5)),
        (4, 'Device 4: SUM', (23.5, 24.5))
    ]

    for idx, (dev_id, dev_label, supply_time) in enumerate(output_configs):
        # Start from row 5 (skip row 4 as gap), each signal occupies 2 rows
        row_start = 5 + idx * 2
        row_end = 5 + (idx + 1) * 2
        ax = fig.add_subplot(gs[row_start:row_end, 3:5])

        if idx == 0:
            ax.set_title('Output signals', fontsize=10, pad=5, loc='center', fontweight='bold')

        # Create mz(t) waveform over 25ns timeline with real dynamics
        mz_wave = np.zeros_like(time)
        t_start, t_end = supply_time

        if dev_id in devices_data:
            data = devices_data[dev_id]
            t_sim = data[:, 0] * 1e9  # mumax3 simulation time in ns
            mz_sim = data[:, 3]       # real mz(t) from mumax3

            # Determine initial and final states from simulation data
            mz_initial = mz_sim[0]    # initial state
            mz_final = mz_sim[-1]     # final state after switching

            # Before supply time: initial state
            mz_wave[time < t_start] = mz_initial

            # During supply time: map real mumax3 dynamics to this window
            mask_supply = (time >= t_start) & (time < t_end)
            t_supply = time[mask_supply]

            # Interpolate mumax3 data into supply time window
            if len(t_sim) > 1 and len(t_supply) > 0:
                # Scale mumax3 time to fit into supply window
                t_sim_scaled = t_start + (t_sim / t_sim[-1]) * (t_end - t_start)
                # Interpolate mz values
                mz_wave[mask_supply] = np.interp(t_supply, t_sim_scaled, mz_sim)
            else:
                # Fallback: step function
                mz_wave[mask_supply] = mz_final

            # After supply time: final state
            mz_wave[time >= t_end] = mz_final
        else:
            # No data available: use zeros
            print(f"[WARNING] No data for device {dev_id}")

        ax.plot(time, mz_wave, color=color_red, linewidth=1.8)
        ax.axhline(y=0, color='gray', linestyle='--', alpha=0.4, linewidth=0.8)
        ax.axhline(y=1, color='gray', linestyle=':', alpha=0.3, linewidth=0.6)
        ax.axhline(y=-1, color='gray', linestyle=':', alpha=0.3, linewidth=0.6)

        ax.set_xlim(0, 25)
        ax.set_ylim(-1.2, 1.2)

        ax.set_facecolor('#F7F7F7')
        ax.grid(True, alpha=0.25, linewidth=0.5, color='gray')
        ax.set_ylabel('$m_z$', fontsize=9)
        ax.tick_params(labelsize=8)

        # Add logic label on the right side
        logic_label = 'Logic_lab1'
        ax.text(1.03, 0.5, logic_label, transform=ax.transAxes, fontsize=7,
               ha='left', va='center', rotation=90)

        ax.text(0.05, 0.92, dev_label, transform=ax.transAxes, fontsize=8,
               ha='left', va='top')

        if idx == 1:
            ax.set_xlabel('Time (ns)', fontsize=9)

    # Save
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=200, bbox_inches='tight', facecolor='white')
        print(f"[Saved] {save_path}")

    plt.close()

def main():
    """Generate system-level waveform for A=1, B=1"""

    print("\n" + "="*70)
    print("Generating System-Level Waveforms (25ns timeline)")
    print("="*70)

    save_path = "./results/mumax3/A1B1_waveform_system.png"

    plot_system_waveforms(A=1, B=1, save_path=save_path)

    print("\nComplete!")
    print(f"Saved: {save_path}")

if __name__ == '__main__':
    main()
