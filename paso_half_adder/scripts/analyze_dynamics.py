#!/usr/bin/env python3
"""
分析Mumax3仿真中的磁化动力学
Analyze magnetization dynamics from Mumax3 simulation
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams

# 设置字体支持中文
rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False

def load_table_data(table_path):
    """读取table.txt文件"""
    data = []
    with open(table_path, 'r') as f:
        for line in f:
            if line.startswith('#'):
                continue
            values = line.strip().split()
            if len(values) >= 4:
                data.append([float(v) for v in values[:4]])
    return np.array(data)

def plot_magnetization_dynamics():
    """绘制磁化动力学图"""

    # 读取Dev1的数据
    table_path = r"C:\Project\Paso_simulation\paso_half_adder\tmp\mumax3\dev1_1.out\table.txt"
    data = load_table_data(table_path)

    t = data[:, 0] * 1e9  # 转换为ns
    mx = data[:, 1]
    my = data[:, 2]
    mz = data[:, 3]

    # 创建图形
    fig, axes = plt.subplots(3, 1, figsize=(12, 10))

    # === 子图1: 完整时间范围 ===
    ax1 = axes[0]
    ax1.plot(t, mz, 'b-', linewidth=1.5, label='mz')
    ax1.axhline(y=0, color='k', linestyle='--', alpha=0.3)
    ax1.axvline(x=0.5, color='r', linestyle='--', alpha=0.5, label='控制电流结束')
    ax1.axvline(x=1.5, color='g', linestyle='--', alpha=0.5, label='输入电流开始')
    ax1.axvline(x=2.0, color='orange', linestyle='--', alpha=0.5, label='输入电流结束')
    ax1.set_xlabel('时间 (ns)', fontsize=12)
    ax1.set_ylabel('磁化强度 mz', fontsize=12)
    ax1.set_title('Dev1 (NAND) 磁化动力学 - 完整时间', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc='best')
    ax1.set_ylim(-1.2, 1.2)

    # === 子图2: 翻转过程放大 (0-1ns) ===
    ax2 = axes[1]
    mask1 = t <= 1.0
    ax2.plot(t[mask1], mz[mask1], 'b-', linewidth=2, label='mz')
    ax2.axhline(y=0, color='k', linestyle='--', alpha=0.3)
    ax2.axvline(x=0.5, color='r', linestyle='--', alpha=0.5, label='控制电流结束 (500ps)')
    ax2.set_xlabel('时间 (ns)', fontsize=12)
    ax2.set_ylabel('磁化强度 mz', fontsize=12)
    ax2.set_title('翻转过程放大图 (0-1ns) - 控制电流阶段', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc='best')

    # 标注关键点
    idx_500ps = np.argmin(np.abs(t - 0.5))
    idx_1000ps = np.argmin(np.abs(t - 1.0))
    ax2.plot(t[idx_500ps], mz[idx_500ps], 'ro', markersize=8, label=f'500ps: mz={mz[idx_500ps]:.3f}')
    ax2.plot(t[idx_1000ps], mz[idx_1000ps], 'go', markersize=8, label=f'1000ps: mz={mz[idx_1000ps]:.3f}')
    ax2.legend(loc='best')

    # === 子图3: 最终稳定状态 (2.5-3.0ns) ===
    ax3 = axes[2]
    mask2 = t >= 2.5
    ax3.plot(t[mask2], mz[mask2], 'b-', linewidth=2, label='mz')
    ax3.axhline(y=-1.0, color='r', linestyle='--', alpha=0.5, label='理想值 -1')
    ax3.set_xlabel('时间 (ns)', fontsize=12)
    ax3.set_ylabel('磁化强度 mz', fontsize=12)
    ax3.set_title('最终稳定状态 (2.5-3.0ns) - 无明显波动', fontsize=14, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.legend(loc='best')
    ax3.set_ylim(-1.001, -0.999)

    # 添加文字说明
    final_mz = mz[-1]
    stability = np.std(mz[mask2])
    textstr = f'最终值: mz = {final_mz:.7f}\n稳定性: σ = {stability:.2e}'
    ax3.text(0.02, 0.05, textstr, transform=ax3.transAxes, fontsize=11,
             verticalalignment='bottom', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.tight_layout()
    plt.savefig(r'C:\Project\Paso_simulation\paso_half_adder\results\mumax3\magnetization_dynamics_analysis.png',
                dpi=150, bbox_inches='tight')
    print("\n[保存] magnetization_dynamics_analysis.png")
    plt.close()

    # === 计算统计信息 ===
    print("\n" + "="*70)
    print("磁化动力学分析")
    print("="*70)
    print(f"\n初始状态 (t=0):        mz = {mz[0]:.6f}")
    print(f"控制电流后 (t=0.5ns):  mz = {mz[idx_500ps]:.6f}")
    print(f"第一次弛豫后 (t=1.0ns): mz = {mz[idx_1000ps]:.6f}")
    print(f"最终状态 (t=3.0ns):    mz = {mz[-1]:.7f}")
    print(f"\n最终状态稳定性: σ = {stability:.2e}")
    print(f"与理想值-1的偏差: Δmz = {abs(mz[-1] + 1.0):.2e}")

    # 分析是否有振荡
    final_window = mz[mask2]
    max_variation = np.max(final_window) - np.min(final_window)
    print(f"\n最终500ps内的最大变化: {max_variation:.2e}")

    if max_variation < 1e-5:
        print("\n[结论] 最终状态非常稳定，无明显波动")
    else:
        print("\n[结论] 最终状态存在微小波动")

    print("\n" + "="*70)

    return data

def plot_trajectory_3d():
    """绘制3D磁化轨迹"""
    table_path = r"C:\Project\Paso_simulation\paso_half_adder\tmp\mumax3\dev1_1.out\table.txt"
    data = load_table_data(table_path)

    t = data[:, 0] * 1e9
    mx = data[:, 1]
    my = data[:, 2]
    mz = data[:, 3]

    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')

    # 绘制轨迹，按时间着色
    scatter = ax.scatter(mx, my, mz, c=t, cmap='viridis', s=2, alpha=0.6)

    # 标记起点和终点
    ax.scatter(mx[0], my[0], mz[0], color='green', s=100, marker='o', label='起点 (+1)')
    ax.scatter(mx[-1], my[-1], mz[-1], color='red', s=100, marker='s', label='终点 (-1)')

    ax.set_xlabel('mx', fontsize=12)
    ax.set_ylabel('my', fontsize=12)
    ax.set_zlabel('mz', fontsize=12)
    ax.set_title('磁化翻转轨迹 (3D)', fontsize=14, fontweight='bold')

    # 添加colorbar
    cbar = plt.colorbar(scatter, ax=ax, pad=0.1, shrink=0.8)
    cbar.set_label('时间 (ns)', rotation=270, labelpad=20)

    ax.legend(loc='best')
    plt.tight_layout()
    plt.savefig(r'C:\Project\Paso_simulation\paso_half_adder\results\mumax3\magnetization_trajectory_3d.png',
                dpi=150, bbox_inches='tight')
    print("[保存] magnetization_trajectory_3d.png")
    plt.close()

if __name__ == '__main__':
    print("\n开始分析磁化动力学...")
    plot_magnetization_dynamics()
    plot_trajectory_3d()
    print("\n分析完成!")
