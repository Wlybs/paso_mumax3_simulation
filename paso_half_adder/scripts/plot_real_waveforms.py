#!/usr/bin/env python3
"""
绘制真实的物理响应波形
使用Mumax3计算的mz(t)时间序列数据，而不是理想化的方波电流
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
import os

rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False

def load_table_data(table_path):
    """加载table.txt文件"""
    if not os.path.exists(table_path):
        return None

    data = []
    with open(table_path, 'r') as f:
        for line in f:
            if line.startswith('#'):
                continue
            values = line.strip().split()
            if len(values) >= 4:
                data.append([float(v) for v in values[:4]])
    return np.array(data)

def plot_realistic_waveforms_combined(work_dir, A, B, save_path=None):
    """
    绘制真实的物理波形（4张子图）

    Args:
        work_dir: Mumax3工作目录
        A, B: 输入值
        save_path: 保存路径
    """

    # 加载所有器件的数据
    devices_data = {}
    for i in range(1, 5):
        # 查找最新的输出文件
        pattern = f"dev{i}_*.out"
        import glob
        out_dirs = glob.glob(os.path.join(work_dir, pattern))
        if out_dirs:
            # 使用最新的
            latest = sorted(out_dirs)[-1]
            table_path = os.path.join(latest, "table.txt")
            data = load_table_data(table_path)
            if data is not None:
                devices_data[i] = data

    if not devices_data:
        print("[ERROR] 没有找到Mumax3输出数据")
        return

    # 创建图形
    fig = plt.figure(figsize=(16, 12))
    from matplotlib.gridspec import GridSpec
    gs = GridSpec(4, 1, figure=fig, hspace=0.3)

    # 标题
    fig.suptitle(f'PASO Half Adder: 真实物理响应波形 (A={A}, B={B}) [MUMAX3 真实动力学]',
                 fontsize=16, fontweight='bold')

    # === 子图1: 控制信号的磁化响应 ===
    ax1 = fig.add_subplot(gs[0])
    ax1.set_title('Control Phase: 器件磁化响应 mz(t)', fontsize=13, fontweight='bold')
    ax1.set_ylabel('磁化 mz', fontsize=11)
    ax1.axhline(y=0, color='k', linestyle='--', alpha=0.3, linewidth=0.8)
    ax1.axhline(y=1, color='g', linestyle=':', alpha=0.3, linewidth=0.8)
    ax1.axhline(y=-1, color='r', linestyle=':', alpha=0.3, linewidth=0.8)
    ax1.grid(True, alpha=0.3)

    colors = ['#FF6B6B', '#4ECDC4', '#FFD93D', '#A78BFA']
    labels = ['Device 1 (NAND)', 'Device 2 (NOR)', 'Device 3 (AND)', 'Device 4 (XOR)']

    # 绘制所有器件的控制阶段（前1.5ns）
    max_time = 0
    for i in range(1, 5):
        if i in devices_data:
            data = devices_data[i]
            t = data[:, 0] * 1e9  # 转换为ns
            mz = data[:, 3]
            # 只显示前1.5ns（控制阶段）
            mask = t <= 1.5
            ax1.plot(t[mask], mz[mask], color=colors[i-1], linewidth=2,
                    label=labels[i-1], alpha=0.8)
            max_time = max(max_time, t[mask][-1] if len(t[mask]) > 0 else 0)

    ax1.legend(loc='right', fontsize=9, framealpha=0.9)
    ax1.set_xlim(0, max(1.5, max_time))
    ax1.set_ylim(-1.2, 1.2)
    ax1.set_xlabel('时间 (ns)', fontsize=11)

    # === 子图2: 输入信号的磁化响应 ===
    ax2 = fig.add_subplot(gs[1])
    ax2.set_title('Input Phase: 器件磁化响应 mz(t)', fontsize=13, fontweight='bold')
    ax2.set_ylabel('磁化 mz', fontsize=11)
    ax2.axhline(y=0, color='k', linestyle='--', alpha=0.3, linewidth=0.8)
    ax2.axhline(y=1, color='g', linestyle=':', alpha=0.3, linewidth=0.8)
    ax2.axhline(y=-1, color='r', linestyle=':', alpha=0.3, linewidth=0.8)
    ax2.grid(True, alpha=0.3)

    # 绘制Dev1和Dev2的输入阶段（1.5-3ns）
    max_time = 0
    for i in [1, 2]:
        if i in devices_data:
            data = devices_data[i]
            t = data[:, 0] * 1e9
            mz = data[:, 3]
            mask = t >= 1.5
            ax2.plot(t[mask], mz[mask], color=colors[i-1], linewidth=2,
                    label=labels[i-1], alpha=0.8)
            max_time = max(max_time, t[mask][-1] if len(t[mask]) > 0 else 0)

    ax2.legend(loc='right', fontsize=9, framealpha=0.9)
    ax2.set_xlim(1.5, max(3.0, max_time))
    ax2.set_ylim(-1.2, 1.2)
    ax2.set_xlabel('时间 (ns)', fontsize=11)

    # === 子图3: 级联阶段 - Device 3 ===
    ax3 = fig.add_subplot(gs[2])
    ax3.set_title('Cascade Phase 1: Device 3 (AND) 磁化响应 mz(t)', fontsize=13, fontweight='bold')
    ax3.set_ylabel('磁化 mz', fontsize=11)
    ax3.axhline(y=0, color='k', linestyle='--', alpha=0.3, linewidth=0.8)
    ax3.axhline(y=1, color='g', linestyle=':', alpha=0.3, linewidth=0.8, label='CARRY=1')
    ax3.axhline(y=-1, color='r', linestyle=':', alpha=0.3, linewidth=0.8, label='CARRY=0')
    ax3.grid(True, alpha=0.3)

    if 3 in devices_data:
        data = devices_data[3]
        t = data[:, 0] * 1e9
        mz = data[:, 3]
        ax3.plot(t, mz, color=colors[2], linewidth=2.5, label=labels[2], alpha=0.9)
        ax3.set_xlim(0, t[-1])

    ax3.legend(loc='right', fontsize=9, framealpha=0.9)
    ax3.set_ylim(-1.2, 1.2)
    ax3.set_xlabel('时间 (ns)', fontsize=11)

    # === 子图4: 级联阶段 - Device 4 ===
    ax4 = fig.add_subplot(gs[3])
    ax4.set_title('Cascade Phase 2: Device 4 (XOR) 磁化响应 mz(t)', fontsize=13, fontweight='bold')
    ax4.set_ylabel('磁化 mz', fontsize=11)
    ax4.axhline(y=0, color='k', linestyle='--', alpha=0.3, linewidth=0.8)
    ax4.axhline(y=1, color='g', linestyle=':', alpha=0.3, linewidth=0.8, label='SUM=1')
    ax4.axhline(y=-1, color='r', linestyle=':', alpha=0.3, linewidth=0.8, label='SUM=0')
    ax4.grid(True, alpha=0.3)

    if 4 in devices_data:
        data = devices_data[4]
        t = data[:, 0] * 1e9
        mz = data[:, 3]
        ax4.plot(t, mz, color=colors[3], linewidth=2.5, label=labels[3], alpha=0.9)
        ax4.set_xlim(0, t[-1])

    ax4.legend(loc='right', fontsize=9, framealpha=0.9)
    ax4.set_ylim(-1.2, 1.2)
    ax4.set_xlabel('时间 (ns)', fontsize=11)

    # 添加最终结果标注
    if 3 in devices_data and 4 in devices_data:
        mz3_final = devices_data[3][-1, 3]
        mz4_final = devices_data[4][-1, 3]
        carry = 1 if mz3_final > 0 else 0
        sum_out = 1 if mz4_final > 0 else 0

        result_text = f'Input: A={A}, B={B} | Output: CARRY={carry}, SUM={sum_out}'
        fig.text(0.5, 0.02, result_text, ha='center', fontsize=12,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    plt.tight_layout(rect=[0, 0.03, 1, 0.97])

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"\n[保存] {save_path}")

    plt.close()

def plot_realistic_switching_details(work_dir, save_path=None):
    """
    绘制翻转过程的详细动力学（放大图）
    """
    # 加载数据
    devices_data = {}
    for i in range(1, 5):
        import glob
        pattern = f"dev{i}_*.out"
        out_dirs = glob.glob(os.path.join(work_dir, pattern))
        if out_dirs:
            latest = sorted(out_dirs)[-1]
            table_path = os.path.join(latest, "table.txt")
            data = load_table_data(table_path)
            if data is not None:
                devices_data[i] = data

    if not devices_data:
        print("[ERROR] 没有找到Mumax3输出数据")
        return

    # 创建放大图
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('磁化翻转过程细节 - 真实物理动力学', fontsize=15, fontweight='bold')

    colors = ['#FF6B6B', '#4ECDC4', '#FFD93D', '#A78BFA']

    # Device 1: 翻转过程
    if 1 in devices_data:
        ax = axes[0, 0]
        data = devices_data[1]
        t = data[:, 0] * 1e9
        mz = data[:, 3]
        mask = (t >= 1.5) & (t <= 2.5)
        ax.plot(t[mask], mz[mask], color=colors[0], linewidth=2.5)
        ax.axhline(y=0, color='k', linestyle='--', alpha=0.4)
        ax.set_xlabel('时间 (ns)', fontsize=11)
        ax.set_ylabel('mz', fontsize=11)
        ax.set_title('Device 1 (NAND): +1 → -1 翻转', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.text(0.05, 0.05, '注意过冲和振荡', transform=ax.transAxes,
               fontsize=10, bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.6))

    # Device 2: 翻转过程
    if 2 in devices_data:
        ax = axes[0, 1]
        data = devices_data[2]
        t = data[:, 0] * 1e9
        mz = data[:, 3]
        mask = (t >= 1.5) & (t <= 2.5)
        ax.plot(t[mask], mz[mask], color=colors[1], linewidth=2.5)
        ax.axhline(y=0, color='k', linestyle='--', alpha=0.4)
        ax.set_xlabel('时间 (ns)', fontsize=11)
        ax.set_ylabel('mz', fontsize=11)
        ax.set_title('Device 2 (NOR): -1 → -1 (保持)', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.text(0.05, 0.05, '中间态平台', transform=ax.transAxes,
               fontsize=10, bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.6))

    # Device 3: 翻转过程
    if 3 in devices_data:
        ax = axes[1, 0]
        data = devices_data[3]
        t = data[:, 0] * 1e9
        mz = data[:, 3]
        mask = (t >= 0.5) & (t <= 1.5)
        ax.plot(t[mask], mz[mask], color=colors[2], linewidth=2.5)
        ax.axhline(y=0, color='k', linestyle='--', alpha=0.4)
        ax.set_xlabel('时间 (ns)', fontsize=11)
        ax.set_ylabel('mz', fontsize=11)
        ax.set_title('Device 3 (AND): +0.3 → +1 翻转', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.text(0.05, 0.05, 'S型连续翻转', transform=ax.transAxes,
               fontsize=10, bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.6))

    # Device 4: 响应但未翻转
    if 4 in devices_data:
        ax = axes[1, 1]
        data = devices_data[4]
        t = data[:, 0] * 1e9
        mz = data[:, 3]
        mask = (t >= 0) & (t <= 1.0)
        ax.plot(t[mask], mz[mask], color=colors[3], linewidth=2.5)
        ax.axhline(y=0, color='k', linestyle='--', alpha=0.4)
        ax.set_xlabel('时间 (ns)', fontsize=11)
        ax.set_ylabel('mz', fontsize=11)
        ax.set_title('Device 4 (XOR): -1 → -1 (未翻转)', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.text(0.05, 0.05, '有磁化响应但未达到翻转阈值', transform=ax.transAxes,
               fontsize=10, bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.6))

    plt.tight_layout()

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"[保存] {save_path}")

    plt.close()

if __name__ == '__main__':
    work_dir = r"C:\Project\Paso_simulation\paso_half_adder\tmp\mumax3"

    print("\n" + "="*70)
    print("绘制真实物理响应波形")
    print("="*70)

    # 综合波形图
    plot_realistic_waveforms_combined(
        work_dir=work_dir,
        A=1, B=1,
        save_path=r"C:\Project\Paso_simulation\paso_half_adder\results\mumax3\A1B1_real_waveforms.png"
    )

    # 翻转细节图
    plot_realistic_switching_details(
        work_dir=work_dir,
        save_path=r"C:\Project\Paso_simulation\paso_half_adder\results\mumax3\switching_details.png"
    )

    print("\n完成！")
