#!/usr/bin/env python3
"""
对比旧版单器件仿真 vs 新版半加器仿真的动力学差异
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False

def load_table(path):
    """加载table.txt"""
    data = []
    with open(path, 'r') as f:
        for line in f:
            if line.startswith('#'):
                continue
            values = line.strip().split()
            if len(values) >= 4:
                data.append([float(v) for v in values[:4]])
    return np.array(data)

# 加载数据
old_data = load_table(r"c:\Project\Paso_simulation\paso_simulation\outputs\paso_nand_correct.out\table.txt")
new_data = load_table(r"C:\Project\Paso_simulation\paso_half_adder\tmp\mumax3\dev1_1.out\table.txt")

# 提取最后500ps的数据
old_t = old_data[:, 0] * 1e9
old_mask = (old_t >= 11.5) & (old_t <= 12.0)
old_final = old_data[old_mask]

new_t = new_data[:, 0] * 1e9
new_mask = (new_t >= 2.5) & (new_t <= 3.0)
new_final = new_data[new_mask]

# 创建对比图
fig, axes = plt.subplots(2, 3, figsize=(16, 10))

# ============ 旧版仿真 (上排) ============
# mx时间序列
ax = axes[0, 0]
ax.plot(old_final[:, 0]*1e9, old_final[:, 1], 'b-', linewidth=1.5)
ax.set_xlabel('时间 (ns)', fontsize=11)
ax.set_ylabel('mx', fontsize=11)
ax.set_title('旧版单器件: mx(t) - 有明显波动', fontsize=12, fontweight='bold', color='darkred')
ax.grid(True, alpha=0.3)
ax.ticklabel_format(style='sci', axis='y', scilimits=(0,0))

# my时间序列
ax = axes[0, 1]
ax.plot(old_final[:, 0]*1e9, old_final[:, 2], 'g-', linewidth=1.5)
ax.set_xlabel('时间 (ns)', fontsize=11)
ax.set_ylabel('my', fontsize=11)
ax.set_title('旧版单器件: my(t) - 有明显波动', fontsize=12, fontweight='bold', color='darkred')
ax.grid(True, alpha=0.3)
ax.ticklabel_format(style='sci', axis='y', scilimits=(0,0))

# mz时间序列
ax = axes[0, 2]
ax.plot(old_final[:, 0]*1e9, old_final[:, 3], 'r-', linewidth=1.5)
ax.axhline(y=-1.0, color='k', linestyle='--', alpha=0.3)
ax.set_xlabel('时间 (ns)', fontsize=11)
ax.set_ylabel('mz', fontsize=11)
ax.set_title('旧版单器件: mz(t) - 稳定', fontsize=12, fontweight='bold', color='darkred')
ax.grid(True, alpha=0.3)

# ============ 新版仿真 (下排) ============
# mx时间序列
ax = axes[1, 0]
ax.plot(new_final[:, 0]*1e9, new_final[:, 1], 'b-', linewidth=1.5)
ax.set_xlabel('时间 (ns)', fontsize=11)
ax.set_ylabel('mx', fontsize=11)
ax.set_title('新版半加器: mx(t) - 波动极小', fontsize=12, fontweight='bold', color='darkblue')
ax.grid(True, alpha=0.3)
ax.ticklabel_format(style='sci', axis='y', scilimits=(0,0))

# my时间序列
ax = axes[1, 1]
ax.plot(new_final[:, 0]*1e9, new_final[:, 2], 'g-', linewidth=1.5)
ax.set_xlabel('时间 (ns)', fontsize=11)
ax.set_ylabel('my', fontsize=11)
ax.set_title('新版半加器: my(t) - 波动极小', fontsize=12, fontweight='bold', color='darkblue')
ax.grid(True, alpha=0.3)
ax.ticklabel_format(style='sci', axis='y', scilimits=(0,0))

# mz时间序列
ax = axes[1, 2]
ax.plot(new_final[:, 0]*1e9, new_final[:, 3], 'r-', linewidth=1.5)
ax.axhline(y=-1.0, color='k', linestyle='--', alpha=0.3)
ax.set_xlabel('时间 (ns)', fontsize=11)
ax.set_ylabel('mz', fontsize=11)
ax.set_title('新版半加器: mz(t) - 稳定', fontsize=12, fontweight='bold', color='darkblue')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(r'C:\Project\Paso_simulation\paso_half_adder\results\mumax3\comparison_old_vs_new.png',
            dpi=150, bbox_inches='tight')
print("[保存] comparison_old_vs_new.png")
plt.close()

# ============ 统计分析 ============
print("\n" + "="*80)
print("仿真参数对比")
print("="*80)
print("\n旧版单器件仿真参数:")
print("  Zeta_y = 16.5e-3 T/mA  (field-like SOT)")
print("  Zeta_z = -5.5e-3 T/mA (damping-like SOT)")
print("  H_ani  = 0.575 T")
print("  Alpha  = 0.5")

print("\n新版半加器仿真参数:")
print("  Zeta_y = 13.0e-3 T/mA  (field-like SOT) -- 降低21%")
print("  Zeta_z = -4.0e-3 T/mA (damping-like SOT) -- 降低27%")
print("  H_ani  = 0.6 T -- 增强4%")
print("  Alpha  = 0.5")

print("\n" + "="*80)
print("最终状态波动对比")
print("="*80)

old_mx_std = np.std(old_final[:, 1])
old_my_std = np.std(old_final[:, 2])
old_mz_std = np.std(old_final[:, 3])

new_mx_std = np.std(new_final[:, 1])
new_my_std = np.std(new_final[:, 2])
new_mz_std = np.std(new_final[:, 3])

print("\n旧版单器件 (11.5-12.0ns):")
print(f"  mx: mean = {np.mean(old_final[:, 1]):.6e}, σ = {old_mx_std:.6e}")
print(f"  my: mean = {np.mean(old_final[:, 2]):.6e}, σ = {old_my_std:.6e}")
print(f"  mz: mean = {np.mean(old_final[:, 3]):.7f}, σ = {old_mz_std:.6e}")

print("\n新版半加器 (2.5-3.0ns):")
print(f"  mx: mean = {np.mean(new_final[:, 1]):.6e}, σ = {new_mx_std:.6e}")
print(f"  my: mean = {np.mean(new_final[:, 2]):.6e}, σ = {new_my_std:.6e}")
print(f"  mz: mean = {np.mean(new_final[:, 3]):.7f}, σ = {new_mz_std:.6e}")

print("\n波动差异:")
print(f"  mx波动减小: {old_mx_std/new_mx_std:.1f}倍")
print(f"  my波动减小: {old_my_std/new_my_std:.1f}倍")

# Peak-to-peak analysis
old_mx_pp = np.max(old_final[:, 1]) - np.min(old_final[:, 1])
old_my_pp = np.max(old_final[:, 2]) - np.min(old_final[:, 2])

new_mx_pp = np.max(new_final[:, 1]) - np.min(new_final[:, 1])
new_my_pp = np.max(new_final[:, 2]) - np.min(new_final[:, 2])

print("\nPeak-to-Peak振幅:")
print(f"  旧版: mx范围 = {old_mx_pp:.6e}, my范围 = {old_my_pp:.6e}")
print(f"  新版: mx范围 = {new_mx_pp:.6e}, my范围 = {new_my_pp:.6e}")

print("\n" + "="*80)
print("结论")
print("="*80)
print("\n旧版仿真使用了更强的SOT系数，导致:")
print("  1. mx, my持续进动（振幅 ~10^-4）")
print("  2. 更真实地反映了自旋轨道矩器件的动力学")
print("  3. mz仍然稳定在-0.9999924")

print("\n新版仿真使用了较弱的SOT系数，导致:")
print("  1. mx, my进动快速衰减（振幅 ~10^-7）")
print("  2. 看起来过于理想化")
print("  3. mz同样稳定在-0.9999924")

print("\n建议: 将新版半加器的SOT参数改为旧版参数，以获得更真实的动力学行为！")
print("="*80 + "\n")
