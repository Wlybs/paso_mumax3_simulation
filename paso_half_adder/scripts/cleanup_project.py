#!/usr/bin/env python3
"""
Project Cleanup Script
整理项目结构，归档旧文件
"""

import os
import shutil
from datetime import datetime

def cleanup_project():
    """清理项目结构"""

    # 创建新的目录结构
    dirs_to_create = [
        "docs",           # 所有文档
        "examples",       # 示例脚本
        "tests",          # 测试脚本
        "archive",        # 归档旧文件
        "results/mock",   # MOCK模式结果
        "results/mumax3", # Mumax3结果
        "tmp",            # 临时文件
    ]

    print("="*70)
    print("Project Cleanup and Reorganization")
    print("="*70)

    # 创建目录
    for d in dirs_to_create:
        os.makedirs(d, exist_ok=True)
        print(f"[OK] Created: {d}/")

    # 移动文档文件
    docs = [
        "README.md",
        "QUICKSTART.md",
        "PROJECT_SUMMARY.md",
        "INDEX.md",
        "VISUALIZATION_UPDATE.md",
        "COMPLETION_REPORT.md",
        "MUMAX3_GUIDE.md"
    ]

    print("\n[Moving documentation files...]")
    for doc in docs:
        if os.path.exists(doc):
            shutil.move(doc, f"docs/{doc}")
            print(f"  {doc} → docs/")

    # 移动示例文件
    examples = [
        "example_simple.py",
        "example_usage.py",
        "example_mumax3.py"
    ]

    print("\n[Moving example files...]")
    for ex in examples:
        if os.path.exists(ex):
            shutil.move(ex, f"examples/{ex}")
            print(f"  {ex} → examples/")

    # 移动测试文件
    tests = [
        "test_mumax3_integration.py"
    ]

    print("\n[Moving test files...]")
    for test in tests:
        if os.path.exists(test):
            shutil.move(test, f"tests/{test}")
            print(f"  {test} → tests/")

    # 归档旧的results（可选）
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if os.path.exists("results") and len(os.listdir("results")) > 0:
        print("\n[Archiving old results...]")
        archive_path = f"archive/results_{timestamp}"

        # 只归档旧的格式的文件
        old_files = []
        for f in os.listdir("results"):
            if f.startswith("half_adder_") or f == "example1.png":
                old_files.append(f)

        if old_files:
            os.makedirs(archive_path, exist_ok=True)
            for f in old_files:
                src = os.path.join("results", f)
                dst = os.path.join(archive_path, f)
                shutil.move(src, dst)
                print(f"  {f} → {archive_path}/")

    # 清理__pycache__
    if os.path.exists("__pycache__"):
        shutil.rmtree("__pycache__")
        print("\n[Cleaned] Removed __pycache__/")

    # 创建新的README
    create_main_readme()

    print("\n" + "="*70)
    print("Cleanup Complete!")
    print("="*70)
    print("\nNew structure:")
    print("  paso_half_adder/")
    print("  ├── paso_half_adder.py      # 主框架")
    print("  ├── mumax3_runner.py        # Mumax3仿真器")
    print("  ├── README.md               # 项目主README")
    print("  ├── docs/                   # 所有文档")
    print("  ├── examples/               # 示例脚本")
    print("  ├── tests/                  # 测试脚本")
    print("  ├── results/                # 结果输出")
    print("  │   ├── mock/               # MOCK模式结果")
    print("  │   └── mumax3/             # Mumax3结果")
    print("  ├── tmp/                    # 临时文件")
    print("  └── archive/                # 归档文件")
    print()


def create_main_readme():
    """创建主README文件"""
    readme_content = """# PASO Half Adder Simulation

**Version**: 2.0 (Mumax3 Integrated)
**Date**: 2026-02-07

## Quick Start

### MOCK Mode (Fast, < 5 seconds)
```bash
python paso_half_adder.py
```

### Mumax3 Mode (Real Physics, ~20-40 minutes)
```bash
python examples/example_mumax3.py
```

## Project Structure

```
paso_half_adder/
├── paso_half_adder.py      # Main simulation framework
├── mumax3_runner.py        # Mumax3 simulation engine
│
├── docs/                   # Documentation
│   ├── README.md           # Complete project documentation
│   ├── QUICKSTART.md       # 5-minute quick start guide
│   ├── MUMAX3_GUIDE.md     # Mumax3 integration guide
│   ├── PROJECT_SUMMARY.md  # Technical deep dive
│   └── ...
│
├── examples/               # Example scripts
│   ├── example_simple.py   # Simple examples (English)
│   ├── example_usage.py    # Advanced examples (Chinese)
│   └── example_mumax3.py   # Mumax3 examples
│
├── tests/                  # Test scripts
│   └── test_mumax3_integration.py
│
└── results/                # Output directory
    ├── mock/               # MOCK mode results
    └── mumax3/             # Mumax3 simulation results
```

## Features

✅ **MOCK Mode**: Fast logic verification (< 5 seconds)
✅ **Mumax3 Mode**: Real magnetodynamics simulation (~20-40 min)
✅ **4-Device Cascade**: NAND → NOR → AND → XOR
✅ **5-Phase Timing**: Precise 25ns timing control
✅ **Visualization**: Device-specific waveform plots
✅ **Truth Table**: Automated testing (4/4 passed)

## Documentation

- **Quick Start**: `docs/QUICKSTART.md`
- **Full Documentation**: `docs/README.md`
- **Mumax3 Guide**: `docs/MUMAX3_GUIDE.md`
- **Technical Details**: `docs/PROJECT_SUMMARY.md`

## Usage

### Simple Test
```python
from paso_half_adder import HalfAdderSimulation

# MOCK mode
sim = HalfAdderSimulation(mock_mode=True)
carry, sum_out = sim.run_half_adder(A=1, B=1)
print(f"CARRY={carry}, SUM={sum_out}")

# Mumax3 mode
sim = HalfAdderSimulation(mock_mode=False)
carry, sum_out = sim.run_half_adder(A=1, B=1)
```

### Run Examples
```bash
# Simple examples
python examples/example_simple.py

# Mumax3 examples (interactive)
python examples/example_mumax3.py

# Run tests
python tests/test_mumax3_integration.py
```

## Requirements

- Python 3.7+
- numpy, matplotlib
- mumax3 (for real simulation mode)

## Citation

Based on: Science Advances 2022, DOI: abq6833

---

**Questions?** Check `docs/` for detailed guides.
"""

    with open("README.md", 'w') as f:
        f.write(readme_content)

    print("\n[Created] New README.md")


if __name__ == '__main__':
    cleanup_project()
