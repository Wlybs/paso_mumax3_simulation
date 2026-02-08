#!/usr/bin/env python3
"""
Test Mumax3 Integration with PASO Half Adder
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from paso_half_adder import HalfAdderSimulation


def test_single_device():
    """测试单个器件的Mumax3仿真"""
    print("\n" + "="*70)
    print("Test 1: Single Device Mumax3 Simulation")
    print("="*70)

    # 创建仿真对象（使用真实Mumax3）
    try:
        sim = HalfAdderSimulation(mock_mode=False, work_dir="./tmp_mumax3")
    except ImportError as e:
        print(f"\n[ERROR] {e}")
        print("[INFO] Please ensure mumax3_runner.py is in the same directory")
        return False

    print("\n[Test] Simulating Device 1 (NAND) with A=1, B=1")
    print("[Test] Expected: mz should flip from +1 to -1 (16mA input)")

    # 测试Dev1: NAND门，A=1, B=1 (16mA)
    try:
        mz = sim.run_single_device_mumax3(
            'dev1',
            {'IA': 8.0, 'IB': 8.0},
            initial_mz=1.0
        )

        print(f"\n[Result] Final mz = {mz:.4f}")
        print(f"[Result] Expected: mz < 0")
        status = "PASS" if mz < 0 else "FAIL"
        print(f"[Result] Status: {status}")

        return status == "PASS"

    except Exception as e:
        print(f"\n[ERROR] Simulation failed: {e}")
        return False


def test_half_adder_single():
    """测试单个输入组合的完整半加器"""
    print("\n" + "="*70)
    print("Test 2: Half Adder with Real Mumax3 (A=1, B=1)")
    print("="*70)

    try:
        sim = HalfAdderSimulation(mock_mode=False, work_dir="./tmp_mumax3")
    except ImportError as e:
        print(f"\n[ERROR] {e}")
        return False

    print("\n[Test] Running full half adder simulation")
    print("[Test] Input: A=1, B=1")
    print("[Test] Expected: CARRY=1, SUM=0")

    try:
        carry, sum_out = sim.run_half_adder(A=1, B=1, verbose=True)

        print(f"\n[Result] CARRY = {carry}")
        print(f"[Result] SUM   = {sum_out}")

        status = "PASS" if (carry == 1 and sum_out == 0) else "FAIL"
        print(f"[Result] Status: {status}")

        # 生成波形图
        print("\n[Info] Generating waveform plots...")
        sim.plot_waveforms(save_dir="results")

        return status == "PASS"

    except Exception as e:
        print(f"\n[ERROR] Simulation failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_comparison():
    """对比MOCK模式和Mumax3模式的结果"""
    print("\n" + "="*70)
    print("Test 3: MOCK vs Mumax3 Comparison")
    print("="*70)

    # MOCK模式
    print("\n[Running MOCK mode...]")
    sim_mock = HalfAdderSimulation(mock_mode=True, work_dir="./tmp_mock")
    carry_mock, sum_mock = sim_mock.run_half_adder(A=1, B=1, verbose=False)

    print(f"[MOCK] CARRY={carry_mock}, SUM={sum_mock}")

    # Mumax3模式
    print("\n[Running Mumax3 mode...]")
    try:
        sim_mumax = HalfAdderSimulation(mock_mode=False, work_dir="./tmp_mumax3")
        carry_mumax, sum_mumax = sim_mumax.run_half_adder(A=1, B=1, verbose=False)

        print(f"[Mumax3] CARRY={carry_mumax}, SUM={sum_mumax}")

        # 对比结果
        print(f"\n[Comparison]")
        print(f"  CARRY: MOCK={carry_mock}, Mumax3={carry_mumax} → {'MATCH' if carry_mock == carry_mumax else 'DIFFER'}")
        print(f"  SUM:   MOCK={sum_mock}, Mumax3={sum_mumax} → {'MATCH' if sum_mock == sum_mumax else 'DIFFER'}")

        match = (carry_mock == carry_mumax) and (sum_mock == sum_mumax)
        return match

    except Exception as e:
        print(f"\n[ERROR] Mumax3 simulation failed: {e}")
        return False


def main():
    """运行所有测试"""
    print("\n" + "="*70)
    print("PASO Half Adder: Mumax3 Integration Tests")
    print("="*70)

    # 检查mumax3是否可用
    import subprocess
    try:
        result = subprocess.run(['mumax3', '-v'], capture_output=True, text=True, timeout=5)
        print(f"\n[INFO] Mumax3 version: {result.stdout.strip()}")
    except FileNotFoundError:
        print("\n[WARNING] mumax3 not found in PATH")
        print("[WARNING] Tests will fail without Mumax3 installed")
        print("\nPlease install Mumax3 from: https://mumax.github.io/")
        return

    # 运行测试
    tests = [
        ("Single Device", test_single_device),
        ("Half Adder Single Test", test_half_adder_single),
        ("MOCK vs Mumax3 Comparison", test_comparison),
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*70}")
        print(f"Running: {test_name}")
        print(f"{'='*70}")

        try:
            passed = test_func()
            results.append((test_name, passed))
        except KeyboardInterrupt:
            print("\n\n[INFO] Tests interrupted by user")
            break
        except Exception as e:
            print(f"\n[ERROR] Test crashed: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))

    # 总结
    print("\n" + "="*70)
    print("Test Summary")
    print("="*70)

    for test_name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status} {test_name}")

    passed_count = sum(1 for _, p in results if p)
    total_count = len(results)
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    print("="*70)


if __name__ == '__main__':
    main()
