# PASO Logic Gates Simulation

基于Science Advances 2022论文（Wang et al., DOI: abq6833）实现的PASO（Perpendicular Anisotropy Spin-Orbit）逻辑门仿真项目。

## 📁 目录结构

```
paso_simulation/
├── README.md                  # 本文件
│
├── docs/                      # 📚 参考文献
│   ├── sciadv.abq6833.pdf            # 论文原文
│   └── sciadv.abq6833_sm.pdf         # 论文补充材料
│
├── simulations/               # 🎯 仿真脚本（复位电流架构）
│   ├── paso_nand_correct.mx3         # NAND门 (IC=-16mA)
│   ├── paso_nor_correct.mx3          # NOR门 (IC=+16mA)
│   └── paso_not_correct.mx3          # NOT门 (IC=0mA)
│
├── outputs/                   # 📊 仿真输出数据
│   ├── paso_nand_correct.out/        # NAND仿真结果 (112KB)
│   ├── paso_nor_correct.out/         # NOR仿真结果 (112KB)
│   └── paso_not_correct.out/         # NOT仿真结果 (28KB)
│
├── scripts/                   # 🐍 Python分析脚本
│   ├── plot_correct_waveforms.py     # 生成IA/IB/IC/OUT波形图
│   └── verify_logic_results.py       # 验证仿真结果
│
├── results/                   # 🖼️ 最终结果
│   ├── paso_correct_waveforms.png    # 完整波形图
│   └── SIMULATION_RESULTS.md         # 详细结果报告
│
└── archive/                   # 🗄️ 历史版本归档
    ├── old_simulations/              # 旧版仿真脚本和数据
    ├── old_scripts/                  # 旧版Python脚本
    └── old_plots/                    # 旧版图片
```

## 🎯 项目概述

### 实现方法：复位电流架构

**核心发现**：IC是**复位电流**（Reset Current），不是偏置电流。

**操作时序**（每个测试3.0ns）：
1. **复位阶段**：施加IC电流（0.5ns）将磁化复位到初始状态
2. **弛豫阶段**：去除电流，磁化稳定（1.0ns）
3. **输入阶段**：施加IA+IB输入电流（0.5ns）
4. **弛豫阶段**：去除电流，读取最终状态（1.0ns）

### 器件物理规则

- **初始状态 mz = +1**：当 I_input = +16mA 时，翻转到 mz = -1
- **初始状态 mz = -1**：当 I_input = -16mA 时，翻转到 mz = +1

### 逻辑编码

- **逻辑 0** → -8mA
- **逻辑 1** → +8mA

### 三种逻辑门配置

| 门类型 | IC复位电流 | 初始状态 | 测试序列 |
|--------|-----------|---------|---------|
| NAND   | -16mA     | mz = +1 | 00, 10, 01, 11 |
| NOR    | +16mA     | mz = -1 | 00, 10, 01, 11 |
| NOT    | 0mA       | 无复位   | 0, 1 (IA=IB) |

## 📊 仿真结果

### 成功率

- **NAND门**: 100% (4/4测试通过) ✅
- **NOR门**: 75% (3/4测试通过) ⚠️
- **NOT门**: 100% (2/2测试通过) ✅
- **总计**: 90% (9/10测试通过)

详细结果请查看：`results/SIMULATION_RESULTS.md`

### 已知问题

**NOR Test 1失败**：输入00 (I=-16mA)应该翻转到mz=+1，但最终弛豫后回到mz=-0.598。

**原因**：从-z到+z的翻转在当前参数下（H_ani=0.575T, SOT=16.5/-5.5 mT/mA）是边缘稳定的，弛豫时被PMA拉回-z状态。

## 🚀 快速开始

### 运行仿真

```bash
cd simulations/
mumax3 paso_nand_correct.mx3
mumax3 paso_nor_correct.mx3
mumax3 paso_not_correct.mx3
```

### 生成波形图

```bash
cd ..
python scripts/plot_correct_waveforms.py
```

### 验证结果

```bash
python scripts/verify_logic_results.py
```

## 📝 参数设置

### 材料参数

- **饱和磁化强度 (Ms)**: 3.76×10⁵ A/m
- **各向异性场 (H_ani)**: 0.575 T
- **交换常数 (Aex)**: 1.5×10⁻¹¹ J/m
- **阻尼系数 (α)**: 0.5

### SOT参数

- **ζ_y**: 16.5 mT/mA (场状SOT)
- **ζ_z**: -5.5 mT/mA (阻尼状SOT)

### 时序参数

- **脉冲持续时间**: 0.5 ns
- **弛豫时间**: 1.0 ns
- **单次测试总时长**: 3.0 ns

## 📚 参考文献

Science Advances 2022, DOI: abq6833

## 📧 项目信息

- **创建日期**：2026-02-07
- **最后更新**：2026-02-07

---

**注意**：后续开发请直接修改现有文件，不要创建新文件。