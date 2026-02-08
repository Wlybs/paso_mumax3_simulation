# 快速开始指南

## 🚀 5分钟上手PASO半加器仿真

### 步骤1：检查环境

确保已安装：
```bash
python --version  # Python 3.7+
pip list | grep -E "numpy|matplotlib"  # 需要numpy和matplotlib
```

如果缺少依赖：
```bash
pip install numpy matplotlib
```

### 步骤2：运行仿真

```bash
cd paso_half_adder
python paso_half_adder.py
```

**预期输出**（约5秒）：
```
======================================================================
PASO Half Adder: Truth Table Test
======================================================================

[OK] Waveform plot saved to: results/half_adder_A0B0.png
[OK] Waveform plot saved to: results/half_adder_A0B1.png
[OK] Waveform plot saved to: results/half_adder_A1B0.png
[OK] Waveform plot saved to: results/half_adder_A1B1.png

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

[SUCCESS] All tests PASSED! Half Adder working correctly.
```

### 步骤3：查看结果

```bash
cd results
ls -lh  # 查看生成的PNG文件
```

使用图片查看器打开任意一张PNG：
```bash
# Windows
start half_adder_A1B1.png

# Linux/Mac
open half_adder_A1B1.png
```

---

## 📊 理解波形图

每张图包含**4行子图**：

### Row 1: 控制电流 (I_control)
- **红色脉冲**在3.5-4.5ns
- 这是Phase 1的复位脉冲
- 将所有器件复位到初始状态

### Row 2: 供应电流 (I_supply)
- **蓝色脉冲**分三段：
  - 13.5-14.5ns: 32mA（Dev1供电）
  - 18.5-19.5ns: 16mA（Dev2,3供电）
  - 23.5-24.5ns: 16mA（Dev4供电）

### Row 3: 输入电流 (I_inputs)
- **绿色/橙色线**在5.0-10.0ns
- 绿色 = I_A（输入A）
- 橙色 = I_B（输入B）
- +8mA = 逻辑1，-8mA = 逻辑0

### Row 4: 输出磁化 (Outputs)
- **紫色线** = CARRY（Dev3的mz）
- **深橙色线** = SUM（Dev4的mz）
- mz > 0 → 逻辑1
- mz < 0 → 逻辑0

**关键时刻**：
- ~14ns: CARRY切换
- ~24ns: SUM切换

---

## 🔬 自定义测试

### 测试单个输入组合

编辑`paso_half_adder.py`，修改`main()`函数：

```python
def main():
    sim = HalfAdderSimulation(mock_mode=True)

    # 只测试A=1, B=1的情况
    carry, sum_out = sim.run_half_adder(A=1, B=1, verbose=True)

    # 生成波形图
    sim.plot_waveforms(save_path="results/my_test.png")

    print(f"\nResult: CARRY={carry}, SUM={sum_out}")
```

### 批量测试不同输入

```python
def main():
    sim = HalfAdderSimulation(mock_mode=True)

    test_inputs = [(0, 0), (0, 1), (1, 0), (1, 1)]

    for A, B in test_inputs:
        carry, sum_out = sim.run_half_adder(A, B, verbose=False)
        print(f"A={A}, B={B} → CARRY={carry}, SUM={sum_out}")
```

---

## 🛠️ 高级用法

### 修改时序参数

在`__init__`方法中修改：

```python
# 缩短总时间（加速仿真）
self.total_time = 15.0  # 从25ns改为15ns

# 修改Phase时间
self.phases[0] = PhaseConfig('Phase 1: Reset', 2.0, 3.0, '...')
```

### 添加新的器件

```python
self.devices['dev5'] = DeviceConfig(
    name='Device 5 (Custom)',
    gate_type='NAND',
    I_control=-16.0,
    I_supply=16.0,
    supply_time=(25.5, 26.5)
)
```

### 导出数据到CSV

```python
def save_waveforms_to_csv(self):
    waveforms = self.generate_waveforms()

    import pandas as pd
    df = pd.DataFrame({
        'time': self.time,
        'I_control': waveforms['I_control'],
        'I_supply': waveforms['I_supply'],
        'IA': waveforms['IA'],
        'IB': waveforms['IB'],
        'mz_carry': waveforms['mz_carry'],
        'mz_sum': waveforms['mz_sum']
    })

    df.to_csv('results/waveforms.csv', index=False)
    print("Waveforms saved to CSV")
```

---

## 🐛 故障排查

### 问题1: ModuleNotFoundError: No module named 'numpy'

**解决**：
```bash
pip install numpy matplotlib
```

### 问题2: 波形图没有生成

**检查**：
```bash
ls results/
```

如果`results/`目录不存在：
```bash
mkdir results
python paso_half_adder.py
```

### 问题3: 测试失败

**可能原因**：修改了物理模型

**解决**：恢复原始的`run_single_device_mumax3`方法，或检查逻辑规则是否正确

### 问题4: UnicodeEncodeError

**原因**：Windows终端不支持某些Unicode字符

**解决**：脚本已修复，使用`[OK]`代替`✓`

---

## 📈 性能提示

### MOCK模式 vs 真实仿真

| 特性 | MOCK模式 | 真实Mumax3 |
|------|----------|------------|
| 速度 | < 5秒 | 几分钟 |
| 精度 | 逻辑级 | 物理级 |
| 用途 | 快速验证 | 最终结果 |

**建议工作流**：
1. 先用MOCK模式验证逻辑
2. 确认无误后切换到真实仿真
3. 对比两种模式的结果

### 加速MOCK模式

减少时间分辨率：
```python
self.dt = 0.05  # 从0.01改为0.05（5倍加速）
```

只生成关键测试：
```python
test_cases = [(1, 1)]  # 只测试一种情况
```

---

## 🎓 学习路径

### 初学者（第1天）
1. 运行默认脚本
2. 查看所有波形图
3. 理解4个器件的作用

### 进阶（第2-3天）
1. 修改输入组合
2. 调整时序参数
3. 添加自定义输出

### 高级（第4-7天）
1. 实现真实Mumax3仿真
2. 添加噪声模型
3. 扩展到全加器

---

## 💡 实用技巧

### 技巧1: 快速查看特定测试

```bash
# 只查看A=1, B=1的波形
python -c "
from paso_half_adder import HalfAdderSimulation
sim = HalfAdderSimulation()
sim.run_half_adder(1, 1, verbose=True)
sim.plot_waveforms('results/test.png')
"
```

### 技巧2: 批量导出

```bash
# 生成所有测试的波形并保存
for A in 0 1; do
  for B in 0 1; do
    python paso_half_adder.py
  done
done
```

### 技巧3: 对比不同时序

修改时序参数，生成多组图，对比差异：
```python
# 快速时序版本
sim_fast = HalfAdderSimulation()
sim_fast.total_time = 15.0
sim_fast.run_half_adder(1, 1)
sim_fast.plot_waveforms('results/fast.png')

# 标准时序版本
sim_std = HalfAdderSimulation()
sim_std.total_time = 25.0
sim_std.run_half_adder(1, 1)
sim_std.plot_waveforms('results/std.png')
```

---

## 📚 延伸阅读

1. **README.md** - 完整项目说明
2. **PROJECT_SUMMARY.md** - 技术深度解析
3. **paso_half_adder.py** - 源代码（含详细注释）
4. **Science Advances 2022** - 原始论文

---

## 🤝 获取帮助

遇到问题？
1. 检查本文档的"故障排查"部分
2. 查看代码注释
3. 阅读PROJECT_SUMMARY.md的技术细节

---

**祝你使用愉快！🎉**
