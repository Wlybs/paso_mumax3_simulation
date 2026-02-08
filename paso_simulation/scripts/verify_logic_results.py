#!/usr/bin/env python3
"""
Verify PASO logic gate simulation results
Check if final magnetization states match expected logic outputs
"""
import pandas as pd
import numpy as np

def verify_gate(gate_name, table_file, test_times, expected_outputs):
    """
    Verify logic gate results

    Args:
        gate_name: Name of the gate
        table_file: Path to simulation table.txt
        test_times: List of times (ns) to check final states
        expected_outputs: List of expected outputs (0 or 1)

    Returns:
        success_rate: Percentage of passed tests
    """
    print(f'\n{"="*70}')
    print(f'{gate_name} Gate Verification')
    print(f'{"="*70}')

    # Read data (table has duplicate columns, use first 4)
    df = pd.read_csv(table_file, sep='\t', skiprows=1, usecols=[0,1,2,3],
                     names=['t', 'mx', 'my', 'mz'])
    df['t_ns'] = df['t'] * 1e9

    passed = 0
    total = len(test_times)

    for i, (t_ns, expected) in enumerate(zip(test_times, expected_outputs)):
        # Find data just before target time (within 0.1ns before)
        # This avoids capturing data during the next test's input pulse
        data = df[(df['t_ns'] >= t_ns - 0.1) & (df['t_ns'] < t_ns)]

        if data.empty:
            print(f'Test {i+1}: No data found at t={t_ns}ns')
            print(f'  Available time range: {df["t_ns"].min():.3f} - {df["t_ns"].max():.3f} ns')
            continue

        mz_final = data.iloc[-1]['mz']
        actual_output = 1 if mz_final > 0 else 0

        status = 'PASS' if actual_output == expected else 'FAIL'
        if actual_output == expected:
            passed += 1

        print(f'Test {i+1}: mz = {mz_final:+.3f}, '
              f'Output = {actual_output}, Expected = {expected} [{status}]')

    success_rate = (passed / total) * 100
    print(f'\nResult: {passed}/{total} tests passed ({success_rate:.1f}%)')

    return success_rate

def main():
    print('='*70)
    print('PASO Logic Gates - Results Verification')
    print('Reset Current Architecture')
    print('='*70)

    # Test sequence: 00, 10, 01, 11
    # Each test: Reset(0.5ns) + Relax(1ns) + Input(0.5ns) + Relax(1ns) = 3ns
    test_times = [3.0, 6.0, 9.0, 12.0]

    # NAND truth table: outputs 0 only for input 11
    nand_expected = [1, 1, 1, 0]  # 00, 10, 01, 11
    nand_rate = verify_gate('NAND', 'outputs/paso_nand_correct.out/table.txt',
                            test_times, nand_expected)

    # NOR truth table: outputs 1 only for input 00
    nor_expected = [1, 0, 0, 0]  # 00, 10, 01, 11
    nor_rate = verify_gate('NOR', 'outputs/paso_nor_correct.out/table.txt',
                           test_times, nor_expected)

    # NOT gate: 8 tests (4 complete cycles)
    # Each test: Input(0.5ns) + Relax(1.0ns) = 1.5ns
    # Test sequence: 0,1,0,1,0,1,0,1
    # Expected outputs: 1,0,1,0,1,0,1,0 (NOT inverts)
    not_test_times = [1.5, 3.0, 4.5, 6.0, 7.5, 9.0, 10.5, 12.0]
    not_expected = [1, 0, 1, 0, 1, 0, 1, 0]
    not_rate = verify_gate('NOT', 'outputs/paso_not_correct.out/table.txt',
                          not_test_times, not_expected)

    # Summary
    print(f'\n{"="*70}')
    print('Overall Summary')
    print(f'{"="*70}')
    print(f'NAND: {nand_rate:.1f}% success')
    print(f'NOR:  {nor_rate:.1f}% success')
    print(f'NOT:  {not_rate:.1f}% success')

    overall_rate = (nand_rate + nor_rate + not_rate) / 3
    print(f'\nOverall: {overall_rate:.1f}% success')

    if overall_rate == 100.0:
        print('\nAll tests PASSED! Logic gates working correctly.')
    else:
        print('\nSome tests FAILED. Please review the results above.')

    print('='*70)

if __name__ == '__main__':
    main()
