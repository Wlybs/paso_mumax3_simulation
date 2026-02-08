#!/usr/bin/env python3
"""
PASO半加器使用示例

演示如何使用HalfAdderSimulation类进行各种测试
"""

from paso_half_adder import HalfAdderSimulation


def example_1_single_test():
    """示例1: 测试单个输入组合"""
    print("\n" + "="*60)
    print("示例1: 测试单个输入组合 (A=1, B=1)")
    print("="*60)

    # 创建仿真对象
    sim = HalfAdderSimulation(mock_mode=True)

    # 运行测试
    carry, sum_out = sim.run_half_adder(A=1, B=1, verbose=True)

    # 生成波形图（4张独立的图片）
    sim.plot_waveforms(save_dir="results")

    # 验证结果
    expected_carry = 1
    expected_sum = 0

    print(f"\n结果验证:")
    print(f"  CARRY: {carry} (expected: {expected_carry}) {'[OK]' if carry == expected_carry else '[FAIL]'}")
    print(f"  SUM:   {sum_out} (expected: {expected_sum}) {'[OK]' if sum_out == expected_sum else '[FAIL]'}")


def example_2_batch_test():
    """示例2: 批量测试所有输入组合"""
    print("\n" + "="*60)
    print("示例2: 批量测试所有输入组合")
    print("="*60)

    sim = HalfAdderSimulation(mock_mode=True)

    # 测试所有组合
    test_cases = [
        (0, 0, 0, 0),  # A, B, Expected_CARRY, Expected_SUM
        (0, 1, 0, 1),
        (1, 0, 0, 1),
        (1, 1, 1, 0),
    ]

    print(f"\n{'A':<4} {'B':<4} {'CARRY':<8} {'SUM':<8} {'Status':<8}")
    print("-" * 60)

    for A, B, exp_c, exp_s in test_cases:
        carry, sum_out = sim.run_half_adder(A, B, verbose=False)

        status = "[PASS]" if (carry == exp_c and sum_out == exp_s) else "[FAIL]"
        print(f"{A:<4} {B:<4} {carry:<8} {sum_out:<8} {status:<8}")


def example_3_custom_timing():
    """示例3: 自定义时序参数"""
    print("\n" + "="*60)
    print("示例3: 自定义时序参数（加速版）")
    print("="*60)

    # 创建仿真对象
    sim = HalfAdderSimulation(mock_mode=True)

    # 修改时序参数（缩短总时间）
    print("\n原始配置:")
    print(f"  总时长: {sim.total_time} ns")
    print(f"  时间分辨率: {sim.dt} ns")

    # 调整为更短的时序
    sim.total_time = 15.0  # 从25ns缩短到15ns
    sim.time = sim.time[:int(15.0/sim.dt)]  # 更新时间数组

    # 调整phase时间（按比例缩放）
    scale = 15.0 / 25.0
    for phase in sim.phases:
        phase.t_start *= scale
        phase.t_end *= scale

    for dev_key in sim.devices:
        dev = sim.devices[dev_key]
        dev.supply_time = (dev.supply_time[0] * scale,
                          dev.supply_time[1] * scale)

    print("\n新配置:")
    print(f"  总时长: {sim.total_time} ns")
    print(f"  Phase 1: {sim.phases[0].t_start}-{sim.phases[0].t_end} ns")

    # 运行测试
    carry, sum_out = sim.run_half_adder(A=1, B=0, verbose=False)
    sim.plot_waveforms(save_dir="results")

    print(f"\n结果: CARRY={carry}, SUM={sum_out}")
    print("波形图已保存到: results/A1B0_*.png (4张图片)")


def example_4_waveform_analysis():
    """示例4: 波形数据分析"""
    print("\n" + "="*60)
    print("示例4: 波形数据分析")
    print("="*60)

    sim = HalfAdderSimulation(mock_mode=True)

    # 运行测试
    sim.run_half_adder(A=0, B=1, verbose=False)

    # 获取波形数据
    waveforms = sim.generate_waveforms()

    print("\n波形统计:")
    print(f"  时间范围: {sim.time[0]:.2f} - {sim.time[-1]:.2f} ns")
    print(f"  数据点数: {len(sim.time)}")

    # 分析Device 3 (CARRY) 输出电流
    I_out_dev3 = waveforms['I_out_dev3']
    nonzero_dev3 = (I_out_dev3 != 0)
    if nonzero_dev3.any():
        start_idx = nonzero_dev3.argmax()
        end_idx = len(I_out_dev3) - nonzero_dev3[::-1].argmax() - 1
        I_out3_value = I_out_dev3[start_idx]
        print(f"\nDevice 3 (CARRY) 输出: {I_out3_value:.1f} mA")
        print(f"  输出时间: {sim.time[start_idx]:.2f}-{sim.time[end_idx]:.2f} ns")
    else:
        print(f"\nDevice 3 (CARRY) 输出: 0 mA (无输出)")

    # 分析Device 4 (SUM) 输出电流
    I_out_dev4 = waveforms['I_out_dev4']
    nonzero_dev4 = (I_out_dev4 != 0)
    if nonzero_dev4.any():
        start_idx = nonzero_dev4.argmax()
        end_idx = len(I_out_dev4) - nonzero_dev4[::-1].argmax() - 1
        I_out4_value = I_out_dev4[start_idx]
        print(f"Device 4 (SUM) 输出: {I_out4_value:.1f} mA")
        print(f"  输出时间: {sim.time[start_idx]:.2f}-{sim.time[end_idx]:.2f} ns")
    else:
        print(f"Device 4 (SUM) 输出: 0 mA (无输出)")

    # 分析输入电流
    IA = waveforms['IA']
    IB = waveforms['IB']

    # 找到非零区间
    nonzero_IA = (IA != 0)
    if nonzero_IA.any():
        start_idx = nonzero_IA.argmax()
        end_idx = len(IA) - nonzero_IA[::-1].argmax() - 1
        print(f"\nIA输入时间: {sim.time[start_idx]:.2f} - {sim.time[end_idx]:.2f} ns")
        print(f"IA电流值: {IA[start_idx]:.1f} mA")


def example_5_compare_inputs():
    """示例5: 对比不同输入的波形"""
    print("\n" + "="*60)
    print("示例5: 对比不同输入的波形")
    print("="*60)

    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec

    sim = HalfAdderSimulation(mock_mode=True)

    # 测试两种输入
    test_cases = [(0, 0), (1, 1)]
    waveforms_list = []

    for A, B in test_cases:
        sim.run_half_adder(A, B, verbose=False)
        waveforms = sim.generate_waveforms()
        waveforms_list.append((A, B, waveforms))
        print(f"测试 A={A}, B={B} 完成")

    # 创建对比图
    fig = plt.figure(figsize=(14, 8))
    gs = GridSpec(2, 1, figure=fig, hspace=0.3)

    for idx, (A, B, waveforms) in enumerate(waveforms_list):
        ax = fig.add_subplot(gs[idx])

        # 绘制Device 3 (CARRY) 和 Device 4 (SUM) 输出电流
        ax.plot(sim.time, waveforms['I_out_dev3'], 'purple',
               linewidth=2, label='CARRY (Dev3)', alpha=0.8)
        ax.plot(sim.time, waveforms['I_out_dev4'], 'orange',
               linewidth=2, label='SUM (Dev4)', alpha=0.8)

        ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
        ax.axhline(y=8, color='b', linestyle='--', alpha=0.3)
        ax.axhline(y=-8, color='r', linestyle='--', alpha=0.3)

        ax.set_ylabel('$I_{out}$ (mA)', fontsize=11, fontweight='bold')
        ax.set_ylim(-12, 12)
        ax.grid(True, alpha=0.3)
        ax.legend(loc='upper right')

        # 标题显示输入
        ax.set_title(f'Input: A={A}, B={B}', fontsize=12, fontweight='bold')

        if idx == len(waveforms_list) - 1:
            ax.set_xlabel('Time (ns)', fontsize=11, fontweight='bold')
        else:
            ax.set_xticklabels([])

    fig.suptitle('PASO Half Adder: Input Comparison',
                fontsize=14, fontweight='bold')

    save_path = 'results/example5_comparison.png'
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()

    print(f"\n对比图已保存到: {save_path}")


def main():
    """运行所有示例"""
    print("\n" + "="*70)
    print("PASO半加器使用示例集")
    print("="*70)

    # 运行各个示例
    example_1_single_test()

    example_2_batch_test()

    example_3_custom_timing()

    example_4_waveform_analysis()

    example_5_compare_inputs()

    print("\n" + "="*70)
    print("所有示例运行完成！")
    print("="*70)
    print("\n生成的文件:")
    print("  - results/A1B1_*.png            (示例1: 4张图片)")
    print("  - results/A1B0_*.png            (示例3: 4张图片)")
    print("  - results/A0B1_*.png            (示例4: 4张图片)")
    print("  - results/example5_comparison.png (示例5: 输入对比)")
    print("\n每组包含: control_signals, supply_signals, input_signals, output_signals")
    print("\n")


if __name__ == '__main__':
    main()
