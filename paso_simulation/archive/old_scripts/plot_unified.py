#!/usr/bin/env python3
"""
Generate plots for unified logic gate with bias currents
"""
import pandas as pd
import matplotlib.pyplot as plt

def plot_unified_gate(table_file, gate_type, test_cases, start_offset=0):
    """
    Plot all test cases for a gate type

    Args:
        table_file: Path to table.txt
        gate_type: "NAND" or "NOR"
        test_cases: List of (test_num, start_ns, end_ns, expected, input_label, effective_mA, bias_mA)
        start_offset: Time offset in ns
    """
    df = pd.read_csv(table_file, sep='\t', skiprows=1,
                     names=['t', 'mx', 'my', 'mz', 'mx_avg', 'my_avg', 'mz_avg'])
    df['t_ns'] = df['t'] * 1e9

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()

    results = []

    for idx, (test_num, start, end, expected, input_label, eff_mA, bias_mA) in enumerate(test_cases):
        ax = axes[idx]

        # Filter data
        mask = (df['t_ns'] >= start) & (df['t_ns'] <= end)
        test_data = df[mask].copy()
        test_data['t_rel'] = test_data['t_ns'] - start

        # Plot
        ax.plot(test_data['t_rel'], test_data['mz'], 'b-', linewidth=2)
        ax.axhline(y=0.9, color='g', linestyle='--', alpha=0.7, linewidth=1)
        ax.axhline(y=-0.9, color='r', linestyle='--', alpha=0.7, linewidth=1)
        ax.axhline(y=0, color='gray', linestyle='-', alpha=0.3, linewidth=0.5)

        # Get final value
        final_mz = test_data['mz'].iloc[-1]
        passed = (final_mz > 0.9) if expected == 1 else (final_mz < -0.9)
        status = 'PASS' if passed else 'FAIL'

        # Title
        title = f'{gate_type} Test {test_num}: Input {input_label}\n'
        title += f'Effective Current: {eff_mA:+d}mA (Bias: {bias_mA:+d}mA)\n'
        title += f'Result: m.z={final_mz:.4f} [{status}]'
        ax.set_title(title, fontsize=10, fontweight='bold')

        ax.set_xlabel('Time (ns)', fontsize=9)
        ax.set_ylabel('Magnetization m.z', fontsize=9)
        ax.set_ylim(-1.1, 1.1)
        ax.grid(True, alpha=0.3)

        results.append((test_num, input_label, eff_mA, final_mz, passed))

    # Overall title
    bias_str = f'{test_cases[0][6]:+d}mA'
    fig.suptitle(f'{gate_type} Gate with Bias Current {bias_str}\n' +
                 f'Device: H_ani=0.575T, SOT=16.5/-5.5 mT/mA',
                 fontsize=13, fontweight='bold')

    plt.tight_layout(rect=[0, 0, 1, 0.96])

    output_file = f'paso_unified_{gate_type.lower()}.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    plt.close()

    print(f'  Generated: {output_file}')
    return results

def main():
    table_file = 'paso_unified_logic.out/table.txt'

    print('='*70)
    print('Generating Unified Logic Gate Plots')
    print('='*70)

    # NAND test cases (bias = -4mA)
    nand_cases = [
        # (test, start_ns, end_ns, expected, label, effective_mA, bias_mA)
        (1, 0.0, 1.5, 1, "00", -4, -4),
        (2, 1.5, 3.0, 1, "01", 4, -4),
        (3, 3.0, 4.5, 1, "10", 4, -4),
        (4, 4.5, 6.0, 0, "11", 12, -4),
    ]

    print('\nNAND Gate (Negative Bias = -4mA):')
    nand_results = plot_unified_gate(table_file, 'NAND', nand_cases)

    # NOR test cases (bias = +4mA)
    nor_cases = [
        (1, 6.0, 7.5, 1, "00", 4, 4),
        (2, 7.5, 9.0, 0, "01", 12, 4),
        (3, 9.0, 10.5, 0, "10", 12, 4),
        (4, 10.5, 12.0, 0, "11", 20, 4),
    ]

    print('\nNOR Gate (Positive Bias = +4mA):')
    nor_results = plot_unified_gate(table_file, 'NOR', nor_cases, start_offset=6.0)

    # Summary
    print('\n' + '='*70)
    print('Summary:')
    print('='*70)

    print('\nNAND Results:')
    for test_num, label, eff_mA, final_mz, passed in nand_results:
        status = 'PASS' if passed else 'FAIL'
        print(f'  Test {test_num} ({label}, {eff_mA:+3d}mA): m.z={final_mz:+.6f} [{status}]')

    print('\nNOR Results:')
    for test_num, label, eff_mA, final_mz, passed in nor_results:
        status = 'PASS' if passed else 'FAIL'
        print(f'  Test {test_num} ({label}, {eff_mA:+3d}mA): m.z={final_mz:+.6f} [{status}]')

    nand_passed = sum(1 for r in nand_results if r[4])
    nor_passed = sum(1 for r in nor_results if r[4])

    print(f'\nNAND: {nand_passed}/4 tests passed')
    print(f'NOR:  {nor_passed}/4 tests passed')
    print(f'Total: {nand_passed + nor_passed}/8 tests passed')
    print('='*70)

if __name__ == '__main__':
    main()
