Reproducibility Protocol
This document provides step-by-step instructions to reproduce the simulations and results from the paper "Hybrid Adaptive MPC with Edge AI for 6-DoF Industrial Robotic Manipulators" by Claudio Urrea.
Prerequisites

Software: RoboDK v5.9.2+, MATLAB R2025a (with Robotics Toolbox and MPC Toolbox), Python 3.12.
Dependencies: Install Python packages with pip install -r code/requirements.txt.
Hardware: Emulate on an NVIDIA Jetson or equivalent for edge AI latency (sub-5ms).

Steps

Setup Environment:

Install RoboDK and load the Fanuc CR-7iA/L robot model.
Activate a Python 3.12 environment and run pip install -r code/requirements.txt.
Ensure MATLAB is configured with the required toolboxes.


Run Laser Cutting Simulation:

Navigate to code/ and execute python Prog1.py in RoboDK Python API.
Expected output: Visualization of laser beam and sparks.


Run Obstacle Avoidance Simulation:

Execute python Prog2.py to simulate dynamic obstacle avoidance.


