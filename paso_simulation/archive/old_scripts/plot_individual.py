#!/usr/bin/env python3
"""
Generate individual plots for each test case in NAND/NOR logic gates
"""
import pandas as pd
import matplotlib.pyplot as plt
import argparse
import os

def plot_test_case(table_file, test_num, start_time, end_time, expected_output,
                   gate_type, input_label, current_mA, output_file):
    """
    Plot a single test case

    Args:
        table_file: Path to table.txt
        test_num: Test case number (1-4)
        start_time: Start time in ns
        end_time: End time in ns
        expected_output: Expected output (0 or 1)
        gate_type: "NAND" or "NOR"
        input_label: Input combination (e.g., "00", "01", "10", "11")
        current_mA: Current in mA
        output_file: Output PNG filename
    """
    # Read data
    df = pd.read_csv(table_file, sep='\t', skiprows=1,
                     names=['t', 'mx', 'my', 'mz', 'mx_avg', 'my_avg', 'mz_avg'])

    # Convert time to ns
    df['t_ns'] = df['t'] * 1e9

    # Filter data for this test case
    mask = (df['t_ns'] >= start_time) & (df['t_ns'] <= end_time)
    test_data = df[mask].copy()

    # Shift time to start from 0
    test_data['t_rel'] = test_data['t_ns'] - start_time

    # Create figure
    fig, ax = plt.subplots(figsize=(10, 6))

    # Plot magnetization
    ax.plot(test_data['t_rel'], test_data['mz'], 'b-', linewidth=2, label='m.z')

    # Add reference lines
    ax.axhline(y=0.9, color='g', linestyle='--', alpha=0.7, label='State 1 threshold (+0.9)')
    ax.axhline(y=-0.9, color='r', linestyle='--', alpha=0.7, label='State 0 threshold (-0.9)')
    ax.axhline(y=0, color='gray', linestyle='-', alpha=0.3)

    # Get final m.z value
    final_mz = test_data['mz'].iloc[-1]

    # Determine if test passed
    if expected_output == 1:
        passed = final_mz > 0.9
        expected_str = "Output = 1 (m.z > 0.9)"
    else:
        passed = final_mz < -0.9
        expected_str = "Output = 0 (m.z < -0.9)"

    status_str = "PASS" if passed else "FAIL"

    # Add title with test information
    title = f'{gate_type} Gate - Test {test_num}: Input {input_label} ({current_mA}mA)\n'
    title += f'Expected: {expected_str} | Final: m.z = {final_mz:.6f} {status_str}'
    ax.set_title(title, fontsize=12, fontweight='bold')

    ax.set_xlabel('Time (ns)', fontsize=11)
    ax.set_ylabel('Magnetization m.z', fontsize=11)
    ax.set_ylim(-1.1, 1.1)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='best', fontsize=9)

    plt.tight_layout()
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    plt.close()

    print(f'  Generated: {output_file}')
    return passed, final_mz

def main():
    parser = argparse.ArgumentParser(description='Plot individual test cases')
    parser.add_argument('gate', choices=['nand', 'nor'], help='Gate type')
    args = parser.parse_args()

    gate_type = args.gate.upper()
    gate_lower = args.gate.lower()

    # Define test parameters
    if gate_type == 'NAND':
        table_file = 'paso_nand_logic.out/table.txt'
        test_cases = [
            # (test_num, start_ns, end_ns, expected_output, input_label, current_mA)
            (1, 0.0, 1.5, 1, "00", 0),
            (2, 1.5, 3.0, 1, "01", 8),
            (3, 3.0, 4.5, 1, "10", 8),
            (4, 4.5, 6.0, 0, "11", 16),
        ]
    else:  # NOR
        table_file = 'paso_nor_logic.out/table.txt'
        test_cases = [
            (1, 0.0, 1.5, 1, "00", 0),
            (2, 1.5, 3.0, 0, "01", 8),
            (3, 3.0, 4.5, 0, "10", 8),
            (4, 4.5, 6.0, 0, "11", 16),
        ]

    print(f'\n{"="*60}')
    print(f'Generating individual plots for {gate_type} gate')
    print(f'{"="*60}')

    # Generate plots for each test case
    results = []
    for test_num, start, end, expected, input_label, current in test_cases:
        output_file = f'paso_{gate_lower}_test{test_num}_{input_label}.png'
        passed, final_mz = plot_test_case(
            table_file, test_num, start, end, expected,
            gate_type, input_label, current, output_file
        )
        results.append((test_num, input_label, current, expected, final_mz, passed))

    # Print summary
    print(f'\n{"="*60}')
    print(f'{gate_type} Gate Test Summary:')
    print(f'{"="*60}')
    for test_num, input_label, current, expected, final_mz, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f'Test {test_num} ({input_label}, {current:2d}mA): '
              f'Expected={expected}, Final m.z={final_mz:+.6f} {status}')

    # Count passes
    total = len(results)
    passed_count = sum(1 for r in results if r[5])
    print(f'\nTotal: {passed_count}/{total} tests passed')
    print(f'{"="*60}\n')

if __name__ == '__main__':
    main()
