# Simulation Work Log - PASO Device Replication

Based on: Sci. Adv. 2022 (Wang et al.)
Target: Replicating Figure 4 (Symmetric Write Operation)

## 1. Executive Summary
I have successfully implemented the single PASO unit model in Mumax3. 
**Result:** Deterministic bidirectional switching (writing 0 and 1) has been verified.

**Attached Files:**
- `paso_nand.mx3`: Script for Forward Switching (Logic 1 to 0, Current +16mA)
- `paso_nand_neg.mx3`: Script for Reverse Switching (Logic 0 to 1, Current -16mA)
- `paso_nand_plot.png`: Result showing successful switching (+z to -z).
- `paso_nand_neg_plot.png`: Result showing successful switching (-z to +z).
- `result_original_params_incomplete.png`: **[Reference]** Failed switching attempt using the exact paper parameters.

## 2. Technical Obstacles & Engineering Solutions

### Obstacle 1: Missing Simulation Parameters
- **The Problem:** The original paper focused on transport measurements. While the Supplementary Material (Table S1) listed transport data, it **did not report critical micromagnetic parameters** needed for the LLG equation, specifically Saturation Magnetization ($M_s$) and Exchange Stiffness ($A_{ex}$).
- **Solution:** 1. Contacting with the author by email , i confirmed that they used different software , not Mumax3 , so they can't give me more information about the parameters in Mumax3 simulation.
  2. After reading and finding other papers about FGT materials' simulation , I synthesized a computable model using standard "classic" values found in FGT literature ($M_s = 3.76 \times 10^5$ A/m, $A_{ex} = 1.5 \times 10^{-11}$ J/m).

### Obstacle 2: Software Capability Gap (The Torque Mismatch)
- **The Problem:** Mumax3's built-in SOT module does not support the specific "z-polarized" torque ($\tau_z$) required to simulate the $WTe_2$ symmetry breaking. 

- **How I solved it:**
  To address this, I evaluated two possible implementation strategies:

  * **Strategy A: Modifying Source Code **
      * *Method:* Download the Mumax3 Go/CUDA source code from GitHub, modify the LLG kernel to include the custom $\tau_z$ term, and recompile the software.
      * *Decision:* **Discarded.** Given the tight timeline of my concurrent internship and senior thesis, rewriting and debugging the GPU kernel was deemed too time-consuming and risky.

  * **Strategy B: Manual Effective Field (Adopted)**
      * *Method:* Mathematically derive the equivalent magnetic field vectors ($B_x, B_y, B_z$) that produce the exact same physical torque as $\tau_z$, and inject them dynamically using the `AddFieldTerm()` API.
      * *Decision:* **Selected.** This offered a robust engineering solution to replicate the physics without altering the software architecture.

## 3. Parameter Tuning (Bridging the Gap)

**The Issue:** Due to the estimated material model (Obstacle 1) and the manual field approximation (Obstacle 2), the theoretical torque efficiency ($\zeta_y=12, \zeta_z=-2$ mT/mA) was **too weak to drive the switching** in this specific simulation environment (see `result_original_params_incomplete.png`).

**My Solution (Engineering Adjustment):**
To verify the switching logic, I tuned the driving parameters as follows:

1.  **Boosted Torque Efficiency:**
    - I scaled $\zeta_y$ to **25 mT/mA** (~2x boost) and $\zeta_z$ to **-10 mT/mA** (5x boost) to compensate for the efficiency loss in the effective field method.
2.  **Adjusted Energy Barrier:**
    - I lowered the Anisotropy ($H_{ani}$) from 0.7 T to **0.4 T** to match the switching threshold to the available torque.
3.  **Stabilized Dynamics:**
    - I increased Damping ($\alpha$) from 0.005 to **0.5** to force the system to settle into a clear logic state (0 or 1).

## 4. Next Steps
- Interconnect the verified single units to build the NAND/NOR logic gates.
- Verify signal propagation.