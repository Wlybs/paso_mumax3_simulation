#!/usr/bin/env python3
"""
Test Combined Waveform Plot (MOCK Mode - Fast)
"""

from paso_half_adder import HalfAdderSimulation


def test_combined_plot_mock():
    """测试合并波形图功能（MOCK模式，快速）"""
    print("\n" + "="*70)
    print("Testing Combined Waveform Plot (MOCK Mode)")
    print("="*70)

    # 创建MOCK模式仿真
    sim = HalfAdderSimulation(mock_mode=True, work_dir="./tmp/mock")

    # 测试所有4个输入组合
    test_cases = [
        (0, 0, 0, 0),
        (0, 1, 0, 1),
        (1, 0, 0, 1),
        (1, 1, 1, 0),
    ]

    print("\n[Running tests...]")
    for A, B, exp_carry, exp_sum in test_cases:
        print(f"\n  Test: A={A}, B={B}")

        # 运行仿真
        carry, sum_out = sim.run_half_adder(A, B, verbose=False)

        # 验证
        status = "PASS" if (carry == exp_carry and sum_out == exp_sum) else "FAIL"
        print(f"    Result: CARRY={carry}, SUM={sum_out} [{status}]")

        # 生成合并波形图
        save_path = f"results/mock/A{A}B{B}_combined.png"
        sim.plot_waveforms_combined(save_path=save_path)

    print("\n" + "="*70)
    print("Test Complete!")
    print("="*70)
    print("\nGenerated files:")
    print("  results/mock/A0B0_combined.png")
    print("  results/mock/A0B1_combined.png")
    print("  results/mock/A1B0_combined.png")
    print("  results/mock/A1B1_combined.png")
    print("\nEach file contains all 4 signal types in one plot:")
    print("  - Row 1: Control signals (all 4 devices)")
    print("  - Row 2: Supply signals (all 4 devices)")
    print("  - Row 3: Input signals (IA, IB)")
    print("  - Row 4: Output signals (Device 3, Device 4)")
    print()


if __name__ == '__main__':
    test_combined_plot_mock()
