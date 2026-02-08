#!/usr/bin/env python3
"""
Generate figures in the style of Fig 4.C, D, E from Science Advances paper
Visualize PASO logic gate operation with truth tables and magnetization states
"""
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import numpy as np

def read_simulation_data(table_file):
    """Read mumax3 simulation results"""
    df = pd.read_csv(table_file, sep='\t', skiprows=1,
                     names=['t', 'mx', 'my', 'mz', 'mx_avg', 'my_avg', 'mz_avg'])
    df['t_ns'] = df['t'] * 1e9
    return df

def get_final_states(df, test_times):
    """Extract final magnetization states for each test"""
    states = []
    for t_ns in test_times:
        data = df[abs(df['t_ns'] - t_ns) < 0.01]
        if not data.empty:
            mz = data.iloc[-1]['mz']
            states.append(mz)
        else:
            states.append(np.nan)
    return states

def plot_fig4C_nand(df_nand, ax):
    """
    Fig 4.C style: NAND gate truth table with magnetization states
    """
    # Test times for NAND (4 tests at 1.5ns intervals)
    test_times = [1.5, 3.0, 4.5, 6.0]
    inputs = ['00', '01', '10', '11']
    currents = [0, 8, 8, 16]
    expected = [1, 1, 1, 0]

    states = get_final_states(df_nand, test_times)

    # Create truth table visualization
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-0.5, 5.5)
    ax.axis('off')

    # Title
    ax.text(2, 5.2, 'NAND Logic Gate', ha='center', va='center',
            fontsize=14, fontweight='bold')

    # Table headers
    headers = ['Input\n(A, B)', 'Current\n(mA)', 'Expected\nOutput', 'Final m.z', 'State']
    for i, header in enumerate(headers):
        ax.text(i, 4.5, header, ha='center', va='center',
                fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.5))

    # Table content
    for i, (inp, curr, exp, mz) in enumerate(zip(inputs, currents, expected, states)):
        y_pos = 3.5 - i

        # Input
        ax.text(0, y_pos, inp, ha='center', va='center', fontsize=11)

        # Current
        ax.text(1, y_pos, f'{curr}', ha='center', va='center', fontsize=11)

        # Expected output
        color_exp = 'skyblue' if exp == 1 else 'salmon'
        ax.text(2, y_pos, f'{exp}', ha='center', va='center', fontsize=11,
                bbox=dict(boxstyle='round', facecolor=color_exp, alpha=0.7))

        # Final m.z value
        ax.text(3, y_pos, f'{mz:+.3f}', ha='center', va='center', fontsize=10)

        # State visualization (color bar)
        state_val = 1 if mz > 0.5 else 0
        color_state = 'skyblue' if state_val == 1 else 'salmon'
        rect = mpatches.Rectangle((4-0.15, y_pos-0.3), 0.3, 0.6,
                                   facecolor=color_state, edgecolor='black', linewidth=1.5)
        ax.add_patch(rect)

        # Arrow showing magnetization direction
        arrow_dir = 1 if mz > 0 else -1
        ax.arrow(4, y_pos, 0, 0.2*arrow_dir, head_width=0.08, head_length=0.1,
                fc='black', ec='black', lw=1.5)

    # Legend
    ax.text(0.5, -0.2, 'State 1: +z (Blue)', ha='left', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='skyblue', alpha=0.7))
    ax.text(2.5, -0.2, 'State 0: -z (Red)', ha='left', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='salmon', alpha=0.7))

def plot_fig4D_nor(df_nor, ax):
    """
    Fig 4.D style: NOR gate truth table with magnetization states
    """
    # Test times for NOR (4 tests at 1.5ns intervals)
    test_times = [1.5, 3.0, 4.5, 6.0]
    inputs = ['00', '01', '10', '11']
    currents = [0, 8, 8, 16]
    expected = [1, 0, 0, 0]

    states = get_final_states(df_nor, test_times)

    # Create truth table visualization
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-0.5, 5.5)
    ax.axis('off')

    # Title
    ax.text(2, 5.2, 'NOR Logic Gate', ha='center', va='center',
            fontsize=14, fontweight='bold')

    # Table headers
    headers = ['Input\n(A, B)', 'Current\n(mA)', 'Expected\nOutput', 'Final m.z', 'State']
    for i, header in enumerate(headers):
        ax.text(i, 4.5, header, ha='center', va='center',
                fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.5))

    # Table content
    for i, (inp, curr, exp, mz) in enumerate(zip(inputs, currents, expected, states)):
        y_pos = 3.5 - i

        # Input
        ax.text(0, y_pos, inp, ha='center', va='center', fontsize=11)

        # Current
        ax.text(1, y_pos, f'{curr}', ha='center', va='center', fontsize=11)

        # Expected output
        color_exp = 'skyblue' if exp == 1 else 'salmon'
        ax.text(2, y_pos, f'{exp}', ha='center', va='center', fontsize=11,
                bbox=dict(boxstyle='round', facecolor=color_exp, alpha=0.7))

        # Final m.z value
        ax.text(3, y_pos, f'{mz:+.3f}', ha='center', va='center', fontsize=10)

        # State visualization (color bar)
        state_val = 1 if mz > 0.5 else 0
        color_state = 'skyblue' if state_val == 1 else 'salmon'
        rect = mpatches.Rectangle((4-0.15, y_pos-0.3), 0.3, 0.6,
                                   facecolor=color_state, edgecolor='black', linewidth=1.5)
        ax.add_patch(rect)

        # Arrow showing magnetization direction
        arrow_dir = 1 if mz > 0 else -1
        ax.arrow(4, y_pos, 0, 0.2*arrow_dir, head_width=0.08, head_length=0.1,
                fc='black', ec='black', lw=1.5)

    # Legend
    ax.text(0.5, -0.2, 'State 1: +z (Blue)', ha='left', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='skyblue', alpha=0.7))
    ax.text(2.5, -0.2, 'State 0: -z (Red)', ha='left', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='salmon', alpha=0.7))

def plot_fig4E_comparison(df_nand, df_nor, ax):
    """
    Fig 4.E style: Time evolution comparison of NAND and NOR
    """
    # Extract test segments
    test_segments = [
        ('00', 0, 1.5),
        ('01', 1.5, 3.0),
        ('10', 3.0, 4.5),
        ('11', 4.5, 6.0)
    ]

    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

    for i, (label, t_start, t_end) in enumerate(test_segments):
        # NAND data
        mask_nand = (df_nand['t_ns'] >= t_start) & (df_nand['t_ns'] <= t_end)
        data_nand = df_nand[mask_nand].copy()
        data_nand['t_rel'] = data_nand['t_ns'] - t_start

        # NOR data
        mask_nor = (df_nor['t_ns'] >= t_start) & (df_nor['t_ns'] <= t_end)
        data_nor = df_nor[mask_nor].copy()
        data_nor['t_rel'] = data_nor['t_ns'] - t_start

        # Offset for visualization
        offset = i * 2.0

        # Plot NAND (solid line)
        ax.plot(data_nand['t_rel'], data_nand['mz'] + offset,
                color=colors[i], linewidth=2, linestyle='-', label=f'{label} (NAND)' if i == 0 else '')

        # Plot NOR (dashed line)
        ax.plot(data_nor['t_rel'], data_nor['mz'] + offset,
                color=colors[i], linewidth=2, linestyle='--', label=f'{label} (NOR)' if i == 0 else '')

        # Add input label
        ax.text(-0.2, offset, f'Input\n{label}', ha='right', va='center',
                fontsize=9, fontweight='bold')

        # Add reference lines for this segment
        ax.axhline(y=offset + 0.9, color='gray', linestyle=':', alpha=0.3, linewidth=0.5)
        ax.axhline(y=offset - 0.9, color='gray', linestyle=':', alpha=0.3, linewidth=0.5)
        ax.axhline(y=offset, color='gray', linestyle='-', alpha=0.2, linewidth=0.5)

    ax.set_xlabel('Time (ns)', fontsize=11, fontweight='bold')
    ax.set_ylabel('Magnetization m.z (offset for clarity)', fontsize=11, fontweight='bold')
    ax.set_title('Time Evolution: NAND vs NOR', fontsize=12, fontweight='bold')
    ax.set_xlim(-0.3, 1.6)
    ax.set_ylim(-1.5, 7.5)
    ax.grid(True, alpha=0.2)

    # Custom legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color='black', linewidth=2, linestyle='-', label='NAND'),
        Line2D([0], [0], color='black', linewidth=2, linestyle='--', label='NOR'),
        mpatches.Patch(facecolor='skyblue', edgecolor='black', label='State 1 (+z)'),
        mpatches.Patch(facecolor='salmon', edgecolor='black', label='State 0 (-z)')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=9)

def main():
    # Read simulation data
    print('='*70)
    print('Generating Fig 4 Style Plots (C, D, E)')
    print('='*70)

    df_nand = read_simulation_data('paso_nand_logic.out/table.txt')
    df_nor = read_simulation_data('paso_nor_logic.out/table.txt')

    # Create figure with 3 subplots
    fig = plt.figure(figsize=(16, 5))
    gs = GridSpec(1, 3, figure=fig, wspace=0.3)

    ax_C = fig.add_subplot(gs[0, 0])
    ax_D = fig.add_subplot(gs[0, 1])
    ax_E = fig.add_subplot(gs[0, 2])

    # Generate each subplot
    print('\nGenerating Fig 4.C (NAND Truth Table)...')
    plot_fig4C_nand(df_nand, ax_C)

    print('Generating Fig 4.D (NOR Truth Table)...')
    plot_fig4D_nor(df_nor, ax_D)

    print('Generating Fig 4.E (Time Evolution Comparison)...')
    plot_fig4E_comparison(df_nand, df_nor, ax_E)

    # Add panel labels
    for ax, label in zip([ax_C, ax_D, ax_E], ['C', 'D', 'E']):
        ax.text(-0.15, 1.05, label, transform=ax.transAxes,
                fontsize=16, fontweight='bold', va='top', ha='right')

    # Overall title
    fig.suptitle('PASO Logic Gates: NAND and NOR Operations',
                 fontsize=14, fontweight='bold', y=0.98)

    # Save figure
    output_file = 'paso_fig4_CDE_style.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f'\nSaved: {output_file}')

    print('='*70)
    print('Fig 4 style plots generated successfully!')
    print('='*70)

if __name__ == '__main__':
    main()
