# PASO Half Adder - Project Structure

## 📁 Directory Layout

```
paso_half_adder/
│
├── 📄 run_simulation.py          # 主程序 - 运行Mumax3仿真
├── 📄 analyze_results.py         # 分析工具 - 分析仿真结果
├── 📄 README.md                  # 项目说明
├── 📄 PROJECT_STRUCTURE.md       # 本文件
├── 📄 .gitignore                 # Git忽略文件
│
├── 📂 src/                       # 核心源代码
│   ├── paso_half_adder.py       #   主仿真模块
│   ├── mumax3_runner.py         #   Mumax3执行引擎
│   └── __init__.py              #   包初始化
│
├── 📂 scripts/                   # 工具脚本
│   ├── run_mumax3_test.py       #   单次测试脚本
│   ├── plot_real_waveforms.py   #   真实波形绘制
│   ├── analyze_dynamics.py      #   动力学分析
│   ├── compare_simulations.py   #   对比分析
│   ├── plot_real_dynamics.py    #   动力学可视化
│   ├── test_combined_plot.py    #   组合图测试
│   └── cleanup_project.py       #   项目清理工具
│
├── 📂 examples/                  # 使用示例
│   ├── example_simple.py        #   简单Mock模式示例
│   ├── example_mumax3.py        #   Mumax3模式示例
│   └── example_usage.py         #   综合使用示例
│
├── 📂 tests/                     # 单元测试
│   └── test_mumax3_integration.py  # Mumax3集成测试
│
├── 📂 docs/                      # 文档
│   ├── INDEX.md                 #   文档索引
│   ├── QUICKSTART.md            #   快速开始
│   ├── MUMAX3_GUIDE.md          #   Mumax3使用指南
│   ├── CASCADE_LOGIC_EXPLAINED.md    # 级联逻辑说明
│   ├── REAL_WAVEFORMS_EXPLANATION.md # 真实波形解释
│   ├── PROJECT_SUMMARY.md       #   项目总结
│   ├── COMPLETION_REPORT.md     #   完成报告
│   └── VISUALIZATION_UPDATE.md  #   可视化更新说明
│
├── 📂 results/                   # 仿真结果
│   ├── mock/                    #   Mock模式结果
│   │   ├── A0B0_*.png
│   │   ├── A0B1_*.png
│   │   ├── A1B0_*.png
│   │   └── A1B1_*.png
│   │
│   └── mumax3/                  #   Mumax3仿真结果
│       ├── waveforms.png                    # 最新：真实物理波形
│       ├── switching_details.png            # 最新：翻转细节
│       ├── A1B1_real_waveforms.png         # 真实波形
│       ├── magnetization_dynamics_analysis.png  # 动力学分析
│       ├── magnetization_trajectory_3d.png      # 3D轨迹
│       └── comparison_old_vs_new.png           # 新旧对比
│
├── 📂 tmp/                       # 临时文件
│   ├── mock/                    #   Mock模式临时文件
│   └── mumax3/                  #   Mumax3工作目录
│       ├── dev1_*.mx3           #     Mumax3脚本
│       ├── dev1_*.out/          #     Device 1输出
│       │   ├── table.txt        #       时间序列数据
│       │   ├── final_m.ovf      #       最终磁化
│       │   └── log.txt          #       日志
│       ├── dev2_*.out/          #     Device 2输出
│       ├── dev3_*.out/          #     Device 3输出
│       └── dev4_*.out/          #     Device 4输出
│
└── 📂 archive/                   # 归档文件
    └── results_20260207_184438/ #   旧版结果归档
```

---

## 🚀 Quick Reference

### 运行仿真
```bash
python run_simulation.py
```

### 分析结果
```bash
python analyze_results.py
```

### 单次测试
```bash
python scripts/run_mumax3_test.py
```

### Mock模式测试
```bash
python examples/example_simple.py
```

---

## 📦 Core Modules

### `src/paso_half_adder.py`
**主仿真模块**
- Class: `HalfAdderSimulation`
- Method: `run_half_adder(A, B, verbose=False)`
- Modes: Mock / Mumax3
- Features: 4-device cascade, waveform generation

### `src/mumax3_runner.py`
**Mumax3执行引擎**
- Class: `Mumax3Runner`
- Method: `simulate_device(...)`
- Features: Script generation, execution, result parsing

---

## 📊 Important Files

### Results
| File | Description |
|------|-------------|
| `waveforms.png` | 最新的真实物理波形（4相位） |
| `switching_details.png` | 翻转过程放大图 |
| `A1B1_real_waveforms.png` | 完整测试案例波形 |

### Data
| File | Description |
|------|-------------|
| `tmp/mumax3/dev*_*.out/table.txt` | 时间分辨磁化数据 |
| `tmp/mumax3/dev*_*.out/final_m.ovf` | 最终磁化分布 |

### Documentation
| File | Description |
|------|-------------|
| `QUICKSTART.md` | 5分钟快速上手 |
| `CASCADE_LOGIC_EXPLAINED.md` | 级联逻辑详解 |
| `REAL_WAVEFORMS_EXPLANATION.md` | 真实波形vs理想波形 |

---

## 🔧 Configuration

### Simulation Parameters
Parameters are defined in `src/mumax3_runner.py`:

```python
@dataclass
class Mumax3Config:
    grid_size = (64, 32, 5)
    cell_size = (2e-9, 2e-9, 2e-9)
    Ms = 3.76e5          # A/m
    Aex = 1.5e-11        # J/m
    alpha = 0.5          # Damping
    H_ani = 0.575        # T
    Zeta_y = 16.5e-3     # T/mA (field-like)
    Zeta_z = -5.5e-3     # T/mA (damping-like)
```

---

## 📝 Development Workflow

### 1. Make Changes
Edit files in `src/` or `scripts/`

### 2. Test
```bash
python scripts/run_mumax3_test.py
```

### 3. Analyze
```bash
python analyze_results.py
```

### 4. Document
Update relevant `.md` files in `docs/`

---

## 🗂️ File Naming Convention

### Scripts
- `run_*.py` - Executable scripts
- `plot_*.py` - Plotting/visualization
- `analyze_*.py` - Analysis tools
- `test_*.py` - Test scripts
- `example_*.py` - Example usage

### Results
- `A{A}B{B}_*.png` - Test case results
- `*_waveforms.png` - Waveform plots
- `*_dynamics.png` - Dynamics analysis
- `*_details.png` - Detailed views

### Data
- `dev{N}_{counter}.mx3` - Mumax3 scripts
- `dev{N}_{counter}.out/` - Output directories
- `table.txt` - Time-series data
- `final_m.ovf` - Final magnetization

---

## 🔍 Finding What You Need

### "I want to run a simulation"
→ `run_simulation.py` or `scripts/run_mumax3_test.py`

### "I want to analyze results"
→ `analyze_results.py` or `scripts/analyze_dynamics.py`

### "I want to plot waveforms"
→ `scripts/plot_real_waveforms.py`

### "I want to understand the code"
→ `src/paso_half_adder.py` (main logic)

### "I want to understand the physics"
→ `docs/REAL_WAVEFORMS_EXPLANATION.md`

### "I want to understand cascade logic"
→ `docs/CASCADE_LOGIC_EXPLAINED.md`

### "I need examples"
→ `examples/`

### "I need documentation"
→ `docs/INDEX.md`

---

## 📈 Version History

| Version | Date | Changes |
|---------|------|---------|
| v1.0 | 2026-02-07 | Initial structure |
| v1.1 | 2026-02-07 | Added real waveform plotting |
| v1.2 | 2026-02-07 | Reorganized project structure |

---

**Last Updated:** 2026-02-07
**Maintained by:** Claude Code + User
