# Comprehensive Presentation Script (All-English)

---

### **Slide 1: Title Page**

"Good afternoon, Professor Song. Thank you again for this great opportunity to meet you. My name is Jiale Wu, and today I'd like to present my academic background, my research experience, and my strong interest in joining your group at Nanyang Technological University."

---

### **Slide 2-4: Part 1 - Personal Details**

"First, I'll provide a brief introduction of my personal and academic background.

I am a final-year undergraduate student majoring in Electronic Science and Technology at Hangzhou Dianzi University. Academically, I have maintained a **GPA of 4.03 out of 5.0**, and my performance has been recognized with several awards, including the **Zhejiang Provincial Government Scholarship** and a First-class institutional scholarship.

To ensure I'm fully prepared for an international research environment, I recently took the IELTS test and achieved an **overall score of 7.0**, with an 8.0 in Reading and 7.0 in Writing. I believe my strong performance in the reading and writing sections is definitely helpful for my future research, as I seldom have problems engaging with scientific papers.

I also had the valuable opportunity to work as an intern at the **Zhejiang Tsinghua Flexible Electronics Institute** for three months, which gave me exposure to a professional research environment.

Beyond my studies, I am an avid athlete, passionate about sports like football, cycling, and running. I find that these activities help me balance the pressures of academic life and provide me with plenty of energy for my research work. In particular, my performance in endurance sports like long-distance cycling has proven my ability to exert myself and concentrate on a tough challenge. I am convinced this resilience will help me manage the difficulties in future research work."

---

### **Slide 5-6: Part 2 - Research Experience & Motivation**

"So, that's my academic background. My journey into research began in my second year through a university program where I was matched with a mentor. I was initially fascinated by AI and chose a project on brain-like computing.

This quickly led me to explore Spiking Neural Networks (SNNs), and I realized that the fundamental bottleneck was often the hardware itself. That's when I discovered magnetic skyrmions as a potential solution.

To get started, I taught myself the fundamentals—reading the literature, understanding the LLG equation, and learning OOMMF simulation. I began by conducting a foundational study on how different material parameters affect a skyrmion's static stability.

This preliminary work was essential and directly led to my main research project on the skyrmion-based artificial neuron, which I'd like to present now..
 


The motivation for my work stems from the grand challenges of the post-Moore's era: the **'Power Wall'** of high power consumption and the **'Memory Wall'**, or von Neumann bottleneck, caused by the separation of memory and processing units. There is a clear need for new, energy-efficient, in-memory computing technologies.

Neuromorphic computing is a promising solution. However, current hardware, whether using **MOSFETs or Memristors**, suffers from inherent drawbacks in integration density, response speed, and power consumption. This led me to my proposed solution: **Magnetic Skyrmions**.

Skyrmions are nanometer-scale, topologically protected magnetic structures. Their key advantages make them ideal for neuromorphic devices: they offer high integration density, ultra-low power consumption due to the low driving current required, high stability, and a fast response. They represent a new physical platform to overcome the limitations of conventional neuromorphic hardware."

---

### **Slide 7-9: Research 1 - Skyrmion-Based Artificial Neuron (Patented)**

"This brings me to my first core research project: a patented design for a skyrmion-based artificial neuron.

#### **Concept and Method**

The core concept is to physically emulate the biological **Leaky-Integrate-Fire (LIF) neuron** using a single skyrmion. The skyrmion's position along a track represents the neuron's membrane potential.

To achieve this, we designed a device with two key methods: a **DMI gradient** and **SOT-driven dynamics**.

1.  **Leaky:** The key innovation is an engineered DMI gradient. This creates a potential landscape that causes the skyrmion to spontaneously move back to its initial state **without any current**. This perfectly mimics the passive 'leaky' process in a biological neuron.

2.  **Integrate:** We use **Spin-Orbit Torque (SOT)**, generated from input pulse currents, to drive the skyrmion forward along the track. Each pulse integrates onto the skyrmion's position.

3.  **Fire:** When the skyrmion reaches the end of the track, it triggers an output current to the next neuron and a large reverse pulse current resets the device.

To understand the physics, a charge current in the heavy metal layer (like Platinum) generates a perpendicular spin current via the Spin Hall Effect. This spin current is injected into the adjacent ferromagnetic layer, where it exerts a strong SOT on the skyrmion, acting as the primary driving force.

#### **Validation & My Contribution**

We successfully validated this concept through micromagnetic simulations. As you can see from the plot, the skyrmion's position (the solid line) integrates forward with each current pulse (the dashed line) and leaks back when the pulse is off, until it reaches the threshold and fires.

My contributions to this project were multifaceted:

*   **Physical Model Implementation:** I translated the abstract 'gradient DMI' concept into a functional micromagnetic model using **OOMMF**.
*   **Systematic Parameter Exploration:** I investigated various scenarios by simulating positive, negative, and uniform DMI to isolate and confirm the gradient's effect.
*   **Custom Tool Development:** I developed **Python scripts** to parse the raw simulation output files (.omf) and track the skyrmion's center position over time.
*   **Quantitative Validation:** I used Origin to plot the skyrmion's position, providing the definitive quantitative proof for the device's LIF behavior."

---

### **Slide 10-14: Research 2 - Exploring 3D Magnetic Hopfions**

"Following the work on 2D skyrmions, I became fascinated by their 3D counterparts, **hopfions**, and pursued this as my independent research.

A hopfion is a topologically protected 'knot' in the 3D magnetic field, representing a new dimension for spintronics with more degrees of freedom. It has a unique donut-shaped (toroidal) structure.

To understand them, there are five key parameters:

1.  **Major Radius (R):** The overall size or footprint of the hopfion.
2.  **Minor Radius (r):** The thickness of the donut's ring, defining how tightly the magnetic moments are twisted.
3.  **Poloidal Winding Number (p):** The number of times the magnetic moments twist around the short circumference of the ring.
4.  **Toroidal Winding Number (q):** The number of twists along the long circumference of the entire ring.
5.  **Hopf Index (Qh = p * q):** The total topological charge, which is a quantized integer that describes how 'knotted' the magnetic texture is.

This structure has immense potential for ultra-high-density 3D data storage and for designing novel devices based on its complex 3D dynamics.

#### **My Research & Contribution on Hopfions**

My work on hopfions focused on three key questions:

1.  **How to Generate the Initial State?** My first challenge was creating these complex structures for simulation. To solve this, I independently developed a **Python script to construct arbitrary 3D hopfion configurations** based on their topological parameters. This was essential for all my subsequent work, and you can see some of the varied configurations I was able to generate.

2.  **How to Find a Stable State?** Hopfions are energetically unstable in simple materials. I began by exploring an unconventional route and successfully simulated a stable hopfion in an **antiferromagnetic** system. Building on that, I am now investigating the complex parameter space—tuning DMI and anisotropy—to find a stable state in **ferromagnetic** systems, which are more common for device applications.

3.  **What are its Dynamic Properties?** I wanted to explore a novel manipulation method. I focused on driving the hopfion with **spin waves**. I'm excited to say that my simulations have been successful, and as the videos and trajectory plots show, I have achieved **controlled, stable translation of the hopfion along all three axes—X, Y, and Z**."

---

### **Slide 15-17: Part 3 - Research Interest & Synergies**

"This research journey leads me directly to why I am so excited about your group's work.

#### **Synergy 1: Harnessing Novel Hall Effects for Spintronics**

I was deeply inspired by your **Nature Materials paper** on the **Planar Spin Hall Effect**. My skyrmion neuron is driven by SOT, which depends on the efficiency of the Spin Hall Effect. The conventional trade-off between a high Spin Hall Angle and a long Spin Diffusion Length in materials like platinum is a major bottleneck.

Your work on **Symmetry Engineering** in few-layered MoTe2 overcomes this trade-off. This provides a direct path to enhance my device. By replacing Platinum with a material like MoTe2, we could create a far more energy-efficient SOT source and drive the device with significantly less input current. The planar geometry also opens up new design possibilities beyond the rigid 90-degree rule.

Furthermore, your work on the **Nonlinear Hall Effect** in non-magnetic materials is fascinating. It allows us to explore Hall-like effects in a much wider range of materials. This inspired me to hypothesize about a potential **'Nonlinear Spin Hall Effect'**, which could generate novel torques for manipulating not just the position, but perhaps the very topology of skyrmions and hopfions.

#### **Synergy 2: Applying Symmetry Engineering to New Frontiers**

My current key challenge is the instability of 3D hopfions. Your **Nature paper on self-intercalation** in TaS2 provides a powerful potential solution.

Your method of using native atoms to fill the van der Waals gaps, breaking the crystal's inversion symmetry, is a brilliant form of material engineering. My research proposal is to apply this concept as a simulation-based path forward.

My idea is to use **Symmetry Engineering** to create a potential well that traps and stabilizes a hopfion. In Mumax3, I propose to investigate this by:

*   **Heterostructure Design:** Simulating different layers with different magnetic properties (like DMI or Ku) to create an energy landscape.
*   **Localized Defect Engineering:** Intentionally introducing local defects that break the symmetry at specific points to pin the hopfion.

I believe this is a concrete and exciting path toward realizing stable 3D topological structures."

---

### **Slide 18: My Contribution & Ability**

"In summary, I believe I can contribute to your group in four key areas:

1.  **Proficient Micromagnetic Simulation:** I can translate abstract concepts into simulation scripts for OOMMF and Mumax3 to validate ideas and optimize parameters.
2.  **Advanced Data Analysis:** I am proficient in using Python and Origin to parse simulation outputs, track topological features, and visualize data.
3.  **Physics-to-Device Integration:** I have a proven ability to bridge the fundamental physics of topological structures with the design principles of spintronic devices.
4.  **Hands-on Skills & Resilience:** I possess a disciplined attitude and perseverance, developed through my engineering curriculum and competitive athletics, to see challenging projects through to completion."

---

### **Slide 19-20: Part 4 - Future Plans**

"Finally, regarding my future plans.

My primary long-term academic goal is to **pursue a PhD** and build a career dedicated to research and innovation in spintronics. I see the MEng program as the ideal foundation for this path.

My key goal for skill development is to move **from simulation to experiment**. I am incredibly eager to learn experimental techniques from you and the team to complement my simulation expertise and become a more well-rounded researcher.

I am excited by the prospect of **collaborating with other group members**, sharing my simulation skills, and contributing positively to the lab's overall research goals. My ambition is to contribute to the development of novel spintronic devices that can challenge the performance limits of current memory and logic technologies."

---

### **Slide 21: Thank You**

"This concludes my presentation. Thank you for your time and consideration. I am very confident that my background and research interests are a strong match for your group, and I would be thrilled to have the opportunity to contribute.

I would now be happy to answer any questions you may have."
