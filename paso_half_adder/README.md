# PASO Half Adder Simulation

基于Mumax3的自旋轨道矩（SOT）半加器微磁学仿真。

## 📁 项目结构

```
paso_half_adder/
├── src/                          # 核心源代码
│   ├── paso_half_adder.py       # 主仿真模块
│   └── mumax3_runner.py         # Mumax3执行引擎
│
├── scripts/                      # 工具脚本
│   ├── run_mumax3_test.py       # 测试脚本
│   ├── plot_real_waveforms.py   # 真实波形绘制
│   ├── analyze_dynamics.py      # 动力学分析
│   └── compare_simulations.py   # 对比分析
│
├── examples/                     # 使用示例
│   ├── example_simple.py        # 简单示例
│   └── example_mumax3.py        # Mumax3示例
│
├── tests/                        # 单元测试
│   └── test_mumax3_integration.py
│
├── docs/                         # 文档
│   ├── QUICKSTART.md            # 快速开始
│   ├── CASCADE_LOGIC_EXPLAINED.md
│   └── REAL_WAVEFORMS_EXPLANATION.md
│
├── results/                      # 仿真结果
│   ├── mock/                    # Mock模式结果
│   └── mumax3/                  # Mumax3仿真结果
│
├── tmp/                          # 临时文件
│   └── mumax3/                  # Mumax3工作目录
│
├── run_simulation.py            # 主程序
├── analyze_results.py           # 结果分析
└── README.md                    # 本文件
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# Python依赖
pip install numpy matplotlib

# Mumax3 (Windows)
# 下载: https://mumax.github.io/download/
# 添加到PATH
```

### 2. 运行仿真

```bash
# 单次测试 (A=1, B=1)
python run_simulation.py

# 或使用测试脚本
python scripts/run_mumax3_test.py
```

### 3. 分析结果

```bash
python analyze_results.py
```

### 4. 查看结果

结果保存在：
- `results/mumax3/waveforms.png` - 真实物理波形
- `results/mumax3/switching_details.png` - 翻转细节
- `tmp/mumax3/*.out/table.txt` - 原始数据

## 📖 文档

- [快速开始](docs/QUICKSTART.md)
- [级联逻辑说明](docs/CASCADE_LOGIC_EXPLAINED.md)
- [真实波形解释](docs/REAL_WAVEFORMS_EXPLANATION.md)
- [Mumax3使用指南](docs/MUMAX3_GUIDE.md)

## 🔬 核心特性

- ✅ 真实的SOT参数 (Zeta_y=16.5e-3, Zeta_z=-5.5e-3)
- ✅ 完整的微磁学动力学（过冲、振荡、中间态）
- ✅ 4器件级联拓扑 (NAND → NOR → AND → XOR)
- ✅ 时间分辨磁化演化 mz(t)
- ✅ Mock模式用于快速测试

## 📊 仿真参数

| 参数 | 值 | 说明 |
|------|---|------|
| Grid | 64×32×5 | 网格尺寸 |
| Cell | 2nm×2nm×2nm | 单元尺寸 |
| Ms | 3.76e5 A/m | 饱和磁化强度 |
| Aex | 1.5e-11 J/m | 交换常数 |
| Alpha | 0.5 | 阻尼系数 |
| H_ani | 0.575 T | 各向异性场 |
| Zeta_y | 16.5 mT/mA | Field-like SOT |
| Zeta_z | -5.5 mT/mA | Damping-like SOT |

## 🎯 真值表

| A | B | CARRY | SUM |
|---|---|-------|-----|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 |
| 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | 0 |

## 📝 引用

如果使用本代码，请引用：

```bibtex
@software{paso_half_adder,
  title={PASO Half Adder Simulation},
  author={Your Name},
  year={2026},
  note={Mumax3-based micromagnetic simulation}
}
```

## 📄 许可

MIT License
