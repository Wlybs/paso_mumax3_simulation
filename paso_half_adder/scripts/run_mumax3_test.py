#!/usr/bin/env python3
"""
Quick Mumax3 Test - Run single test with combined waveform plot
"""

import sys
import subprocess
from paso_half_adder import HalfAdderSimulation


def check_mumax3():
    """检查Mumax3是否可用"""
    try:
        result = subprocess.run(['mumax3', '-v'],
                              capture_output=True, text=True, timeout=5)
        print(f"[OK] Mumax3 found: {result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print("\n[ERROR] mumax3 not found in PATH")
        print("\nPlease install Mumax3:")
        print("  Download: https://mumax.github.io/download/")
        print("  Add to PATH or install system-wide")
        return False


def run_single_test():
    """运行单个Mumax3测试"""
    print("\n" + "="*70)
    print("PASO Half Adder - Mumax3 Test (A=1, B=1)")
    print("="*70)

    # 检查Mumax3
    if not check_mumax3():
        return False

    print("\n[Info] This will take approximately 5-10 minutes")
    print("[Info] Creating simulation with Mumax3 mode...")

    try:
        # 创建仿真对象（Mumax3模式）
        sim = HalfAdderSimulation(mock_mode=False, work_dir="./tmp/mumax3")

        # 运行测试 A=1, B=1
        print("\n[Step 1/3] Running Mumax3 simulation for A=1, B=1...")
        print("  Expected: CARRY=1, SUM=0")

        carry, sum_out = sim.run_half_adder(A=1, B=1, verbose=True)

        print(f"\n[Result] CARRY={carry}, SUM={sum_out}")

        # 验证
        if carry == 1 and sum_out == 0:
            print("[Status] PASS - Results match expected values!")
        else:
            print("[Status] FAIL - Results do not match!")
            print(f"  Expected: CARRY=1, SUM=0")
            print(f"  Got:      CARRY={carry}, SUM={sum_out}")

        # 生成分离的波形图
        print("\n[Step 2/3] Generating separate waveform plots...")
        sim.plot_waveforms(save_dir="results/mumax3")

        # 生成合并的波形图
        print("\n[Step 3/3] Generating combined waveform plot...")
        sim.plot_waveforms_combined(save_path="results/mumax3/A1B1_combined.png")

        print("\n" + "="*70)
        print("Test Complete!")
        print("="*70)
        print("\nGenerated files:")
        print("  results/mumax3/A1B1_control_signals.png")
        print("  results/mumax3/A1B1_supply_signals.png")
        print("  results/mumax3/A1B1_input_signals.png")
        print("  results/mumax3/A1B1_output_signals.png")
        print("  results/mumax3/A1B1_combined.png         <-- NEW!")
        print("\nMumax3 simulation data:")
        print("  tmp/mumax3/*.out/ (table.txt, final_m.ovf, etc.)")
        print()

        return True

    except ImportError as e:
        print(f"\n[ERROR] {e}")
        print("[Solution] Ensure mumax3_runner.py is present")
        return False
    except Exception as e:
        print(f"\n[ERROR] Simulation failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    success = run_single_test()

    if success:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()
