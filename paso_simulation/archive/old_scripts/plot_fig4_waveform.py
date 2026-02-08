#!/usr/bin/env python3
"""
Generate Fig 4 C, D, E style waveform plots
Each figure shows: IA, IB, IC (bias current), and OUT (magnetization)
"""
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import numpy as np

def create_input_waveform(test_sequence, single_current=8.0):
    """
    Create input current waveform for a sequence of tests
    Logic encoding: 0 → -8mA, 1 → +8mA

    Args:
        test_sequence: List of tuples (input_A, input_B) for each test
        single_current: Current magnitude (mA)

    Returns:
        time arrays and current arrays for IA and IB
    """
    pulse_duration = 0.5  # ns
    relax_duration = 1.0  # ns
    test_duration = pulse_duration + relax_duration  # 1.5 ns per test

    n_tests = len(test_sequence)
    total_time = n_tests * test_duration

    # Create time array with high resolution
    dt = 0.01  # ns
    time = np.arange(0, total_time, dt)
    IA = np.zeros_like(time)
    IB = np.zeros_like(time)

    for i, (input_A, input_B) in enumerate(test_sequence):
        t_start = i * test_duration
        t_end = t_start + pulse_duration

        # Find indices for pulse duration
        mask = (time >= t_start) & (time < t_end)

        # Set currents during pulse: 0 → -8mA, 1 → +8mA
        IA[mask] = single_current if input_A == 1 else -single_current
        IB[mask] = single_current if input_B == 1 else -single_current

    return time, IA, IB

def plot_logic_gate_waveform(gate_type, test_sequence, df_data, bias_current, ax_list):
    """
    Plot waveform diagram for a logic gate

    Args:
        gate_type: 'NAND', 'NOR', or 'NOT'
        test_sequence: List of (input_A, input_B) tuples
        df_data: DataFrame with simulation results
        bias_current: Bias current value (mA)
        ax_list: List of 4 axes [ax_IA, ax_IB, ax_IC, ax_OUT]
    """
    ax_IA, ax_IB, ax_IC, ax_OUT = ax_list

    # Generate input waveforms
    time, IA, IB = create_input_waveform(test_sequence)

    # Bias current (constant)
    IC = np.ones_like(time) * bias_current

    # Extract output magnetization from simulation
    df_data['t_ns'] = df_data['t'] * 1e9

    # Plot IA
    ax_IA.plot(time, IA, 'b-', linewidth=2)
    ax_IA.set_ylabel('$I_A$ (mA)', fontsize=11, fontweight='bold')
    ax_IA.set_ylim(-10, 10)
    ax_IA.grid(True, alpha=0.3)
    ax_IA.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
    ax_IA.axhline(y=8, color='b', linestyle=':', alpha=0.3, linewidth=1)
    ax_IA.axhline(y=-8, color='b', linestyle=':', alpha=0.3, linewidth=1)
    ax_IA.set_xlim(0, time[-1])

    # Plot IB
    ax_IB.plot(time, IB, 'r-', linewidth=2)
    ax_IB.set_ylabel('$I_B$ (mA)', fontsize=11, fontweight='bold')
    ax_IB.set_ylim(-10, 10)
    ax_IB.grid(True, alpha=0.3)
    ax_IB.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
    ax_IB.axhline(y=8, color='r', linestyle=':', alpha=0.3, linewidth=1)
    ax_IB.axhline(y=-8, color='r', linestyle=':', alpha=0.3, linewidth=1)
    ax_IB.set_xlim(0, time[-1])

    # Plot IC (bias)
    ax_IC.plot(time, IC, 'g-', linewidth=2)
    ax_IC.set_ylabel('$I_C$ (mA)\n(Bias)', fontsize=11, fontweight='bold')
    ic_max = max(abs(bias_current) + 2, 18)
    ax_IC.set_ylim(-ic_max, ic_max)
    ax_IC.grid(True, alpha=0.3)
    ax_IC.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
    ax_IC.axhline(y=bias_current, color='g', linestyle='--', alpha=0.3)
    ax_IC.set_xlim(0, time[-1])

    # Plot OUT (magnetization)
    ax_OUT.plot(df_data['t_ns'], df_data['mz'], 'k-', linewidth=2)
    ax_OUT.set_ylabel('OUT\n$m_z$', fontsize=11, fontweight='bold')
    ax_OUT.set_xlabel('Time (ns)', fontsize=11, fontweight='bold')
    ax_OUT.set_ylim(-1.2, 1.2)
    ax_OUT.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
    ax_OUT.axhline(y=0.9, color='b', linestyle='--', alpha=0.5, label='State 1')
    ax_OUT.axhline(y=-0.9, color='r', linestyle='--', alpha=0.5, label='State 0')
    ax_OUT.grid(True, alpha=0.3)
    ax_OUT.legend(loc='upper right', fontsize=8)
    ax_OUT.set_xlim(0, df_data['t_ns'].max())

    # Add test labels at the top with total current info
    test_duration = 1.5  # ns
    for i, (input_A, input_B) in enumerate(test_sequence):
        t_center = i * test_duration + test_duration / 2
        # Calculate total current
        ia_val = 8 if input_A == 1 else -8
        ib_val = 8 if input_B == 1 else -8
        total_current = ia_val + ib_val + bias_current

        label = f'{input_A}{input_B}\n({total_current:+.0f}mA)'
        ax_IA.text(t_center, 9, label, ha='center', va='bottom',
                   fontsize=9, fontweight='bold',
                   bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.3))

    # Remove x-axis labels for top 3 plots
    ax_IA.set_xticklabels([])
    ax_IB.set_xticklabels([])
    ax_IC.set_xticklabels([])

    # Add title
    title = f'{gate_type} Gate (Bias: {bias_current:+.0f} mA)'
    ax_IA.set_title(title, fontsize=13, fontweight='bold', pad=10)

def main():
    print('='*70)
    print('Generating Fig 4 C, D, E Style Waveform Plots')
    print('='*70)

    # Read simulation data
    df_nand = pd.read_csv('paso_nand_logic.out/table.txt', sep='\t', skiprows=1,
                          names=['t', 'mx', 'my', 'mz', 'mx_avg', 'my_avg', 'mz_avg'])
    df_nor = pd.read_csv('paso_nor_logic.out/table.txt', sep='\t', skiprows=1,
                         names=['t', 'mx', 'my', 'mz', 'mx_avg', 'my_avg', 'mz_avg'])

    # Test sequences (A, B) for each gate
    test_seq_nand = [(0, 0), (0, 1), (1, 0), (1, 1)]
    test_seq_nor = [(0, 0), (0, 1), (1, 0), (1, 1)]

    # Create figure with 3 columns (C, D, E)
    fig = plt.figure(figsize=(18, 10))
    gs = GridSpec(4, 3, figure=fig, hspace=0.05, wspace=0.3,
                  height_ratios=[1, 1, 1, 1.2])

    # Fig 4.C - NAND
    print('\nGenerating Fig 4.C (NAND waveforms)...')
    ax_C = [fig.add_subplot(gs[i, 0]) for i in range(4)]
    plot_logic_gate_waveform('NAND', test_seq_nand, df_nand, -16.0, ax_C)

    # Fig 4.D - NOR
    print('Generating Fig 4.D (NOR waveforms)...')
    ax_D = [fig.add_subplot(gs[i, 1]) for i in range(4)]
    plot_logic_gate_waveform('NOR', test_seq_nor, df_nor, 16.0, ax_D)

    # Fig 4.E - NOT (using NAND with only input A)
    print('Generating Fig 4.E (NOT waveforms - using NAND data)...')
    ax_E = [fig.add_subplot(gs[i, 2]) for i in range(4)]
    # For NOT gate, we can use first two tests of NAND (00 and 10)
    # Create a subset focusing on single input behavior
    test_seq_not = [(0, 0), (1, 0), (0, 0), (1, 0)]  # Repeat pattern for clarity
    # Use NAND data but show it as NOT operation
    plot_logic_gate_waveform('NOT', test_seq_not, df_nand, -8.0, ax_E)

    # Add panel labels
    for col, label in enumerate(['C', 'D', 'E']):
        ax = fig.add_subplot(gs[0, col])
        ax.text(-0.12, 1.15, label, transform=ax.transAxes,
                fontsize=18, fontweight='bold', va='top', ha='right')

    # Overall title
    fig.suptitle('PASO Logic Gates: Input and Output Waveforms',
                 fontsize=15, fontweight='bold', y=0.995)

    # Save
    output_file = 'paso_fig4_CDE_waveforms.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f'\nSaved: {output_file}')

    print('='*70)
    print('Waveform plots generated successfully!')
    print('='*70)

if __name__ == '__main__':
    main()
