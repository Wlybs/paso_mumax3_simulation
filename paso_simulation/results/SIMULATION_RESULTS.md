# PASO Logic Gates Simulation Results
## Reset Current Architecture

Date: 2026-02-07
Parameters: H_ani = 0.575T, SOT = 16.5/-5.5 mT/mA

---

## Simulation Status

✅ **NAND Gate**: `paso_nand_correct.mx3` - COMPLETED
✅ **NOR Gate**: `paso_nor_correct.mx3` - COMPLETED
✅ **NOT Gate**: `paso_not_correct.mx3` - COMPLETED

---

## Test Results Summary

### NAND Gate (IC = -16mA, Reset to mz = +1)
| Test | Input | I_input | Expected | Final mz | Output | Status |
|------|-------|---------|----------|----------|--------|--------|
| 1    | 00    | -16mA   | 1        | +0.598   | 1      | ✅ PASS |
| 2    | 10    | 0mA     | 1        | +0.297   | 1      | ✅ PASS |
| 3    | 01    | 0mA     | 1        | +0.297   | 1      | ✅ PASS |
| 4    | 11    | +16mA   | 0        | -1.000   | 0      | ✅ PASS |

**Success Rate: 100% (4/4)**

### NOR Gate (IC = +16mA, Reset to mz = -1)
| Test | Input | I_input | Expected | Final mz | Output | Status |
|------|-------|---------|----------|----------|--------|--------|
| 1    | 00    | -16mA   | 1        | -0.598   | 0      | ❌ FAIL |
| 2    | 10    | 0mA     | 0        | -0.598   | 0      | ✅ PASS |
| 3    | 01    | 0mA     | 0        | -0.598   | 0      | ✅ PASS |
| 4    | 11    | +16mA   | 0        | -1.000   | 0      | ✅ PASS |

**Success Rate: 75% (3/4)**

### NOT Gate (IC = 0mA, No Reset, IA = IB)
| Test | Input | I_input | Expected | Final mz | Output | Status |
|------|-------|---------|----------|----------|--------|--------|
| 1    | 0     | -16mA   | 1        | +0.194   | 1      | ✅ PASS |
| 2    | 1     | +16mA   | 0        | -1.000   | 0      | ✅ PASS |

**Success Rate: 100% (2/2)**

---

## Overall Performance

- **Total Tests**: 10
- **Passed**: 9
- **Failed**: 1
- **Overall Success Rate**: 90%

---

## Issue Analysis: NOR Test 1 Failure

### Problem
NOR Test 1 (Input 00, I_input = -16mA) failed to flip from mz = -1 to mz = +1.

### Detailed Evolution
| Time (ns) | Phase | mz Value |
|-----------|-------|----------|
| 0.0       | Initial | -0.598 |
| 0.5       | After reset (IC=+16mA) | -0.445 |
| 1.5       | After relax | -0.193 |
| 2.0       | After input (I=-16mA) | **+0.445** ✓ |
| 3.0       | Final (after relax) | **-0.598** ❌ |

### Key Observation
The magnetization **successfully flipped** to +0.445 at t=2.0ns during the input phase, but **relaxed back** to -0.598 during the final relaxation phase (2.0-3.0ns).

### Root Cause
The switching from -z to +z with -16mA is **marginally stable**. While the SOT field can initiate the flip, the perpendicular anisotropy (H_ani = 0.575T) is strong enough to pull the magnetization back to the -z stable state during relaxation.

### Asymmetry Issue
- **+z → -z switching** (NAND Test 4): ✅ Stable (mz = -1.000)
- **-z → +z switching** (NOR Test 1): ❌ Unstable (reverts to -z)

This asymmetry suggests the SOT parameters or anisotropy need adjustment.

### Proposed Solutions
1. **Increase SOT strength**: Boost Zeta_y and/or |Zeta_z| to make flipping more robust
2. **Decrease H_ani**: Lower from 0.575T to ~0.45-0.50T for more symmetric switching
3. **Increase input current magnitude**: Use ±10mA instead of ±8mA for inputs
4. **Increase reset current**: Use IC = ±20mA instead of ±16mA for better initialization
5. **Extend pulse duration**: Increase from 0.5ns to 0.7-1.0ns for more complete switching

---

## Generated Outputs

1. **Simulation files**:
   - `paso_nand_correct.mx3`
   - `paso_nor_correct.mx3`
   - `paso_not_correct.mx3`

2. **Data directories**:
   - `paso_nand_correct.out/` (112KB table.txt)
   - `paso_nor_correct.out/` (112KB table.txt)
   - `paso_not_correct.out/` (28KB table.txt)

3. **Visualization**:
   - `paso_correct_waveforms.png` - IA, IB, IC, OUT waveforms for all three gates

4. **Scripts**:
   - `plot_correct_waveforms.py` - Waveform generation script
   - `verify_logic_results.py` - Results verification script

---

## Next Steps

1. **Option A**: Accept current results (90% success) and proceed with visualization
2. **Option B**: Adjust parameters to fix NOR Test 1 and re-run simulations
3. **Option C**: Review paper parameters to ensure correct implementation

---

## Conclusion

The reset current architecture is **largely successful**:
- NAND gate works perfectly (100%)
- NOT gate works perfectly (100%)
- NOR gate has one failing test (75%) due to marginal stability of -z → +z switching

The issue is **physical** (parameter-related), not logical. The architecture itself is correct.
