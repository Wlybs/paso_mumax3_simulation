# Mumax3 Integration Guide - PASO Half Adder

**Date**: 2026-02-07
**Status**: ✅ Fully Implemented

---

## 概述

本项目现在支持**真实的Mumax3磁动力学仿真**，可以获得真实的磁化翻转波形数据，而不是简化的MOCK模式。

---

## 系统要求

### 1. 安装Mumax3

**下载地址**: https://mumax.github.io/

**安装步骤**:
```bash
# Linux/Mac
wget https://mumax.github.io/download/mumax3.10_linux_amd64.tar.gz
tar -xzf mumax3.10_linux_amd64.tar.gz
sudo mv mumax3 /usr/local/bin/

# 验证安装
mumax3 -v
```

**Windows**:
- 下载Windows版本
- 解压到某个目录
- 将mumax3.exe所在目录添加到PATH环境变量

### 2. Python依赖

```bash
pip install numpy matplotlib
```

---

## 快速开始

### 使用Mumax3模式运行半加器

```python
from paso_half_adder import HalfAdderSimulation

# 创建仿真对象（mock_mode=False 启用Mumax3）
sim = HalfAdderSimulation(mock_mode=False, work_dir="./tmp_mumax3")

# 运行单个测试
carry, sum_out = sim.run_half_adder(A=1, B=1, verbose=True)

# 生成波形图
sim.plot_waveforms(save_dir="results")

print(f"Result: CARRY={carry}, SUM={sum_out}")
```

### 运行测试脚本

```bash
cd paso_half_adder

# 测试Mumax3集成
python test_mumax3_integration.py

# 运行完整真值表测试（需要较长时间）
python paso_half_adder.py --mode mumax3
```

---

## 工作原理

### 1. 仿真流程

```
用户调用 → HalfAdderSimulation → Mumax3Runner → Mumax3
   ↓                                                    ↓
 结果解析 ← 读取table.txt ← 生成.mx3脚本
```

### 2. 器件参数

所有器件使用相同的物理参数（基于论文中的CoFeB材料）：

| 参数 | 值 | 说明 |
|------|-------|------|
| **几何尺寸** |
| Grid | 64 × 32 × 5 cells | 网格大小 |
| Cell size | 2nm × 2nm × 2nm | 单元尺寸 |
| Physical size | 128nm × 64nm × 10nm | 物理尺寸 |
| **材料参数** |
| Ms | 3.76e5 A/m | 饱和磁化强度 |
| Aex | 1.5e-11 J/m | 交换刚度系数 |
| alpha | 0.5 | Gilbert阻尼系数 |
| H_ani | 0.6 T | 垂直各向异性场 |
| **自旋轨道矩** |
| Zeta_y | 13.0e-3 T/mA | 类场力矩系数 |
| Zeta_z | -4.0e-3 T/mA | 类阻尼力矩系数 |
| **时序** |
| Pulse duration | 0.5 ns | 脉冲宽度 |
| Relax time | 1.0 ns | 弛豫时间 |

### 3. 仿真步骤

每个器件的仿真包含以下步骤：

1. **初始化**：设置磁化到初态（+1或-1）
2. **Reset阶段**（Phase 1）：施加控制电流I_control
   - 持续时间：0.5 ns
   - 弛豫：1.0 ns
3. **Logic Input阶段**（Phase 2）：施加输入电流I_input
   - 持续时间：0.5 ns
   - 弛豫：1.0 ns
4. **读取结果**：从table.txt中提取最终mz值

### 4. 自旋轨道矩场计算

Mumax3中的SOT有效场：

```
H_SOT = ζ_y·I·(m × ŷ) + ζ_z·I·(m × ẑ)
```

展开为分量形式：
```
Hx = -ζ_y·I·mz + ζ_z·I·my
Hy = -ζ_z·I·mx
Hz =  ζ_y·I·mx
```

---

## 文件结构

### 生成的文件

使用Mumax3模式后，会在工作目录生成：

```
tmp_mumax3/
├── dev1_1.mx3              # Device 1仿真脚本
├── dev1_1.out/             # Device 1仿真输出
│   ├── table.txt           # 时间序列数据
│   ├── final_m.ovf         # 最终磁化状态
│   └── log.txt             # 仿真日志
├── dev2_2.mx3              # Device 2仿真脚本
├── dev2_2.out/
├── dev3_3.mx3
├── dev3_3.out/
├── dev4_4.mx3
└── dev4_4.out/
```

### 输出数据格式

**table.txt**:
```
# t (s)           mx ()           my ()           mz ()
0.000000e+00     1.000000e-01    0.000000e+00    9.949874e-01
1.000000e-11     1.023456e-01    1.234567e-03    9.938271e-01
...
1.500000e-09     -2.345678e-02   5.678901e-03   -9.973456e-01
```

最后一行的`mz`列即为最终磁化值。

---

## 性能对比

### MOCK模式 vs Mumax3模式

| 特性 | MOCK模式 | Mumax3模式 |
|------|----------|------------|
| **速度** | < 5秒（全部4个测试） | ~5-20分钟（全部4个测试） |
| **精度** | 逻辑级（理想开关） | 物理级（真实磁动力学） |
| **波形** | 简化的sigmoid切换 | 真实的进动和翻转过程 |
| **适用场景** | 快速验证逻辑 | 最终结果、论文数据 |
| **资源需求** | 极低 | 中等（CPU密集） |

### 单个器件仿真时间

- Device 1 (NAND): ~1-2分钟
- Device 2 (NOR): ~1-2分钟
- Device 3 (AND): ~1-2分钟
- Device 4 (XOR): ~1-2分钟

**完整半加器** (4个器件级联): ~5-10分钟/测试

---

## 使用场景

### 场景1：快速原型和调试

```python
# 使用MOCK模式快速验证逻辑
sim_mock = HalfAdderSimulation(mock_mode=True)
carry, sum_out = sim_mock.run_half_adder(A=1, B=1)
# < 1秒完成
```

### 场景2：获取真实数据

```python
# 使用Mumax3获取真实仿真数据
sim_mumax = HalfAdderSimulation(mock_mode=False)
carry, sum_out = sim_mumax.run_half_adder(A=1, B=1, verbose=True)
# ~5分钟完成，得到真实波形
```

### 场景3：对比验证

```python
# 先MOCK验证逻辑
sim_mock = HalfAdderSimulation(mock_mode=True)
carry_mock, sum_mock = sim_mock.run_half_adder(A=1, B=1)

# 再Mumax3验证物理
sim_mumax = HalfAdderSimulation(mock_mode=False)
carry_mumax, sum_mumax = sim_mumax.run_half_adder(A=1, B=1)

# 对比结果
assert carry_mock == carry_mumax, "CARRY mismatch!"
assert sum_mock == sum_mumax, "SUM mismatch!"
```

---

## 高级功能

### 1. 自定义Mumax3参数

```python
from mumax3_runner import Mumax3Runner, Mumax3Config

# 创建自定义配置
config = Mumax3Config(
    Ms=4.0e5,           # 更高的饱和磁化
    alpha=0.3,          # 更低的阻尼
    H_ani=0.8,          # 更高的垂直各向异性
    pulse_duration=1.0e-9  # 更长的脉冲
)

# 使用自定义配置
runner = Mumax3Runner(work_dir="./custom_sim", config=config)

# 单独运行某个器件
mz = runner.simulate_device(
    device_name="test_nand",
    gate_type="NAND",
    I_control=-16.0,
    I_input=16.0,
    initial_mz=1.0
)
```

### 2. 直接访问Mumax3脚本

```python
runner = Mumax3Runner(work_dir="./tmp")

# 生成脚本但不运行
script_path = runner.generate_mx3_script(
    device_name="my_device",
    gate_type="NAND",
    I_control=-16.0,
    I_input=16.0
)

print(f"Script saved to: {script_path}")

# 手动运行
runner.run_mumax3(script_path, verbose=True)

# 手动解析结果
mz = runner.parse_table_output("my_device")
```

### 3. 批量参数扫描

```python
import numpy as np

runner = Mumax3Runner()

# 扫描不同的输入电流
currents = np.linspace(0, 20, 21)  # 0 to 20 mA
results = []

for I in currents:
    mz = runner.simulate_device(
        device_name=f"sweep_{int(I)}mA",
        gate_type="NAND",
        I_control=-16.0,
        I_input=I,
        verbose=False
    )
    results.append((I, mz))
    print(f"I = {I:.1f} mA → mz = {mz:.4f}")

# 绘制I-mz曲线
import matplotlib.pyplot as plt
I_vals = [r[0] for r in results]
mz_vals = [r[1] for r in results]

plt.plot(I_vals, mz_vals, 'o-')
plt.axhline(y=0, color='k', linestyle='--')
plt.xlabel('Input Current (mA)')
plt.ylabel('Final mz')
plt.title('NAND Gate Switching Curve')
plt.grid(True)
plt.savefig('switching_curve.png', dpi=300)
```

---

## 故障排查

### 问题1: mumax3 not found

**错误**:
```
[ERROR] mumax3 executable not found in PATH
```

**解决**:
```bash
# 检查mumax3是否安装
which mumax3
mumax3 -v

# 如果未安装，下载并安装
# https://mumax.github.io/

# 添加到PATH（临时）
export PATH=$PATH:/path/to/mumax3

# 添加到PATH（永久，添加到~/.bashrc）
echo 'export PATH=$PATH:/path/to/mumax3' >> ~/.bashrc
source ~/.bashrc
```

### 问题2: 仿真超时

**错误**:
```
[ERROR] Mumax3 simulation timed out
```

**原因**: 仿真时间过长（>5分钟）

**解决**: 在mumax3_runner.py中增加timeout
```python
result = subprocess.run(
    ['mumax3', '-f', script_name],
    timeout=600  # 增加到10分钟
)
```

### 问题3: table.txt解析失败

**错误**:
```
[ERROR] No data in table file
```

**检查**:
```bash
# 查看输出目录
ls -la tmp_mumax3/dev1_1.out/

# 查看table.txt内容
cat tmp_mumax3/dev1_1.out/table.txt

# 查看log.txt错误信息
cat tmp_mumax3/dev1_1.out/log.txt
```

### 问题4: 结果不符合预期

**问题**: Mumax3结果与MOCK不一致

**可能原因**:
1. SOT参数不匹配
2. 初始磁化方向错误
3. 电流值设置不当

**调试**:
```python
# 打开详细输出
sim = HalfAdderSimulation(mock_mode=False)
mz = sim.run_single_device_mumax3(
    'dev1',
    {'IA': 8.0, 'IB': 8.0},
    verbose=True  # 查看详细信息
)

# 手动检查.mx3脚本
# 查看 tmp_mumax3/dev1_1.mx3
```

---

## 最佳实践

### 1. 开发流程

```
1. MOCK模式验证逻辑 (< 5秒)
   ↓
2. 单个测试用例的Mumax3验证 (~5分钟)
   ↓
3. 完整真值表的Mumax3验证 (~20分钟)
   ↓
4. 参数优化和扫描 (视情况而定)
```

### 2. 资源管理

```python
# 定期清理临时文件
import shutil

# 删除旧的仿真输出
shutil.rmtree("./tmp_mumax3", ignore_errors=True)

# 或者使用不同的工作目录
sim = HalfAdderSimulation(
    mock_mode=False,
    work_dir=f"./sim_{timestamp}"
)
```

### 3. 并行化（未来功能）

目前每个器件串行仿真。未来可以：

```python
# 伪代码：并行仿真多个器件
from multiprocessing import Pool

def simulate_device_wrapper(args):
    device_key, inputs = args
    return sim.run_single_device_mumax3(device_key, inputs)

with Pool(4) as pool:
    results = pool.map(simulate_device_wrapper, device_list)
```

---

## 扩展方向

### 1. 时间分辨波形

当前只返回最终mz值。未来可以：

```python
# 提取完整时间序列
def get_time_series(device_name):
    table_file = f"tmp_mumax3/{device_name}.out/table.txt"
    data = np.loadtxt(table_file)

    t = data[:, 0]   # 时间
    mx = data[:, 1]  # mx
    my = data[:, 2]  # my
    mz = data[:, 3]  # mz

    return t, mx, my, mz

# 绘制真实的磁化演化
t, mx, my, mz = get_time_series("dev1_1")
plt.plot(t*1e9, mz)  # 转换为ns
plt.xlabel('Time (ns)')
plt.ylabel('mz')
plt.show()
```

### 2. 温度效应

```python
# 在Mumax3Config中添加温度
config = Mumax3Config(
    temperature=300,  # K
    ...
)

# 在.mx3脚本中添加
# ThermSeed(1)
# Temp = 300
```

### 3. 噪声模型

```python
# 添加电流噪声
I_noise = np.random.normal(0, 0.5)  # 0.5mA标准差
I_input_noisy = I_input + I_noise
```

---

## 参考资料

1. **Mumax3官方文档**: https://mumax.github.io/
2. **论文**: Science Advances 2022, DOI: abq6833
3. **项目文档**:
   - README.md - 项目概述
   - QUICKSTART.md - 快速开始
   - PROJECT_SUMMARY.md - 技术深度分析
   - VISUALIZATION_UPDATE.md - 可视化说明

---

## 版本历史

**v2.0** (2026-02-07)
- ✅ 实现Mumax3集成
- ✅ 真实磁动力学仿真
- ✅ 自动脚本生成和结果解析
- ✅ 测试框架完整

**v1.0** (2026-02-07)
- ✅ MOCK模式实现
- ✅ 半加器逻辑验证
- ✅ 可视化系统

---

**问题反馈**: 请在项目目录中创建issue或查看现有文档。

**下一步**: 运行 `python test_mumax3_integration.py` 开始测试！
