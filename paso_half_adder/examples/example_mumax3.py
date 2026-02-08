#!/usr/bin/env python3
"""
Example: Using Real Mumax3 Simulation
"""

from paso_half_adder import HalfAdderSimulation
import sys


def example_single_test_mumax3():
    """示例1：使用Mumax3模式测试单个输入"""
    print("\n" + "="*70)
    print("Example 1: Single Test with Mumax3")
    print("="*70)

    print("\n[Info] Creating simulation with Mumax3 mode...")
    print("[Warning] This will take several minutes to complete")

    try:
        sim = HalfAdderSimulation(mock_mode=False, work_dir="./tmp_mumax3")
    except ImportError as e:
        print(f"\n[ERROR] {e}")
        print("[Solution] Ensure mumax3_runner.py is present")
        return

    # 测试 A=1, B=1
    print("\n[Test] Running: A=1, B=1")
    print("[Expected] CARRY=1, SUM=0")

    carry, sum_out = sim.run_half_adder(A=1, B=1, verbose=True)

    print(f"\n[Result] CARRY={carry}, SUM={sum_out}")

    # 生成波形图
    print("\n[Info] Generating waveform plots...")
    sim.plot_waveforms(save_dir="results")

    print("\n[Complete] Check results/ for output plots")


def example_comparison():
    """示例2：对比MOCK和Mumax3结果"""
    print("\n" + "="*70)
    print("Example 2: MOCK vs Mumax3 Comparison")
    print("="*70)

    # MOCK模式
    print("\n[Step 1] Running MOCK simulation...")
    sim_mock = HalfAdderSimulation(mock_mode=True, work_dir="./tmp_mock")
    carry_mock, sum_mock = sim_mock.run_half_adder(A=1, B=1, verbose=False)
    print(f"[MOCK Result] CARRY={carry_mock}, SUM={sum_mock}")

    # Mumax3模式
    print("\n[Step 2] Running Mumax3 simulation (this will take ~5 min)...")
    try:
        sim_mumax = HalfAdderSimulation(mock_mode=False, work_dir="./tmp_mumax3")
        carry_mumax, sum_mumax = sim_mumax.run_half_adder(A=1, B=1, verbose=False)
        print(f"[Mumax3 Result] CARRY={carry_mumax}, SUM={sum_mumax}")

        # 对比
        print("\n[Comparison]")
        print(f"  CARRY: MOCK={carry_mock}, Mumax3={carry_mumax}")
        carry_match = "✓ MATCH" if carry_mock == carry_mumax else "✗ DIFFER"
        print(f"         Status: {carry_match}")

        print(f"  SUM:   MOCK={sum_mock}, Mumax3={sum_mumax}")
        sum_match = "✓ MATCH" if sum_mock == sum_mumax else "✗ DIFFER"
        print(f"         Status: {sum_match}")

    except Exception as e:
        print(f"\n[ERROR] Mumax3 failed: {e}")
        import traceback
        traceback.print_exc()


def example_batch_mumax3():
    """示例3：批量测试所有输入（警告：需要很长时间）"""
    print("\n" + "="*70)
    print("Example 3: Full Truth Table with Mumax3")
    print("="*70)

    print("\n[WARNING] This will run 4 full simulations")
    print("[WARNING] Estimated time: 20-40 minutes")

    response = input("\nContinue? (yes/no): ")
    if response.lower() != 'yes':
        print("[Cancelled]")
        return

    try:
        sim = HalfAdderSimulation(mock_mode=False, work_dir="./tmp_mumax3")

        test_cases = [
            (0, 0, 0, 0),
            (0, 1, 0, 1),
            (1, 0, 0, 1),
            (1, 1, 1, 0),
        ]

        results = []
        for i, (A, B, exp_carry, exp_sum) in enumerate(test_cases, 1):
            print(f"\n{'='*70}")
            print(f"Test {i}/4: A={A}, B={B}")
            print(f"{'='*70}")

            carry, sum_out = sim.run_half_adder(A, B, verbose=True)

            # 验证
            carry_ok = (carry == exp_carry)
            sum_ok = (sum_out == exp_sum)
            status = "PASS" if (carry_ok and sum_ok) else "FAIL"

            results.append({
                'A': A, 'B': B,
                'CARRY': carry, 'EXP_C': exp_carry,
                'SUM': sum_out, 'EXP_S': exp_sum,
                'Status': status
            })

            # 生成波形图
            sim.plot_waveforms(save_dir="results")

        # 总结
        print("\n" + "="*70)
        print("Results Summary")
        print("="*70)
        print(f"{'A':<3} {'B':<3} | {'CARRY':<6} {'Exp':<4} | {'SUM':<4} {'Exp':<4} | {'Status':<10}")
        print("-" * 70)

        for r in results:
            print(f"{r['A']:<3} {r['B']:<3} | {r['CARRY']:<6} {r['EXP_C']:<4} | "
                  f"{r['SUM']:<4} {r['EXP_S']:<4} | {r['Status']:<10}")

        passed = sum(1 for r in results if r['Status'] == 'PASS')
        print(f"\nTotal: {passed}/4 tests passed")
        print("="*70)

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()


def main():
    """主函数"""
    print("\n" + "="*70)
    print("PASO Half Adder - Mumax3 Examples")
    print("="*70)

    # 检查Mumax3是否可用
    import subprocess
    try:
        result = subprocess.run(['mumax3', '-v'],
                              capture_output=True, text=True, timeout=5)
        print(f"\n[OK] Mumax3 found: {result.stdout.strip()}")
    except FileNotFoundError:
        print("\n[ERROR] mumax3 not found in PATH")
        print("\nPlease install Mumax3:")
        print("  https://mumax.github.io/download/")
        sys.exit(1)

    # 选择示例
    print("\nAvailable examples:")
    print("  1. Single test with Mumax3 (~5 min)")
    print("  2. MOCK vs Mumax3 comparison (~5 min)")
    print("  3. Full truth table with Mumax3 (~20-40 min)")
    print("  q. Quit")

    while True:
        choice = input("\nSelect example (1/2/3/q): ").strip()

        if choice == '1':
            example_single_test_mumax3()
        elif choice == '2':
            example_comparison()
        elif choice == '3':
            example_batch_mumax3()
        elif choice.lower() == 'q':
            print("\n[Goodbye]")
            break
        else:
            print("[Invalid choice]")


if __name__ == '__main__':
    main()
