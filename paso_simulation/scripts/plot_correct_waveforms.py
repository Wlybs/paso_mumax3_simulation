#!/usr/bin/env python3
"""
Generate waveform plots for NAND, NOR, and NOT gates
with Reset Current Architecture

Each gate shows 4 subplots:
  - IA: Input current A
  - IB: Input current B
  - IC: Reset current
  - OUT: Magnetization mz

Time sequence for each test:
  1. Reset phase (IC applied for 0.5ns)
  2. Relax (1.0ns)
  3. Input phase (IA+IB applied for 0.5ns)
  4. Relax (1.0ns)
Total: 3.0ns per test
"""
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import numpy as np

def create_waveforms_with_reset(test_sequence, IC_reset, gate_type):
    """
    Create current waveforms with reset-then-input architecture

    Args:
        test_sequence: List of (input_A, input_B) tuples
        IC_reset: Reset current value (mA)
        gate_type: 'NAND', 'NOR', or 'NOT'

    Returns:
        time, IA, IB, IC arrays
    """
    pulse_duration = 0.5  # ns
    relax_duration = 1.0  # ns

    # NOT gate has no reset phase, so test duration is shorter
    if gate_type == 'NOT':
        test_duration = pulse_duration + relax_duration  # 1.5 ns per test
    else:
        test_duration = 2 * (pulse_duration + relax_duration)  # 3.0 ns per test

    n_tests = len(test_sequence)
    total_time = n_tests * test_duration

    # High resolution time array
    dt = 0.01  # ns
    time = np.arange(0, total_time, dt)
    IA = np.zeros_like(time)
    IB = np.zeros_like(time)
    IC = np.zeros_like(time)

    for i, (input_A, input_B) in enumerate(test_sequence):
        t_start = i * test_duration

        if gate_type == 'NOT':
            # NOT gate: no reset, direct input
            # Input phase: 0.0 - 0.5ns
            t_input_start = t_start
            t_input_end = t_start + pulse_duration
            mask_input = (time >= t_input_start) & (time < t_input_end)

            # Set IA, IB: 0 → -8mA, 1 → +8mA
            IA[mask_input] = 8.0 if input_A == 1 else -8.0
            IB[mask_input] = 8.0 if input_B == 1 else -8.0
        else:
            # NAND/NOR: reset-then-input architecture
            # Reset phase: 0.0 - 0.5ns
            t_reset_start = t_start
            t_reset_end = t_start + pulse_duration
            mask_reset = (time >= t_reset_start) & (time < t_reset_end)
            IC[mask_reset] = IC_reset

            # Input phase: 1.5 - 2.0ns
            t_input_start = t_start + pulse_duration + relax_duration
            t_input_end = t_input_start + pulse_duration
            mask_input = (time >= t_input_start) & (time < t_input_end)

            # Set IA, IB: 0 → -8mA, 1 → +8mA
            IA[mask_input] = 8.0 if input_A == 1 else -8.0
            IB[mask_input] = 8.0 if input_B == 1 else -8.0

    return time, IA, IB, IC

def plot_gate_waveforms(gate_name, test_sequence, df, IC_reset, ax_list):
    """
    Plot waveforms for one logic gate

    Args:
        gate_name: 'NAND', 'NOR', or 'NOT'
        test_sequence: List of (input_A, input_B) tuples
        df: Simulation data DataFrame
        IC_reset: Reset current value
        ax_list: List of 4 axes [IA, IB, IC, OUT]
    """
    ax_IA, ax_IB, ax_IC, ax_OUT = ax_list

    # Generate waveforms
    time, IA, IB, IC = create_waveforms_with_reset(test_sequence, IC_reset, gate_name)

    # Extract simulation magnetization
    df['t_ns'] = df['t'] * 1e9

    # Plot IA
    ax_IA.plot(time, IA, 'b-', linewidth=3, alpha=0.8)  # Thicker line, more visible
    ax_IA.set_ylabel('$I_A$ (mA)', fontsize=11, fontweight='bold')
    ax_IA.set_ylim(-10, 10)
    ax_IA.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
    ax_IA.axhline(y=0, color='k', linestyle='-', linewidth=0.8)
    ax_IA.axhline(y=8, color='gray', linestyle=':', alpha=0.4, linewidth=1)
    ax_IA.axhline(y=-8, color='gray', linestyle=':', alpha=0.4, linewidth=1)
    ax_IA.set_xlim(0, time[-1])
    ax_IA.set_facecolor('white')  # Ensure white background

    # Plot IB
    ax_IB.plot(time, IB, 'r-', linewidth=3, alpha=0.8)  # Thicker line, more visible
    ax_IB.set_ylabel('$I_B$ (mA)', fontsize=11, fontweight='bold')
    ax_IB.set_ylim(-10, 10)
    ax_IB.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
    ax_IB.axhline(y=0, color='k', linestyle='-', linewidth=0.8)
    ax_IB.axhline(y=8, color='gray', linestyle=':', alpha=0.4, linewidth=1)
    ax_IB.axhline(y=-8, color='gray', linestyle=':', alpha=0.4, linewidth=1)
    ax_IB.set_xlim(0, time[-1])
    ax_IB.set_facecolor('white')  # Ensure white background

    # Plot IC (reset current)
    ax_IC.plot(time, IC, 'g-', linewidth=3, alpha=0.8)  # Thicker line, more visible
    ax_IC.set_ylabel('$I_C$ (mA)\\n(Reset)', fontsize=11, fontweight='bold')
    ic_max = max(abs(IC_reset) + 2, 18) if IC_reset != 0 else 2
    ax_IC.set_ylim(-ic_max, ic_max)
    ax_IC.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
    ax_IC.axhline(y=0, color='k', linestyle='-', linewidth=0.8)
    if IC_reset != 0:
        ax_IC.axhline(y=IC_reset, color='gray', linestyle=':', alpha=0.4, linewidth=1)
    ax_IC.set_xlim(0, time[-1])
    ax_IC.set_facecolor('white')  # Ensure white background

    # Plot OUT (magnetization)
    ax_OUT.plot(df['t_ns'], df['mz'], 'k-', linewidth=2)
    ax_OUT.set_ylabel('OUT\\n$m_z$', fontsize=11, fontweight='bold')
    ax_OUT.set_xlabel('Time (ns)', fontsize=11, fontweight='bold')
    ax_OUT.set_ylim(-1.2, 1.2)
    ax_OUT.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
    ax_OUT.axhline(y=0.9, color='b', linestyle='--', alpha=0.5, label='State 1')
    ax_OUT.axhline(y=-0.9, color='r', linestyle='--', alpha=0.5, label='State 0')
    ax_OUT.grid(True, alpha=0.3)
    ax_OUT.legend(loc='upper right', fontsize=8)
    ax_OUT.set_xlim(0, df['t_ns'].max())

    # Test labels removed per user request

    # Remove x-labels for top 3 plots
    ax_IA.set_xticklabels([])
    ax_IB.set_xticklabels([])
    ax_IC.set_xticklabels([])

    # Title
    title = f'{gate_name} Gate (IC = {IC_reset:+.0f} mA)'
    ax_IA.set_title(title, fontsize=13, fontweight='bold', pad=10)

def main():
    print('='*70)
    print('Generating Waveform Plots for PASO Logic Gates')
    print('Reset Current Architecture')
    print('='*70)

    # Read simulation data
    try:
        df_nand = pd.read_csv('outputs/paso_nand_correct.out/table.txt', sep='\t', skiprows=1,
                              usecols=[0, 1, 2, 3], names=['t', 'mx', 'my', 'mz'])
        df_nor = pd.read_csv('outputs/paso_nor_correct.out/table.txt', sep='\t', skiprows=1,
                             usecols=[0, 1, 2, 3], names=['t', 'mx', 'my', 'mz'])
        df_not = pd.read_csv('outputs/paso_not_correct.out/table.txt', sep='\t', skiprows=1,
                            usecols=[0, 1, 2, 3], names=['t', 'mx', 'my', 'mz'])
    except Exception as e:
        print(f'Error reading data files: {e}')
        print('Please ensure simulations have completed successfully.')
        return

    # Test sequences
    test_seq_nand = [(0, 0), (1, 0), (0, 1), (1, 1)]  # 00, 10, 01, 11
    test_seq_nor = [(0, 0), (1, 0), (0, 1), (1, 1)]   # 00, 10, 01, 11
    test_seq_not = [(0, 0), (1, 1), (0, 0), (1, 1), (0, 0), (1, 1), (0, 0), (1, 1)]  # 4 cycles, 8 tests (IA=IB)

    # Create figure
    fig = plt.figure(figsize=(18, 10))
    gs = GridSpec(4, 3, figure=fig, hspace=0.05, wspace=0.3,
                  height_ratios=[1, 1, 1, 1.2])

    # NAND Gate
    print('\\nGenerating NAND waveforms...')
    ax_nand = [fig.add_subplot(gs[i, 0]) for i in range(4)]
    plot_gate_waveforms('NAND', test_seq_nand, df_nand, -16.0, ax_nand)

    # NOR Gate
    print('Generating NOR waveforms...')
    ax_nor = [fig.add_subplot(gs[i, 1]) for i in range(4)]
    plot_gate_waveforms('NOR', test_seq_nor, df_nor, 16.0, ax_nor)

    # NOT Gate
    print('Generating NOT waveforms...')
    ax_not = [fig.add_subplot(gs[i, 2]) for i in range(4)]
    plot_gate_waveforms('NOT', test_seq_not, df_not, 0.0, ax_not)

    # Add panel labels (use existing axes instead of creating new ones)
    for col, label, ax_list in zip([0, 1, 2], ['A', 'B', 'C'], [ax_nand, ax_nor, ax_not]):
        # Add label to the first (top) axis of each column
        ax_list[0].text(-0.12, 1.15, label, transform=ax_list[0].transAxes,
                        fontsize=18, fontweight='bold', va='top', ha='right')

    # Overall title
    fig.suptitle('PASO Logic Gates: Reset-then-Input Architecture',
                 fontsize=15, fontweight='bold', y=0.995)

    # Save
    output_file = 'results/paso_correct_waveforms.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f'\\nSaved: {output_file}')

    print('='*70)
    print('Waveform plots generated successfully!')
    print('='*70)

if __name__ == '__main__':
    main()
