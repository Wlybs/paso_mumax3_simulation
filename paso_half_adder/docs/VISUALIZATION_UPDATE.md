# Visualization Update - PASO Half Adder

**Date**: 2026-02-07
**Version**: 2.0

---

## Summary of Changes

The visualization system has been **completely redesigned** to show device-specific signals across 4 separate plots, rather than showing all signals for each test case in a single 4-row subplot.

---

## Old Visualization (v1.0)

### Structure
- **4 PNG files** (one per test case: A0B0, A0B1, A1B0, A1B1)
- Each file contained a **4-row subplot**:
  - Row 1: Merged I_control signal
  - Row 2: Merged I_supply signal
  - Row 3: IA and IB inputs
  - Row 4: mz_carry and mz_sum outputs (magnetization)

### Files Generated
```
results/half_adder_A0B0.png
results/half_adder_A0B1.png
results/half_adder_A1B0.png
results/half_adder_A1B1.png
```

---

## New Visualization (v2.0)

### Structure
- **16 PNG files** (4 plot types × 4 test cases)
- Each test case generates 4 separate plots showing device-specific signals

### Plot Types

#### 1. Control Signals (`A{A}B{B}_control_signals.png`)
- **4 subplots** (top to bottom):
  - Device 1 control current vs time
  - Device 2 control current vs time
  - Device 3 control current vs time
  - Device 4 control current vs time
- Shows individual I_control for each device during Phase 1 reset (3.5-4.5 ns)

#### 2. Supply Signals (`A{A}B{B}_supply_signals.png`)
- **4 subplots** (top to bottom):
  - Device 1 supply current vs time (13.5-14.5 ns, 32 mA)
  - Device 2 supply current vs time (18.5-19.5 ns, 16 mA)
  - Device 3 supply current vs time (18.5-19.5 ns, 16 mA)
  - Device 4 supply current vs time (23.5-24.5 ns, 16 mA)
- Shows individual I_supply for each device during their active phases

#### 3. Input Signals (`A{A}B{B}_input_signals.png`)
- **2 subplots** (top to bottom):
  - IA input current vs time
  - IB input current vs time
- Shows logic inputs during Phase 2 (5.0-10.0 ns)
- ±8 mA for logic 1/0

#### 4. Output Signals (`A{A}B{B}_output_signals.png`)
- **2 subplots** (top to bottom):
  - Device 3 (AND/CARRY) output current vs time
  - Device 4 (XOR/SUM) output current vs time
- Shows output currents (not magnetization) during device active phases
- Includes result annotation (CARRY=X, SUM=X)

### Files Generated (Example for A=1, B=1)
```
results/A1B1_control_signals.png
results/A1B1_supply_signals.png
results/A1B1_input_signals.png
results/A1B1_output_signals.png
```

---

## Code Changes

### 1. Modified `generate_waveforms()` Method

**Old behavior**: Returned merged signals
```python
waveforms = {
    'I_control': [...],    # Single merged control signal
    'I_supply': [...],     # Single merged supply signal
    'IA': [...],
    'IB': [...],
    'mz_carry': [...],     # Magnetization output
    'mz_sum': [...]        # Magnetization output
}
```

**New behavior**: Returns device-specific signals
```python
waveforms = {
    'I_control_dev1': [...],  # Individual control currents
    'I_control_dev2': [...],
    'I_control_dev3': [...],
    'I_control_dev4': [...],
    'I_supply_dev1': [...],   # Individual supply currents
    'I_supply_dev2': [...],
    'I_supply_dev3': [...],
    'I_supply_dev4': [...],
    'IA': [...],              # Input currents (unchanged)
    'IB': [...],
    'I_out_dev3': [...],      # Output currents (not mz)
    'I_out_dev4': [...]
}
```

### 2. Completely Rewrote `plot_waveforms()` Method

**Old signature**:
```python
def plot_waveforms(self, save_path: str = None)
```
- Generated 1 PNG file with 4-row subplot

**New signature**:
```python
def plot_waveforms(self, save_dir: str = "results")
```
- Generates 4 PNG files automatically
- File names include test case prefix: `A{A}B{B}_*.png`

### 3. Updated Example Scripts

Both `example_simple.py` and `example_usage.py` have been updated:
- Changed from `sim.plot_waveforms(save_path="...")` to `sim.plot_waveforms(save_dir="...")`
- Updated waveform analysis code to use new keys (`I_out_dev3`, `I_out_dev4` instead of `mz_carry`, `mz_sum`)

---

## Advantages of New Design

### 1. **Device-Level Clarity**
- Each device's signals are clearly separated
- Easy to see individual device behavior
- No confusion from merged signals

### 2. **Better Timing Visualization**
- Each device's control and supply timing is clearly visible
- Shaded regions show active phases for each device
- Individual y-axis ranges optimized per device

### 3. **Physical Accuracy**
- Output signals shown as **currents** (I_out) rather than magnetization (mz)
- More aligned with actual measurement in experiments
- Easier to understand cascade connections

### 4. **Scalability**
- Can easily add more devices without cluttering plots
- Each plot type has consistent structure across test cases
- Facilitates comparison between test cases for same signal type

### 5. **Debugging-Friendly**
- Device-by-device signal inspection
- Easy to identify which device is misbehaving
- Timing issues immediately visible per device

---

## Usage Examples

### Run Main Simulation
```bash
python paso_half_adder.py
```
Generates 16 plots (4 test cases × 4 plot types):
```
results/A0B0_control_signals.png
results/A0B0_supply_signals.png
results/A0B0_input_signals.png
results/A0B0_output_signals.png
... (and 12 more for A0B1, A1B0, A1B1)
```

### Run Examples
```bash
python example_simple.py
```
Generates plots for A=1, B=1 test case:
```
results/A1B1_control_signals.png
results/A1B1_supply_signals.png
results/A1B1_input_signals.png
results/A1B1_output_signals.png
```

### Custom Test
```python
from paso_half_adder import HalfAdderSimulation

sim = HalfAdderSimulation(mock_mode=True)
carry, sum_out = sim.run_half_adder(A=1, B=0, verbose=True)
sim.plot_waveforms(save_dir="results")
# Generates 4 plots with prefix "A1B0_"
```

---

## Backward Compatibility

⚠️ **Breaking Change**: The old plot files (`half_adder_A0B0.png`, etc.) are **no longer generated**.

### Migration Guide

If you have code that expects the old file names:

**Old code**:
```python
sim.plot_waveforms(save_path="results/my_test.png")
```

**New code**:
```python
sim.plot_waveforms(save_dir="results")
# This will generate:
#   results/A{A}B{B}_control_signals.png
#   results/A{A}B{B}_supply_signals.png
#   results/A{A}B{B}_input_signals.png
#   results/A{A}B{B}_output_signals.png
```

### Accessing Waveform Data

**Old code**:
```python
waveforms = sim.generate_waveforms()
mz_carry = waveforms['mz_carry']
mz_sum = waveforms['mz_sum']
```

**New code**:
```python
waveforms = sim.generate_waveforms()
I_out_dev3 = waveforms['I_out_dev3']  # CARRY output current
I_out_dev4 = waveforms['I_out_dev4']  # SUM output current

# To get logic values from currents:
CARRY = 1 if I_out_dev3[...] > 0 else 0
SUM = 1 if I_out_dev4[...] > 0 else 0
```

---

## File Sizes

### Old Visualization
- 4 files × ~250 KB = **~1 MB total**

### New Visualization
- 16 files × ~80-160 KB = **~1.8 MB total** (for all 4 test cases)

Individual plot sizes:
- Control signals: ~155 KB
- Supply signals: ~156 KB
- Input signals: ~80 KB
- Output signals: ~103 KB

---

## Technical Details

### Time Resolution
- **Total time**: 25 ns
- **Time step**: 0.01 ns
- **Data points**: 2500 per signal

### Signal Values

#### Control Currents (Phase 1: 3.5-4.5 ns)
- Device 1: -16 mA
- Device 2: +16 mA
- Device 3: 0 mA
- Device 4: +16 mA

#### Supply Currents
- Device 1: 32 mA (13.5-14.5 ns)
- Device 2: 16 mA (18.5-19.5 ns)
- Device 3: 16 mA (18.5-19.5 ns)
- Device 4: 16 mA (23.5-24.5 ns)

#### Input Currents (Phase 2: 5.0-10.0 ns)
- Logic 1: +8 mA
- Logic 0: -8 mA

#### Output Currents
- Device 3: ±8 mA (half of 16 mA supply)
- Device 4: ±8 mA (half of 16 mA supply)
- Sign indicates logic state: positive = 1, negative = 0

---

## Future Enhancements

Potential improvements for v3.0:
1. **Interactive plots** (using Plotly instead of Matplotlib)
2. **Animation** showing signal evolution
3. **Comparison mode** showing multiple test cases side-by-side
4. **Energy analysis plots** showing power consumption over time
5. **Export to vector formats** (SVG, PDF) for publications

---

## Credits

- **Original Design**: Based on Science Advances 2022 (DOI: abq6833), Figure 4
- **Implementation**: Claude Sonnet 4.5
- **Date**: 2026-02-07

---

## See Also

- `README.md` - Complete project documentation
- `QUICKSTART.md` - Quick start guide
- `PROJECT_SUMMARY.md` - Technical deep dive
- `INDEX.md` - File index

---

**Questions?** Check the example scripts or refer to the inline documentation in `paso_half_adder.py`.
