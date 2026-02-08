# PASO半加器仿真项目

**基于**: Science Advances 2022 (Fig. 4)
**创建日期**: 2026-02-07
**工具**: Python + Mumax3 (MOCK模式)

---

## 📋 项目简介

本项目实现了基于PASO（Perpendicular Anisotropy Spin-Orbit）器件的**半加器（Half Adder）**完整仿真框架。

### 半加器功能

半加器是数字电路中的基本运算单元，用于执行二进制加法：

```
输入: A, B (0或1)
输出:
  - CARRY (进位): A AND B
  - SUM (和):     A XOR B
```

**真值表**：
| A | B | CARRY | SUM |
|---|---|-------|-----|
| 0 | 0 |   0   |  0  |
| 0 | 1 |   0   |  1  |
| 1 | 0 |   0   |  1  |
| 1 | 1 |   1   |  0  |

---

## 🏗️ 系统架构

半加器由**4个PASO器件**级联组成：

### Device 1: NAND门
- **输入**: 外部逻辑A (I_A), 外部逻辑B (I_B)
- **控制电流**: I_control = -16 mA（复位到状态'1'）
- **输出**: I_out1 = NAND(A, B) = NOT(A AND B)
- **供应电流**: 32 mA（高功率）

### Device 2: NOR门
- **输入**: 外部逻辑A (I_A), 外部逻辑B (I_B)
- **控制电流**: I_control = +16 mA
- **输出**: I_out2 = NOR(A, B) = NOT(A OR B)
- **供应电流**: 16 mA

### Device 3: AND门（通过NOT实现）
- **输入**: I_out1（仅来自Device 1）
- **控制电流**: 0 mA（无外部复位，依靠输入）
- **功能**: 反转Device 1的输出
  - Device 1 → NAND
  - Device 3 → NOT(NAND) = AND
- **输出**: I_out3 = **CARRY信号** (A AND B)
- **供应电流**: 16 mA

### Device 4: XOR门（通过NOR实现）
- **输入**: I_out2（来自Device 2）+ I_out3（来自Device 3）
- **控制电流**: +16 mA
- **功能**: 逻辑组合NOR结果和AND结果
- **输出**: **SUM信号** (A XOR B)
- **供应电流**: 16 mA

**级联拓扑**：
```
        ┌─────────┐
   A ───┤         ├──→ I_out1 ──┐
   B ───┤ Device1 │              │
        │  NAND   │              ↓
        └─────────┘         ┌─────────┐
                            │ Device3 │
        ┌─────────┐         │   AND   ├──→ CARRY
   A ───┤         ├──→ I_out2  (NOT)  │
   B ───┤ Device2 │       │    └─────────┘
        │  NOR    │       │         │
        └─────────┘       └────┐    │
                               ↓    ↓
                          ┌─────────┐
                          │ Device4 │
                          │   XOR   ├──→ SUM
                          │  (NOR)  │
                          └─────────┘
```

---

## ⏱️ 时序设计

每个逻辑周期分为**5个时序阶段**，总时长25ns：

### Phase 1: 初始化 (3.5 - 4.5ns)
- **操作**: 施加控制电流I_control
  - Dev1: -16mA, Dev2: +16mA, Dev3: 0mA, Dev4: +16mA
- **效果**: 器件复位到初始状态

### Phase 2: 逻辑输入 (5.0 - 10.0ns)
- **操作**: 施加外部输入I_A, I_B到Device 1和Device 2
- **效果**: Device 1和2根据NAND/NOR逻辑切换（或不切换）

### Phase 3: 级联序列1 (13.5 - 14.5ns)
- **操作**:
  - 打开Device 1的供应电流I_supply = 32mA
  - 读取Device 1状态 → 转换为电流 → 注入Device 3
- **传输**: Dev1 → Dev3

### Phase 4: 级联序列2 (18.5 - 19.5ns)
- **操作**:
  - 打开Device 2和3的供应电流I_supply = 16mA
  - 读取Device 2状态 → 注入Device 4
  - 读取Device 3状态 → 注入Device 4
- **传输**: Dev2, Dev3 → Dev4
- **注意**: Device 3在此阶段根据Phase 3接收的输入切换

### Phase 5: 最终读取 (23.5 - 24.5ns)
- **操作**: 打开Device 4的供应电流I_supply = 16mA
- **结果**: 读取最终SUM状态

**时序图示**：
```
时间轴 (ns):  0    3.5  4.5   5.0      10.0    13.5 14.5    18.5 19.5    23.5 24.5  25.0

I_control:        [████]
                  Reset

I_supply:                                       [█████]      [█████]      [█████]
                                                Dev1(32)    Dev2,3(16)    Dev4(16)

I_inputs:                   [█████████████]
                            A, B inputs

Outputs:                                            ↓           ↓           ↓
                                                  Dev3       Dev3→4       SUM
                                                 switches    switches    ready
```

---

## 🚀 快速开始

### 1. 运行仿真

```bash
cd paso_half_adder
python paso_half_adder.py
```

### 2. 查看结果

脚本会自动：
- 运行所有4种输入组合的测试(00, 01, 10, 11)
- 为每种组合生成详细的时序波形图
- 输出真值表验证结果

**生成的文件**：
```
results/
├── half_adder_A0B0.png  # A=0, B=0的波形图
├── half_adder_A0B1.png  # A=0, B=1的波形图
├── half_adder_A1B0.png  # A=1, B=0的波形图
└── half_adder_A1B1.png  # A=1, B=1的波形图
```

### 3. 查看波形图

每个波形图包含**4行子图**：

1. **I_control (控制电流)**: 显示Phase 1的复位脉冲
2. **I_supply (供应电流)**: 显示Phase 3-5的分段供应电流
3. **I_inputs (输入电流)**: 显示I_A和I_B的波形
4. **Outputs (输出磁化)**: 显示CARRY和SUM的mz时间演化

---

## 📊 仿真结果

### 真值表验证

```
======================================================================
Results Summary
======================================================================
A   B   | CARRY  Exp  | SUM  Exp  | Status
----------------------------------------------------------------------
0   0   | 0      0    | 0    0    | [PASS]
0   1   | 0      0    | 1    1    | [PASS]
1   0   | 0      0    | 1    1    | [PASS]
1   1   | 1      1    | 0    0    | [PASS]
======================================================================
Overall: 4/4 tests passed (100.0%)
======================================================================
```

✅ **所有测试通过！半加器工作正常。**

---

## 💻 代码结构

### 主类: `HalfAdderSimulation`

**关键方法**：

1. **`__init__(mock_mode=True, work_dir="./tmp")`**
   - 初始化仿真器
   - `mock_mode=True`: 使用快速物理模型，不调用Mumax3
   - `mock_mode=False`: 实际调用Mumax3仿真（待实现）

2. **`run_half_adder(A, B)`**
   - 运行单次半加器仿真
   - 输入: 逻辑A, B (0或1)
   - 返回: (CARRY, SUM)
   - 自动处理所有5个时序阶段和器件级联

3. **`generate_waveforms()`**
   - 生成所有信号的时间波形数组
   - 返回: 包含I_control, I_supply, IA, IB, mz_carry, mz_sum的字典

4. **`plot_waveforms(save_path)`**
   - 绘制4行子图的完整时序波形
   - 自动标注时序阶段
   - 保存为高清PNG图片(300 DPI)

5. **`run_truth_table_test()`**
   - 自动测试所有4种输入组合
   - 验证逻辑正确性
   - 为每种组合生成波形图

### 配置数据类

- **`DeviceConfig`**: 单个器件的参数（门类型、控制电流、供应电流等）
- **`PhaseConfig`**: 时序阶段的配置（开始时间、结束时间、描述）

---

## 🔬 技术细节

### MOCK模式物理模型

在MOCK模式下，使用简化的逻辑规则：

**NAND门**（Dev1）:
```python
if I_total == +16mA:  # A=1, B=1
    mz_final = -1.0   # 输出0
else:
    mz_final = +1.0   # 输出1
```

**NOR门**（Dev2, Dev4）:
```python
if I_total == -16mA:  # A=0, B=0（对Dev2）
    mz_final = +1.0   # 输出1
else:
    mz_final = -1.0   # 输出0
```

**NOT门**（Dev3）:
```python
if I_input > 0:
    mz_final = -1.0
else:
    mz_final = +1.0
```

### 磁化到电流的转换

```python
def mz_to_current(mz, I_supply):
    if mz > 0:  # 逻辑1
        return I_supply / 2.0
    else:       # 逻辑0
        return -I_supply / 2.0
```

### 切换过程可视化

使用Sigmoid函数模拟磁化切换的动态过程：

```python
sigmoid = 1.0 / (1.0 + exp(-(t - t_switch) / dt_switch))
mz(t) = mz_initial + (mz_final - mz_initial) * sigmoid
```

---

## 🛠️ 扩展方向

### 1. 实际Mumax3仿真

将`mock_mode=False`时实现真实的微磁仿真：
- 生成.mx3脚本文件
- 调用Mumax3执行
- 解析table.txt获取mz结果
- 传递给下一个器件

### 2. 全加器（Full Adder）

在半加器基础上，添加进位输入Cin：
```
Inputs: A, B, Cin
Outputs: CARRY, SUM
```

需要级联2个半加器 + 1个OR门

### 3. 多位加法器

级联多个全加器实现N位加法：
```
4位加法器 = 1个半加器 + 3个全加器
```

### 4. 性能优化

- 减少时序阶段的延迟
- 优化电流幅值
- 降低功耗

### 5. 可靠性分析

- 温度效应
- 工艺偏差
- 噪声容限

---

## 📁 文件结构

```
paso_half_adder/
├── README.md                    # 本文档
├── paso_half_adder.py           # 主仿真脚本
├── tmp/                         # 临时工作目录
└── results/                     # 输出结果
    ├── half_adder_A0B0.png
    ├── half_adder_A0B1.png
    ├── half_adder_A1B0.png
    └── half_adder_A1B1.png
```

---

## 📚 参考文献

Science Advances 2022, DOI: abq6833
Figure 4: Half Adder Implementation

---

## 📧 项目信息

- **创建日期**: 2026-02-07
- **版本**: v1.0
- **状态**: ✅ MOCK模式完成并验证

---

**注意**: 当前使用MOCK模式进行快速验证。实际Mumax3仿真功能待实现。
