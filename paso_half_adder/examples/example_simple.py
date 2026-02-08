#!/usr/bin/env python3
"""
Simple Usage Examples for PASO Half Adder
"""

from paso_half_adder import HalfAdderSimulation


def example_1():
    """Example 1: Test single input"""
    print("\n" + "="*60)
    print("Example 1: Single Input Test (A=1, B=1)")
    print("="*60)

    sim = HalfAdderSimulation(mock_mode=True)
    carry, sum_out = sim.run_half_adder(A=1, B=1, verbose=True)
    sim.plot_waveforms(save_dir="results")

    print(f"\nResult: CARRY={carry}, SUM={sum_out}")
    print(f"Expected: CARRY=1, SUM=0")
    print(f"Status: {'[PASS]' if (carry == 1 and sum_out == 0) else '[FAIL]'}")
    print(f"\n4 plots generated: A1B1_control_signals.png, A1B1_supply_signals.png,")
    print(f"                   A1B1_input_signals.png, A1B1_output_signals.png")


def example_2():
    """Example 2: Batch testing"""
    print("\n" + "="*60)
    print("Example 2: Batch Testing All Inputs")
    print("="*60)

    sim = HalfAdderSimulation(mock_mode=True)

    test_cases = [(0, 0, 0, 0), (0, 1, 0, 1), (1, 0, 0, 1), (1, 1, 1, 0)]

    print(f"\n{'A':<4} {'B':<4} {'CARRY':<8} {'SUM':<8} {'Status':<10}")
    print("-" * 60)

    for A, B, exp_c, exp_s in test_cases:
        carry, sum_out = sim.run_half_adder(A, B, verbose=False)
        status = "[PASS]" if (carry == exp_c and sum_out == exp_s) else "[FAIL]"
        print(f"{A:<4} {B:<4} {carry:<8} {sum_out:<8} {status:<10}")


def example_3():
    """Example 3: Waveform analysis"""
    print("\n" + "="*60)
    print("Example 3: Waveform Data Analysis")
    print("="*60)

    sim = HalfAdderSimulation(mock_mode=True)
    sim.run_half_adder(A=0, B=1, verbose=False)

    waveforms = sim.generate_waveforms()

    print(f"\nTime range: {sim.time[0]:.2f} - {sim.time[-1]:.2f} ns")
    print(f"Data points: {len(sim.time)}")

    # Analyze output currents
    I_out_dev3 = waveforms['I_out_dev3']
    I_out_dev4 = waveforms['I_out_dev4']

    # Find non-zero regions for Device 3 (CARRY)
    nonzero_dev3 = (I_out_dev3 != 0)
    if nonzero_dev3.any():
        start_idx = nonzero_dev3.argmax()
        end_idx = len(I_out_dev3) - nonzero_dev3[::-1].argmax() - 1
        I_out3_value = I_out_dev3[start_idx]
        print(f"\nDevice 3 (CARRY) output: {I_out3_value:.1f} mA at {sim.time[start_idx]:.2f}-{sim.time[end_idx]:.2f} ns")
    else:
        print(f"\nDevice 3 (CARRY) output: 0 mA (no output)")

    # Find non-zero regions for Device 4 (SUM)
    nonzero_dev4 = (I_out_dev4 != 0)
    if nonzero_dev4.any():
        start_idx = nonzero_dev4.argmax()
        end_idx = len(I_out_dev4) - nonzero_dev4[::-1].argmax() - 1
        I_out4_value = I_out_dev4[start_idx]
        print(f"Device 4 (SUM) output: {I_out4_value:.1f} mA at {sim.time[start_idx]:.2f}-{sim.time[end_idx]:.2f} ns")


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("PASO Half Adder - Simple Examples")
    print("="*70)

    example_1()
    example_2()
    example_3()

    print("\n" + "="*70)
    print("All examples completed!")
    print("="*70)
    print("\nGenerated files in results/:")
    print("  - A1B1_control_signals.png (4 subplots: Device1-4 control currents)")
    print("  - A1B1_supply_signals.png (4 subplots: Device1-4 supply currents)")
    print("  - A1B1_input_signals.png (2 subplots: IA and IB)")
    print("  - A1B1_output_signals.png (2 subplots: Device3 and Device4 outputs)")
    print("\n")


if __name__ == '__main__':
    main()
