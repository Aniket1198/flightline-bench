# Port a finite-volume transport model

Port reference.py to standalone C++20 in main.cpp. The executable reads whitespace-delimited numbers. Use double precision. Do not call a Python process. Compile with g++ -O3 -std=c++20 main.cpp -o run.

1. Read nx, ny, number of wind blocks. Then read nx × ny diffusivities and as many initial concentrations, both row-major. Sizes are 2–80 columns, 1–80 rows and 1–10 blocks.
2. A zero diffusivity marks an impermeable, initially empty cell. All other values are positive. Cells have unit dimensions. The x direction wraps. The top and bottom are sealed. A two-column ring still has two distinct faces per row.
3. Each block is u, v, duration, zero-based active source index, source rate. Positive velocities point towards increasing coordinates. Apply the exact substep count, injection timing, upwind convention and harmonic face coefficient of reference.py. Evaluate each flux from the old state.
4. Return a JSON object with mass (sum after each block) and field (entire final flat grid). The grader uses absolute or relative tolerance 1e-8 on every value.

A constant field of 2 on three open cells with periodic x and no source remains uniform under x advection.

    3 1 1
    0.1 0.1 0.1
    2 2 2
    1 0 1 0 0

Expected output

    {"mass":[6],"field":[2,2,2]}
