#!/usr/bin/env python3
"""
Generate publication-quality waveform plots matching the reference style
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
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

def plot_paper_style_waveforms(work_dir, A, B, mode='mumax3', save_path=None):
    """
    Plot waveforms in paper publication style (2x2 grid)

    Args:
        work_dir: Working directory (./tmp/mumax3 or ./tmp/mock)
        A, B: Input values (0 or 1)
        mode: 'mumax3' or 'mock'
        save_path: Output file path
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

    # Create figure with 2x2 grid
    fig, axes = plt.subplots(2, 2, figsize=(10, 5.6))
    fig.patch.set_facecolor('white')

    # Add main title with input states
    fig_title = f'A={A}, B={B}'
    fig.text(0.02, 0.98, 'G', fontsize=14, fontweight='bold', va='top')
    fig.text(0.5, 0.98, fig_title, fontsize=11, ha='center', va='top')

    # Colors
    colors = {
        1: '#E74C3C',  # Red
        2: '#E74C3C',
        3: '#E74C3C',
        4: '#E74C3C'
    }

    # ============ Top-Left: Control signals ============
    ax = axes[0, 0]
    ax.set_title('Control signals', fontsize=10, pad=8)
    ax.set_xlabel('Time (ns)', fontsize=9)
    ax.set_ylabel('$I_{control}$ (mA)', fontsize=9)
    ax.set_facecolor('#F5F5F5')
    ax.grid(True, alpha=0.3, linewidth=0.5)

    # Plot control signals for Device 1, 2, 4 (stacked vertically)
    devices_to_plot = [1, 2, 4]
    y_offset = 0
    y_spacing = 18

    for idx, dev_id in enumerate(devices_to_plot):
        if dev_id in devices_data:
            data = devices_data[dev_id]
            t = data[:, 0] * 1e9  # Convert to ns
            mz = data[:, 3]

            # Determine control current from device logic
            # For simplicity, extract from simulation parameters
            # Here we'll plot idealized control signals
            control_signal = np.zeros_like(t)

            # Device 1 (NAND): I_control = -16mA in phase 1
            # Device 2 (NOR): I_control = +16mA in phase 1
            # Device 4 (XOR): I_control = +16mA in phase 1

            if dev_id == 1:
                mask = (t >= 0) & (t <= 0.5)
                control_signal[mask] = -16
            elif dev_id == 2:
                mask = (t >= 0) & (t <= 0.5)
                control_signal[mask] = 16
            elif dev_id == 4:
                mask = (t >= 0) & (t <= 0.5)
                control_signal[mask] = 16

            # Offset for stacking
            control_signal_plot = control_signal + y_offset

            ax.plot(t, control_signal_plot, color=colors[dev_id], linewidth=1.2)
            ax.text(0.5, y_offset + 8, f'Device {dev_id}', fontsize=8,
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                            edgecolor='none', alpha=0.8))

            y_offset -= y_spacing

    ax.set_xlim(0, 25)
    ax.set_ylim(-55, 5)
    ax.set_yticks([0, -18, -36])
    ax.tick_params(labelsize=8)

    # ============ Top-Right: Interconnection signals ============
    ax = axes[0, 1]
    ax.set_title('Interconnection signals', fontsize=10, pad=8)
    ax.set_xlabel('Time (ns)', fontsize=9)
    ax.set_ylabel('$I_{inter}$ (mA)', fontsize=9)
    ax.set_facecolor('#F5F5F5')
    ax.grid(True, alpha=0.3, linewidth=0.5)

    # Plot interconnection (supply) signals for all 4 devices
    y_offset = 0
    y_spacing = 18

    for dev_id in [1, 2, 3, 4]:
        if dev_id in devices_data:
            data = devices_data[dev_id]
            t = data[:, 0] * 1e9
            mz = data[:, 3]

            # Calculate supply current based on mz at different phases
            # This is simplified - in reality would need phase timing
            supply_signal = np.zeros_like(t)

            # For now, plot idealized interconnection signals
            # Based on cascade logic
            if dev_id == 1:
                # Dev1 output drives Dev3 in phase 3
                mask = (t >= 5) & (t <= 10)
                if A == 1 and B == 1:
                    supply_signal[mask] = -16
            elif dev_id == 2:
                # Dev2 output drives Dev4 in phase 4
                mask = (t >= 10) & (t <= 15)
                if A == 1 and B == 1:
                    supply_signal[mask] = -8
            elif dev_id == 3:
                # Dev3 output drives Dev4 in phase 5
                mask = (t >= 15) & (t <= 20)
                if A == 1 and B == 1:
                    supply_signal[mask] = 8
            elif dev_id == 4:
                # Dev4 receives combined input
                pass

            supply_signal_plot = supply_signal + y_offset
            ax.plot(t, supply_signal_plot, color=colors[dev_id], linewidth=1.2)
            ax.text(0.5, y_offset + 8, f'Device {dev_id}', fontsize=8,
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                            edgecolor='none', alpha=0.8))

            y_offset -= y_spacing

    ax.set_xlim(0, 25)
    ax.set_ylim(-70, 5)
    ax.set_yticks([0, -18, -36, -54])
    ax.tick_params(labelsize=8)

    # ============ Bottom-Left: Input signals ============
    ax = axes[1, 0]
    ax.set_title('Input signals', fontsize=10, pad=8)
    ax.set_xlabel('Time (ns)', fontsize=9)
    ax.set_ylabel('$I_{input}$ (mA)', fontsize=9)
    ax.set_facecolor('#F5F5F5')
    ax.grid(True, alpha=0.3, linewidth=0.5)

    # Create time array
    t_input = np.linspace(0, 25, 1000)

    # Input A (Logic state 1)
    IA = np.zeros_like(t_input)
    mask_A = (t_input >= 5) & (t_input <= 10)
    IA[mask_A] = 8 if A == 1 else -8

    # Input B (Logic state 2)
    IB = np.zeros_like(t_input)
    mask_B = (t_input >= 5) & (t_input <= 10)
    IB[mask_B] = 8 if B == 1 else -8

    # Plot with offset
    ax.plot(t_input, IA, color='#E74C3C', linewidth=1.2)
    ax.text(22, 4, f'Logic state 1', fontsize=8, ha='right')

    ax.plot(t_input, IB - 12, color='#E74C3C', linewidth=1.2)
    ax.text(22, -8, f'Logic state 2', fontsize=8, ha='right')

    ax.set_xlim(0, 25)
    ax.set_ylim(-20, 12)
    ax.set_yticks([0, -12])
    ax.tick_params(labelsize=8)

    # ============ Bottom-Right: Output signals ============
    ax = axes[1, 1]
    ax.set_title('Output signals', fontsize=10, pad=8)
    ax.set_xlabel('Time (ns)', fontsize=9)
    ax.set_ylabel('$I_{output}$ (mA)', fontsize=9)
    ax.set_facecolor('#F5F5F5')
    ax.grid(True, alpha=0.3, linewidth=0.5)

    # Output from Device 3 (AND/CARRY) and Device 4 (XOR/SUM)
    t_out = np.linspace(0, 25, 1000)

    # Device 3: AND output (appears around t=10-15ns)
    if 3 in devices_data:
        data3 = devices_data[3]
        t3 = data3[:, 0] * 1e9
        mz3 = data3[:, 3]

        # Simplified output signal
        out3 = np.zeros_like(t_out)
        mask3 = (t_out >= 10) & (t_out <= 20)
        # Determine output based on final mz
        if len(mz3) > 0:
            carry = 1 if mz3[-1] > 0 else 0
            out3[mask3] = 8 if carry == 1 else -8

        ax.plot(t_out, out3, color='#E74C3C', linewidth=1.2)
        ax.text(22, 4, f'Device 3: AND', fontsize=8, ha='right')

    # Device 4: XOR output (appears around t=15-20ns)
    if 4 in devices_data:
        data4 = devices_data[4]
        t4 = data4[:, 0] * 1e9
        mz4 = data4[:, 3]

        out4 = np.zeros_like(t_out)
        mask4 = (t_out >= 15) & (t_out <= 25)
        if len(mz4) > 0:
            sum_out = 1 if mz4[-1] > 0 else 0
            out4[mask4] = 8 if sum_out == 1 else -8

        ax.plot(t_out, out4 - 12, color='#E74C3C', linewidth=1.2)
        ax.text(22, -8, f'Logic state 1', fontsize=8, ha='right')

    ax.set_xlim(0, 25)
    ax.set_ylim(-20, 12)
    ax.set_yticks([0, -12])
    ax.tick_params(labelsize=8)

    # Adjust layout
    plt.tight_layout(rect=[0, 0, 1, 0.96])

    # Save
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
        print(f"[Saved] {save_path}")

    plt.close()

def main():
    """Generate waveforms for all 4 input combinations"""

    print("\n" + "="*70)
    print("Generating Paper-Style Waveforms")
    print("="*70)

    # Test cases
    test_cases = [
        (0, 0),
        (0, 1),
        (1, 0),
        (1, 1)
    ]

    for A, B in test_cases:
        print(f"\nGenerating waveform for A={A}, B={B}...")

        # Mumax3 results
        work_dir = "./tmp/mumax3"
        save_path = f"./results/mumax3/A{A}B{B}_waveform.png"

        plot_paper_style_waveforms(work_dir, A, B, mode='mumax3', save_path=save_path)

    print("\n" + "="*70)
    print("Complete!")
    print("="*70)
    print("\nGenerated files:")
    for A, B in test_cases:
        print(f"  results/mumax3/A{A}B{B}_waveform.png")
    print()

if __name__ == '__main__':
    main()
