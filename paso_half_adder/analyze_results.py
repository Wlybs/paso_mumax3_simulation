#!/usr/bin/env python3
"""
分析仿真结果
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "scripts"))

from analyze_dynamics import plot_magnetization_dynamics, plot_trajectory_3d
from compare_simulations import plot_realistic_waveforms_combined

def main():
    """分析最近的仿真结果"""

    print("\n" + "="*70)
    print("Analyzing Simulation Results")
    print("="*70)

    # 分析动力学
    print("\n[1/3] Analyzing magnetization dynamics...")
    plot_magnetization_dynamics()

    # 3D轨迹
    print("\n[2/3] Plotting 3D trajectory...")
    plot_trajectory_3d()

    # 对比分析
    print("\n[3/3] Comparison analysis...")
    # 添加对比分析代码

    print("\n" + "="*70)
    print("Analysis Complete!")
    print("="*70)
    print("\nCheck: results/mumax3/*.png")

if __name__ == '__main__':
    main()
