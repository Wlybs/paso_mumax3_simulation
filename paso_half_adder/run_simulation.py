#!/usr/bin/env python3
"""
PASO Half Adder ����������
"""

import sys
from pathlib import Path

# 添加src和scripts到路径
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from paso_half_adder import HalfAdderSimulation

def main():
    """���е������԰���"""

    print("="*70)
    print("PASO Half Adder - Mumax3 Simulation")
    print("="*70)

    # �����������
    sim = HalfAdderSimulation(mock_mode=False, work_dir="./tmp/mumax3")

    # ���в��� A=1, B=1
    print("\nRunning: A=1, B=1")
    print("Expected: CARRY=1, SUM=0")

    carry, sum_out = sim.run_half_adder(A=1, B=1, verbose=True)

    print(f"\nResult: CARRY={carry}, SUM={sum_out}")

    # ���ɲ���ͼ
    print("\nGenerating waveforms...")
    from scripts.plot_real_waveforms import plot_realistic_waveforms_combined

    plot_realistic_waveforms_combined(
        work_dir="./tmp/mumax3",
        A=1, B=1,
        save_path="./results/mumax3/waveforms.png"
    )

    print("\nDone!")
    print("Results saved to: results/mumax3/")

if __name__ == '__main__':
    main()
