#!/usr/bin/env python3
"""
Generate all 4 waveform plots (A0B0, A0B1, A1B0, A1B1) in paper style
"""

import sys
from pathlib import Path

# Add src to path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from paso_half_adder import HalfAdderSimulation
from plot_waveforms_paper_style import plot_paper_style_waveforms

def run_all_simulations_and_plot():
    """Run all 4 input combinations and generate plots"""

    print("\n" + "="*70)
    print("PASO Half Adder - Complete Waveform Generation")
    print("="*70)

    test_cases = [
        (0, 0, "CARRY=0, SUM=0"),
        (0, 1, "CARRY=0, SUM=1"),
        (1, 0, "CARRY=0, SUM=1"),
        (1, 1, "CARRY=1, SUM=0")
    ]

    # Create simulation object
    sim = HalfAdderSimulation(mock_mode=False, work_dir="./tmp/mumax3")

    for A, B, expected in test_cases:
        print(f"\n{'='*70}")
        print(f"Test Case: A={A}, B={B}")
        print(f"Expected: {expected}")
        print(f"{'='*70}")

        # Run simulation
        print(f"\n[1/2] Running Mumax3 simulation...")
        carry, sum_out = sim.run_half_adder(A=A, B=B, verbose=True)

        print(f"\n[Result] CARRY={carry}, SUM={sum_out}")

        # Generate plot
        print(f"\n[2/2] Generating waveform plot...")
        save_path = f"./results/mumax3/A{A}B{B}_waveform.png"

        plot_paper_style_waveforms(
            work_dir="./tmp/mumax3",
            A=A, B=B,
            save_path=save_path
        )

        print(f"[Saved] {save_path}")

    print("\n" + "="*70)
    print("All Simulations Complete!")
    print("="*70)
    print("\nGenerated files:")
    for A, B, _ in test_cases:
        print(f"  results/mumax3/A{A}B{B}_waveform.png")
    print()

if __name__ == '__main__':
    run_all_simulations_and_plot()
