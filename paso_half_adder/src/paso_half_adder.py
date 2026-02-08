#!/usr/bin/env python3
"""
PASO Half Adder Simulation Framework
======================================
Based on Science Advances 2022 (Fig. 4)

Author: Claude Sonnet 4.5
Date: 2026-02-07

Architecture:
- Device 1 (NAND): A, B → Iout1 (NAND result)
- Device 2 (NOR):  A, B → Iout2 (NOR result)
- Device 3 (AND):  Iout1 → Iout3 (CARRY signal)
- Device 4 (XOR):  Iout2, Iout3 → SUM signal

Timing Sequence (per logic cycle):
- Phase 1 (3.5-4.5ns):   Reset (apply Icontrol)
- Phase 2 (5.0-10.0ns):  Logic input (A, B)
- Phase 3 (13.5-14.5ns): Cascade 1 (Dev1→Dev3)
- Phase 4 (18.5-19.5ns): Cascade 2 (Dev2,Dev3→Dev4)
- Phase 5 (23.5-24.5ns): Final readout (SUM)
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import os
import subprocess
from typing import Tuple, Dict, List, Optional
from dataclasses import dataclass

# Import Mumax3 runner for real simulations
try:
    from mumax3_runner import Mumax3Runner, Mumax3Config
    MUMAX3_AVAILABLE = True
except ImportError:
    MUMAX3_AVAILABLE = False
    print("[WARNING] mumax3_runner module not found, only MOCK mode available")


@dataclass
class DeviceConfig:
    """配置单个PASO器件的参数"""
    name: str
    gate_type: str  # 'NAND', 'NOR', 'NOT'
    I_control: float  # 控制电流(mA)
    I_supply: float   # 供应电流(mA)
    supply_time: Tuple[float, float]  # 供应电流时间窗口(ns)


@dataclass
class PhaseConfig:
    """时序阶段配置"""
    name: str
    t_start: float  # ns
    t_end: float    # ns
    description: str


class HalfAdderSimulation:
    """
    PASO半加器仿真主类

    功能：
    1. 管理4个PASO器件的级联仿真
    2. 处理时序控制和数据传递
    3. 生成可视化结果
    """

    def __init__(self, mock_mode: bool = True, work_dir: str = "./tmp"):
        """
        初始化半加器仿真

        Args:
            mock_mode: 是否使用MOCK模式（不调用Mumax3，快速验证）
            work_dir: 工作目录
        """
        self.mock_mode = mock_mode
        self.work_dir = work_dir
        os.makedirs(work_dir, exist_ok=True)

        # Initialize Mumax3 runner for real simulations
        if not mock_mode:
            if not MUMAX3_AVAILABLE:
                raise ImportError("Mumax3Runner not available. Cannot use real simulation mode.")
            self.mumax3_runner = Mumax3Runner(work_dir=work_dir)
            print("[INFO] Mumax3 simulation mode enabled")
        else:
            self.mumax3_runner = None
            print("[INFO] MOCK simulation mode enabled")

        # 器件配置
        self.devices = {
            'dev1': DeviceConfig(
                name='Device 1 (NAND)',
                gate_type='NAND',
                I_control=-16.0,
                I_supply=32.0,
                supply_time=(13.5, 14.5)
            ),
            'dev2': DeviceConfig(
                name='Device 2 (NOR)',
                gate_type='NOR',
                I_control=16.0,
                I_supply=16.0,
                supply_time=(18.5, 19.5)
            ),
            'dev3': DeviceConfig(
                name='Device 3 (AND)',
                gate_type='NOT',
                I_control=0.0,
                I_supply=16.0,
                supply_time=(18.5, 19.5)
            ),
            'dev4': DeviceConfig(
                name='Device 4 (XOR)',
                gate_type='NOR',
                I_control=16.0,
                I_supply=16.0,
                supply_time=(23.5, 24.5)
            ),
        }

        # 时序阶段
        self.phases = [
            PhaseConfig('Phase 1: Reset', 3.5, 4.5, 'Apply control currents'),
            PhaseConfig('Phase 2: Logic Input', 5.0, 10.0, 'Apply A, B inputs'),
            PhaseConfig('Phase 3: Cascade 1', 13.5, 14.5, 'Dev1 → Dev3'),
            PhaseConfig('Phase 4: Cascade 2', 18.5, 19.5, 'Dev2,Dev3 → Dev4'),
            PhaseConfig('Phase 5: Final Readout', 23.5, 24.5, 'Read SUM output'),
        ]

        # 仿真参数
        self.total_time = 25.0  # ns
        self.dt = 0.01  # ns
        self.time = np.arange(0, self.total_time, self.dt)

        # 存储仿真结果
        self.results = {}

    def run_single_device_mumax3(self, device_key: str, inputs: Dict[str, float],
                                  initial_mz: float = 1.0) -> float:
        """
        运行单个器件的Mumax3仿真

        Args:
            device_key: 器件标识('dev1', 'dev2', etc.)
            inputs: 输入电流字典{'IA': ..., 'IB': ...}
            initial_mz: 初始磁化

        Returns:
            最终磁化mz值
        """
        if self.mock_mode:
            # MOCK模式：使用简化的物理模型
            device = self.devices[device_key]
            gate_type = device.gate_type
            I_control = device.I_control

            # 获取输入电流
            IA = inputs.get('IA', 0.0)
            IB = inputs.get('IB', 0.0)
            I_total = IA + IB

            # 根据gate类型和电流计算最终mz
            if gate_type == 'NAND':
                # Reset到+1，然后根据输入
                if abs(I_total - 16.0) < 1e-6:  # I_total = +16mA
                    mz_final = -1.0  # 翻转到-1
                else:
                    mz_final = 1.0   # 保持+1
            elif gate_type == 'NOR':
                # Reset到-1，然后根据输入
                if abs(I_total + 16.0) < 1e-6:  # I_total = -16mA
                    mz_final = 1.0   # 翻转到+1
                else:
                    mz_final = -1.0  # 保持-1
            elif gate_type == 'NOT':
                # 无reset，直接根据输入翻转
                if I_total > 0:
                    mz_final = -1.0
                else:
                    mz_final = 1.0
            else:
                mz_final = initial_mz

            return mz_final
        else:
            # 真实Mumax3仿真
            device = self.devices[device_key]
            gate_type = device.gate_type
            I_control = device.I_control

            # 获取输入电流
            IA = inputs.get('IA', 0.0)
            IB = inputs.get('IB', 0.0)
            I_input = IA + IB

            # 设置初始磁化方向（根据gate类型）
            if gate_type == 'NAND':
                initial_mz = 1.0  # NAND starts at +1
            elif gate_type == 'NOR':
                initial_mz = -1.0  # NOR starts at -1
            elif gate_type == 'NOT':
                initial_mz = 1.0  # NOT starts at +1
            else:
                initial_mz = 1.0

            # 调用Mumax3仿真
            mz_final = self.mumax3_runner.simulate_device(
                device_name=f"{device_key}_{self._get_sim_counter()}",
                gate_type=gate_type,
                I_control=I_control,
                I_input=I_input,
                initial_mz=initial_mz,
                verbose=True  # 显示详细输出便于调试
            )

            if mz_final is None:
                raise RuntimeError(f"Mumax3 simulation failed for {device_key}")

            return mz_final

    def _get_sim_counter(self) -> int:
        """获取仿真计数器（用于生成唯一的设备名称）"""
        if not hasattr(self, '_sim_count'):
            self._sim_count = 0
        self._sim_count += 1
        return self._sim_count

    def mz_to_current(self, mz: float, I_supply: float) -> float:
        """
        将磁化状态转换为输出电流（Readout Phase模型）

        Physical Definition (Wang et al., Science Advances 2022):
        ========================================================
        I_supply (Supply Current) - The Readout & Drive Vector:
        - Function: Charge-to-Spin Conversion for Inter-stage Data Transfer
        - Mechanism: "I_supply is used to read out the preceding logic stage
          as the charge current to drive the next logic stage"
        - Mathematical Model: I_out(t) = Efficiency × I_supply(t) × m_z(t)

        Simplified Implementation (Static Cascade):
        ==========================================
        - We calculate I_out in Python layer (not in mumax3 simulation)
        - Efficiency factor = 0.5 (empirical)
        - I_out = (I_supply / 2) × sign(m_z)

        Args:
            mz: Magnetization state from mumax3 simulation (-1 to +1)
            I_supply: Supply current magnitude parameter (mA)

        Returns:
            I_out: Output current that drives the next stage (mA)
                   Positive for m_z > 0 (Logic 1)
                   Negative for m_z < 0 (Logic 0)

        Example:
            Dev1: I_supply=32mA, m_z=+0.95 → I_out=+16mA (Logic 1)
            Dev1: I_supply=32mA, m_z=-0.95 → I_out=-16mA (Logic 0)
        """
        # Calculate output current based on m_z state
        if mz > 0:
            I_out = I_supply / 2.0   # Positive output (Logic 1)
        else:
            I_out = -I_supply / 2.0  # Negative output (Logic 0)

        return I_out

    def run_half_adder(self, A: int, B: int, verbose: bool = True) -> Tuple[int, int]:
        """
        运行完整的半加器仿真

        Args:
            A: 输入A (0或1)
            B: 输入B (0或1)
            verbose: 是否打印详细信息

        Returns:
            (CARRY, SUM) 元组
        """
        if verbose:
            print(f"\n{'='*60}")
            print(f"Half Adder Simulation: A={A}, B={B}")
            print(f"Mode: {'MOCK' if self.mock_mode else 'MUMAX3'}")
            print(f"{'='*60}")

        # 将逻辑输入转换为电流
        IA = 8.0 if A == 1 else -8.0
        IB = 8.0 if B == 1 else -8.0

        # Phase 1-2: Device 1 (NAND) 和 Device 2 (NOR)
        if verbose:
            print(f"\nPhase 1-2: Processing Dev1 (NAND) and Dev2 (NOR)")
            print(f"  Inputs: IA={IA}mA, IB={IB}mA")

        mz_dev1 = self.run_single_device_mumax3('dev1', {'IA': IA, 'IB': IB})
        mz_dev2 = self.run_single_device_mumax3('dev2', {'IA': IA, 'IB': IB})

        if verbose:
            print(f"  Dev1 output: mz={mz_dev1:+.2f}")
            print(f"  Dev2 output: mz={mz_dev2:+.2f}")

        # Phase 3: Device 1 Readout → Device 3 Input
        if verbose:
            print(f"\nPhase 3: Dev1 Readout → Dev3 (AND/CARRY)")

        # Readout Phase (Python-level calculation):
        # Physical: Apply I_supply → Read m_z via TMR → Generate I_out
        # Simplified: I_out = (I_supply / 2) × sign(m_z)
        I_out1 = self.mz_to_current(mz_dev1, self.devices['dev1'].I_supply)

        if verbose:
            print(f"  I_supply = {self.devices['dev1'].I_supply}mA")
            print(f"  m_z = {mz_dev1:+.2f}")
            print(f"  I_out1 = {I_out1:+.2f}mA → Dev3 input")

        # Dev3接收Iout1（IA=IB=Iout1/2，因为NOT gate需要IA=IB）
        mz_dev3 = self.run_single_device_mumax3('dev3',
                                                {'IA': I_out1/2, 'IB': I_out1/2})

        if verbose:
            print(f"  Dev3 output: mz={mz_dev3:+.2f} (CARRY)")

        # Phase 4-5: Device 2, 3 Readout → Device 4 Input
        if verbose:
            print(f"\nPhase 4-5: Dev2, Dev3 Readout → Dev4 (XOR/SUM)")

        # Readout Phase for Dev2 and Dev3
        I_out2 = self.mz_to_current(mz_dev2, self.devices['dev2'].I_supply)
        I_out3 = self.mz_to_current(mz_dev3, self.devices['dev3'].I_supply)

        if verbose:
            print(f"  Dev2: I_supply={self.devices['dev2'].I_supply}mA, m_z={mz_dev2:+.2f} → I_out2={I_out2:+.2f}mA")
            print(f"  Dev3: I_supply={self.devices['dev3'].I_supply}mA, m_z={mz_dev3:+.2f} → I_out3={I_out3:+.2f}mA")
            print(f"  Combined → Dev4 input")

        mz_dev4 = self.run_single_device_mumax3('dev4',
                                                {'IA': I_out2, 'IB': I_out3})

        if verbose:
            print(f"  Dev4 output: mz={mz_dev4:+.2f} (SUM)")

        # 转换为逻辑输出
        CARRY = 1 if mz_dev3 > 0 else 0
        SUM = 1 if mz_dev4 > 0 else 0

        if verbose:
            print(f"\nFinal Results:")
            print(f"  CARRY = {CARRY}")
            print(f"  SUM   = {SUM}")
            print(f"  Expected: CARRY = {A and B}, SUM = {A ^ B}")
            print(f"{'='*60}\n")

        # 存储结果供可视化使用
        self.results = {
            'A': A, 'B': B,
            'IA': IA, 'IB': IB,
            'mz_dev1': mz_dev1, 'mz_dev2': mz_dev2,
            'mz_dev3': mz_dev3, 'mz_dev4': mz_dev4,
            'I_out1': I_out1, 'I_out2': I_out2, 'I_out3': I_out3,
            'CARRY': CARRY, 'SUM': SUM
        }

        return CARRY, SUM

    def generate_waveforms(self) -> Dict[str, np.ndarray]:
        """
        生成所有信号的时间波形（用于可视化）

        返回device-specific的信号，而不是merged信号

        Returns:
            包含所有波形的字典
        """
        time = self.time
        waveforms = {}

        # 1. Control currents (Icontrol) - 分别为每个器件
        I_control_dev1 = np.zeros_like(time)
        I_control_dev2 = np.zeros_like(time)
        I_control_dev3 = np.zeros_like(time)
        I_control_dev4 = np.zeros_like(time)

        # Phase 1: Reset pulses at 3.5-4.5ns
        mask_reset = (time >= 3.5) & (time < 4.5)
        I_control_dev1[mask_reset] = self.devices['dev1'].I_control  # -16.0 mA
        I_control_dev2[mask_reset] = self.devices['dev2'].I_control  # +16.0 mA
        I_control_dev3[mask_reset] = self.devices['dev3'].I_control  # 0.0 mA
        I_control_dev4[mask_reset] = self.devices['dev4'].I_control  # +16.0 mA

        waveforms['I_control_dev1'] = I_control_dev1
        waveforms['I_control_dev2'] = I_control_dev2
        waveforms['I_control_dev3'] = I_control_dev3
        waveforms['I_control_dev4'] = I_control_dev4

        # 2. Supply currents (Isupply) - 分别为每个器件
        I_supply_dev1 = np.zeros_like(time)
        I_supply_dev2 = np.zeros_like(time)
        I_supply_dev3 = np.zeros_like(time)
        I_supply_dev4 = np.zeros_like(time)

        # Dev1 supply at 13.5-14.5ns (32mA)
        t_start1, t_end1 = self.devices['dev1'].supply_time
        mask_dev1 = (time >= t_start1) & (time < t_end1)
        I_supply_dev1[mask_dev1] = self.devices['dev1'].I_supply

        # Dev2 supply at 18.5-19.5ns (16mA)
        t_start2, t_end2 = self.devices['dev2'].supply_time
        mask_dev2 = (time >= t_start2) & (time < t_end2)
        I_supply_dev2[mask_dev2] = self.devices['dev2'].I_supply

        # Dev3 supply at 18.5-19.5ns (16mA)
        t_start3, t_end3 = self.devices['dev3'].supply_time
        mask_dev3 = (time >= t_start3) & (time < t_end3)
        I_supply_dev3[mask_dev3] = self.devices['dev3'].I_supply

        # Dev4 supply at 23.5-24.5ns (16mA)
        t_start4, t_end4 = self.devices['dev4'].supply_time
        mask_dev4 = (time >= t_start4) & (time < t_end4)
        I_supply_dev4[mask_dev4] = self.devices['dev4'].I_supply

        waveforms['I_supply_dev1'] = I_supply_dev1
        waveforms['I_supply_dev2'] = I_supply_dev2
        waveforms['I_supply_dev3'] = I_supply_dev3
        waveforms['I_supply_dev4'] = I_supply_dev4

        # 3. Input currents (IA, IB)
        IA = np.zeros_like(time)
        IB = np.zeros_like(time)

        # Phase 2: Logic inputs at 5.0-10.0ns
        mask_input = (time >= 5.0) & (time < 10.0)
        IA[mask_input] = self.results.get('IA', 0)
        IB[mask_input] = self.results.get('IB', 0)

        waveforms['IA'] = IA
        waveforms['IB'] = IB

        # 4. Output currents (Iout) - 转换mz到电流
        # Device 3 (AND/CARRY)
        I_out_dev3 = np.zeros_like(time)
        if 'mz_dev3' in self.results:
            # 在18.5-19.5ns期间输出电流
            t_start3, t_end3 = self.devices['dev3'].supply_time
            mask_out3 = (time >= t_start3) & (time < t_end3)
            I_out3_value = self.mz_to_current(self.results['mz_dev3'],
                                              self.devices['dev3'].I_supply)
            I_out_dev3[mask_out3] = I_out3_value

        # Device 4 (XOR/SUM)
        I_out_dev4 = np.zeros_like(time)
        if 'mz_dev4' in self.results:
            # 在23.5-24.5ns期间输出电流
            t_start4, t_end4 = self.devices['dev4'].supply_time
            mask_out4 = (time >= t_start4) & (time < t_end4)
            I_out4_value = self.mz_to_current(self.results['mz_dev4'],
                                              self.devices['dev4'].I_supply)
            I_out_dev4[mask_out4] = I_out4_value

        waveforms['I_out_dev3'] = I_out_dev3
        waveforms['I_out_dev4'] = I_out_dev4

        return waveforms

    def plot_waveforms(self, save_dir: str = "results"):
        """
        绘制半加器的完整时序波形图（新版本）

        生成4张独立的图片：
        1. control_signals.png - 4个subplots显示Device1-4的Icontrol
        2. supply_signals.png - 4个subplots显示Device1-4的Isupply
        3. input_signals.png - 2个subplots显示IA和IB
        4. output_signals.png - 2个subplots显示Device3和Device4的Iout

        Args:
            save_dir: 保存目录
        """
        waveforms = self.generate_waveforms()
        time = self.time

        # 确保保存目录存在
        os.makedirs(save_dir, exist_ok=True)

        # 获取测试输入用于文件名
        A = self.results.get('A', 0)
        B = self.results.get('B', 0)
        prefix = f"A{A}B{B}_"

        # =============== Plot 1: Control Signals ===============
        fig1 = plt.figure(figsize=(12, 10))
        gs1 = GridSpec(4, 1, figure=fig1, hspace=0.25)

        device_names = ['dev1', 'dev2', 'dev3', 'dev4']
        colors = ['#E74C3C', '#E67E22', '#F39C12', '#9B59B6']

        for i, dev_key in enumerate(device_names):
            ax = fig1.add_subplot(gs1[i])
            wf_key = f'I_control_{dev_key}'

            ax.plot(time, waveforms[wf_key], color=colors[i],
                   linewidth=2.5, label=f'{self.devices[dev_key].name}')
            ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5)

            # 标注Phase 1 reset区间
            ax.axvspan(3.5, 4.5, alpha=0.15, color='red')

            I_ctrl = self.devices[dev_key].I_control
            ax.set_ylabel(f'$I_{{ctrl}}$ (mA)', fontsize=10, fontweight='bold')

            # 动态设置y轴范围
            if abs(I_ctrl) > 1e-6:
                y_max = abs(I_ctrl) * 1.3
                ax.set_ylim(-y_max, y_max)
            else:
                ax.set_ylim(-5, 5)

            ax.grid(True, alpha=0.3)
            ax.legend(loc='upper right', fontsize=9)
            ax.set_xlim(0, self.total_time)

            if i < 3:
                ax.set_xticklabels([])
            else:
                ax.set_xlabel('Time (ns)', fontsize=11, fontweight='bold')

        fig1.suptitle(f'Control Signals (A={A}, B={B})',
                     fontsize=14, fontweight='bold')
        save_path1 = os.path.join(save_dir, f"{prefix}control_signals.png")
        plt.savefig(save_path1, dpi=300, bbox_inches='tight')
        print(f"[OK] Control signals plot saved: {save_path1}")
        plt.close(fig1)

        # =============== Plot 2: Supply Signals ===============
        fig2 = plt.figure(figsize=(12, 10))
        gs2 = GridSpec(4, 1, figure=fig2, hspace=0.25)

        colors_supply = ['#3498DB', '#2ECC71', '#1ABC9C', '#16A085']

        for i, dev_key in enumerate(device_names):
            ax = fig2.add_subplot(gs2[i])
            wf_key = f'I_supply_{dev_key}'

            ax.plot(time, waveforms[wf_key], color=colors_supply[i],
                   linewidth=2.5, label=f'{self.devices[dev_key].name}')
            ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5)

            # 标注该设备的supply时间窗口
            t_start, t_end = self.devices[dev_key].supply_time
            ax.axvspan(t_start, t_end, alpha=0.15, color='blue')

            I_sup = self.devices[dev_key].I_supply
            ax.set_ylabel(f'$I_{{sup}}$ (mA)', fontsize=10, fontweight='bold')
            ax.set_ylim(-5, I_sup * 1.3)
            ax.grid(True, alpha=0.3)
            ax.legend(loc='upper right', fontsize=9)
            ax.set_xlim(0, self.total_time)

            if i < 3:
                ax.set_xticklabels([])
            else:
                ax.set_xlabel('Time (ns)', fontsize=11, fontweight='bold')

        fig2.suptitle(f'Supply Signals (A={A}, B={B})',
                     fontsize=14, fontweight='bold')
        save_path2 = os.path.join(save_dir, f"{prefix}supply_signals.png")
        plt.savefig(save_path2, dpi=300, bbox_inches='tight')
        print(f"[OK] Supply signals plot saved: {save_path2}")
        plt.close(fig2)

        # =============== Plot 3: Input Signals ===============
        fig3 = plt.figure(figsize=(12, 6))
        gs3 = GridSpec(2, 1, figure=fig3, hspace=0.25)

        # IA
        ax_ia = fig3.add_subplot(gs3[0])
        ax_ia.plot(time, waveforms['IA'], color='#2ECC71',
                  linewidth=2.5, label='$I_A$')
        ax_ia.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
        ax_ia.axhline(y=8, color='gray', linestyle=':', alpha=0.5)
        ax_ia.axhline(y=-8, color='gray', linestyle=':', alpha=0.5)
        ax_ia.axvspan(5.0, 10.0, alpha=0.15, color='green')
        ax_ia.set_ylabel('$I_A$ (mA)', fontsize=10, fontweight='bold')
        ax_ia.set_ylim(-12, 12)
        ax_ia.grid(True, alpha=0.3)
        ax_ia.legend(loc='upper right', fontsize=9)
        ax_ia.set_xlim(0, self.total_time)
        ax_ia.set_xticklabels([])

        # IB
        ax_ib = fig3.add_subplot(gs3[1], sharex=ax_ia)
        ax_ib.plot(time, waveforms['IB'], color='#F39C12',
                  linewidth=2.5, label='$I_B$')
        ax_ib.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
        ax_ib.axhline(y=8, color='gray', linestyle=':', alpha=0.5)
        ax_ib.axhline(y=-8, color='gray', linestyle=':', alpha=0.5)
        ax_ib.axvspan(5.0, 10.0, alpha=0.15, color='orange')
        ax_ib.set_ylabel('$I_B$ (mA)', fontsize=10, fontweight='bold')
        ax_ib.set_xlabel('Time (ns)', fontsize=11, fontweight='bold')
        ax_ib.set_ylim(-12, 12)
        ax_ib.grid(True, alpha=0.3)
        ax_ib.legend(loc='upper right', fontsize=9)

        fig3.suptitle(f'Input Signals (A={A}, B={B})',
                     fontsize=14, fontweight='bold')
        save_path3 = os.path.join(save_dir, f"{prefix}input_signals.png")
        plt.savefig(save_path3, dpi=300, bbox_inches='tight')
        print(f"[OK] Input signals plot saved: {save_path3}")
        plt.close(fig3)

        # =============== Plot 4: Output Signals ===============
        fig4 = plt.figure(figsize=(12, 6))
        gs4 = GridSpec(2, 1, figure=fig4, hspace=0.25)

        # Device 3 (AND/CARRY)
        ax_dev3 = fig4.add_subplot(gs4[0])
        ax_dev3.plot(time, waveforms['I_out_dev3'], color='#9B59B6',
                    linewidth=2.5, label='Device 3 (AND/CARRY)')
        ax_dev3.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
        t_start3, t_end3 = self.devices['dev3'].supply_time
        ax_dev3.axvspan(t_start3, t_end3, alpha=0.15, color='purple')
        ax_dev3.set_ylabel('$I_{out3}$ (mA)', fontsize=10, fontweight='bold')
        ax_dev3.set_ylim(-12, 12)
        ax_dev3.grid(True, alpha=0.3)
        ax_dev3.legend(loc='upper right', fontsize=9)
        ax_dev3.set_xlim(0, self.total_time)
        ax_dev3.set_xticklabels([])

        # Device 4 (XOR/SUM)
        ax_dev4 = fig4.add_subplot(gs4[1], sharex=ax_dev3)
        ax_dev4.plot(time, waveforms['I_out_dev4'], color='#E67E22',
                    linewidth=2.5, label='Device 4 (XOR/SUM)')
        ax_dev4.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
        t_start4, t_end4 = self.devices['dev4'].supply_time
        ax_dev4.axvspan(t_start4, t_end4, alpha=0.15, color='orange')
        ax_dev4.set_ylabel('$I_{out4}$ (mA)', fontsize=10, fontweight='bold')
        ax_dev4.set_xlabel('Time (ns)', fontsize=11, fontweight='bold')
        ax_dev4.set_ylim(-12, 12)
        ax_dev4.grid(True, alpha=0.3)
        ax_dev4.legend(loc='upper right', fontsize=9)

        # 添加结果信息
        CARRY = self.results.get('CARRY', 0)
        SUM = self.results.get('SUM', 0)
        result_text = f"CARRY={CARRY}, SUM={SUM}"
        ax_dev4.text(0.98, 0.05, result_text, transform=ax_dev4.transAxes,
                    fontsize=10, ha='right', va='bottom',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
                    fontweight='bold')

        fig4.suptitle(f'Output Signals (A={A}, B={B})',
                     fontsize=14, fontweight='bold')
        save_path4 = os.path.join(save_dir, f"{prefix}output_signals.png")
        plt.savefig(save_path4, dpi=300, bbox_inches='tight')
        print(f"[OK] Output signals plot saved: {save_path4}")
        plt.close(fig4)

    def plot_waveforms_combined(self, save_path: str = None):
        """
        绘制合并的波形图：在一张图中显示所有4种信号类型

        布局：4行（control, supply, input, output），每行显示该类型的所有信号

        Args:
            save_path: 保存路径
        """
        waveforms = self.generate_waveforms()
        time = self.time

        A = self.results.get('A', 0)
        B = self.results.get('B', 0)

        # 创建图表：4行×1列
        fig = plt.figure(figsize=(16, 12))
        gs = GridSpec(4, 1, figure=fig, hspace=0.3)

        colors_dev = ['#E74C3C', '#E67E22', '#F39C12', '#9B59B6']  # Dev1-4颜色

        # ===== Row 1: Control Signals (4个器件叠加) =====
        ax1 = fig.add_subplot(gs[0])

        for i, dev_key in enumerate(['dev1', 'dev2', 'dev3', 'dev4']):
            wf_key = f'I_control_{dev_key}'
            label = f'{self.devices[dev_key].name}'
            ax1.plot(time, waveforms[wf_key], color=colors_dev[i],
                    linewidth=2, label=label, alpha=0.7)

        ax1.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
        ax1.axvspan(3.5, 4.5, alpha=0.1, color='red', label='Phase 1: Reset')
        ax1.set_ylabel('$I_{control}$ (mA)', fontsize=12, fontweight='bold')
        ax1.set_ylim(-20, 20)
        ax1.grid(True, alpha=0.3)
        ax1.legend(loc='upper right', fontsize=9, ncol=2)
        ax1.set_xlim(0, self.total_time)
        ax1.set_xticklabels([])
        ax1.set_title('Control Signals', fontsize=13, fontweight='bold', pad=10)

        # ===== Row 2: Supply Signals (4个器件叠加) =====
        ax2 = fig.add_subplot(gs[1], sharex=ax1)

        colors_supply = ['#3498DB', '#2ECC71', '#1ABC9C', '#16A085']

        for i, dev_key in enumerate(['dev1', 'dev2', 'dev3', 'dev4']):
            wf_key = f'I_supply_{dev_key}'
            label = f'{self.devices[dev_key].name}'
            ax2.plot(time, waveforms[wf_key], color=colors_supply[i],
                    linewidth=2.5, label=label, alpha=0.7)

            # 标注timing window
            t_start, t_end = self.devices[dev_key].supply_time
            ax2.axvspan(t_start, t_end, alpha=0.08, color=colors_supply[i])

        ax2.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
        ax2.set_ylabel('$I_{supply}$ (mA)', fontsize=12, fontweight='bold')
        ax2.set_ylim(-5, 40)
        ax2.grid(True, alpha=0.3)
        ax2.legend(loc='upper right', fontsize=9, ncol=2)
        ax2.set_xticklabels([])
        ax2.set_title('Supply Signals', fontsize=13, fontweight='bold', pad=10)

        # ===== Row 3: Input Signals =====
        ax3 = fig.add_subplot(gs[2], sharex=ax1)

        ax3.plot(time, waveforms['IA'], color='#2ECC71',
                linewidth=2.5, label='$I_A$', alpha=0.8)
        ax3.plot(time, waveforms['IB'], color='#F39C12',
                linewidth=2.5, label='$I_B$', alpha=0.8)

        ax3.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
        ax3.axhline(y=8, color='gray', linestyle=':', alpha=0.5)
        ax3.axhline(y=-8, color='gray', linestyle=':', alpha=0.5)
        ax3.axvspan(5.0, 10.0, alpha=0.1, color='green', label='Phase 2: Input')
        ax3.set_ylabel('$I_{input}$ (mA)', fontsize=12, fontweight='bold')
        ax3.set_ylim(-12, 12)
        ax3.grid(True, alpha=0.3)
        ax3.legend(loc='upper right', fontsize=9)
        ax3.set_xticklabels([])
        ax3.set_title('Input Signals', fontsize=13, fontweight='bold', pad=10)

        # ===== Row 4: Output Signals =====
        ax4 = fig.add_subplot(gs[3], sharex=ax1)

        ax4.plot(time, waveforms['I_out_dev3'], color='#9B59B6',
                linewidth=2.5, label='Device 3 (AND/CARRY)', alpha=0.9)
        ax4.plot(time, waveforms['I_out_dev4'], color='#E67E22',
                linewidth=2.5, label='Device 4 (XOR/SUM)', alpha=0.9)

        ax4.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
        ax4.axhline(y=8, color='b', linestyle='--', alpha=0.3)
        ax4.axhline(y=-8, color='r', linestyle='--', alpha=0.3)

        # 标注output timing
        t_start3, t_end3 = self.devices['dev3'].supply_time
        t_start4, t_end4 = self.devices['dev4'].supply_time
        ax4.axvspan(t_start3, t_end3, alpha=0.08, color='purple')
        ax4.axvspan(t_start4, t_end4, alpha=0.08, color='orange')

        ax4.set_ylabel('$I_{output}$ (mA)', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Time (ns)', fontsize=12, fontweight='bold')
        ax4.set_ylim(-12, 12)
        ax4.grid(True, alpha=0.3)
        ax4.legend(loc='upper right', fontsize=9)
        ax4.set_title('Output Signals', fontsize=13, fontweight='bold', pad=10)

        # 添加结果信息
        CARRY = self.results.get('CARRY', 0)
        SUM = self.results.get('SUM', 0)
        result_text = f"Input: A={A}, B={B}  |  Output: CARRY={CARRY}, SUM={SUM}"
        ax4.text(0.98, 0.05, result_text, transform=ax4.transAxes,
                fontsize=11, ha='right', va='bottom',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9),
                fontweight='bold')

        # 总标题
        title = f'PASO Half Adder: Complete Waveform Analysis (A={A}, B={B})'
        if self.mock_mode:
            title += ' [MOCK MODE]'
        else:
            title += ' [MUMAX3 MODE]'
        fig.suptitle(title, fontsize=15, fontweight='bold', y=0.995)

        # 保存或显示
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"\n[OK] Combined waveform plot saved: {save_path}")
        else:
            plt.tight_layout()
            plt.show()

        plt.close()

    def run_truth_table_test(self):
        """
        运行完整的半加器真值表测试

        测试所有4种输入组合：
        (A, B) → (CARRY, SUM)
        (0, 0) → (0, 0)
        (0, 1) → (0, 1)
        (1, 0) → (0, 1)
        (1, 1) → (1, 0)
        """
        print("\n" + "="*70)
        print("PASO Half Adder: Truth Table Test")
        print("="*70)

        test_cases = [
            (0, 0, 0, 0),  # A, B, Expected_CARRY, Expected_SUM
            (0, 1, 0, 1),
            (1, 0, 0, 1),
            (1, 1, 1, 0),
        ]

        results_table = []
        passed = 0
        total = len(test_cases)

        for A, B, exp_carry, exp_sum in test_cases:
            carry, sum_out = self.run_half_adder(A, B, verbose=False)

            # 验证结果
            carry_pass = (carry == exp_carry)
            sum_pass = (sum_out == exp_sum)
            overall_pass = carry_pass and sum_pass

            if overall_pass:
                passed += 1
                status = "[PASS]"
            else:
                status = "[FAIL]"

            results_table.append({
                'A': A, 'B': B,
                'CARRY': carry, 'Expected_C': exp_carry,
                'SUM': sum_out, 'Expected_S': exp_sum,
                'Status': status
            })

            # 生成该测试的波形图（4张独立的图片）
            self.plot_waveforms(save_dir="results")

        # 打印结果表格
        print("\n" + "="*70)
        print("Results Summary")
        print("="*70)
        print(f"{'A':<3} {'B':<3} | {'CARRY':<6} {'Exp':<4} | {'SUM':<4} {'Exp':<4} | {'Status':<10}")
        print("-" * 70)

        for r in results_table:
            print(f"{r['A']:<3} {r['B']:<3} | {r['CARRY']:<6} {r['Expected_C']:<4} | "
                  f"{r['SUM']:<4} {r['Expected_S']:<4} | {r['Status']:<10}")

        print("=" * 70)
        print(f"Overall: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
        print("=" * 70 + "\n")

        return passed == total


def main():
    """主函数：演示半加器仿真"""

    # 创建仿真对象（默认MOCK模式）
    sim = HalfAdderSimulation(mock_mode=True, work_dir="./tmp")

    # 运行真值表测试
    success = sim.run_truth_table_test()

    if success:
        print("\n[SUCCESS] All tests PASSED! Half Adder working correctly.")
    else:
        print("\n[WARNING] Some tests FAILED. Please review the results above.")

    print(f"\nWaveform plots saved in: ./results/")
    print(f"Check: half_adder_A0B0.png, half_adder_A0B1.png, etc.\n")


if __name__ == '__main__':
    main()
