# Accelerate continuous separation queries

The supplied quadratic.cpp scans every pair. Implement a faster exact replacement in main.cpp. The grader compiles main.cpp only. Use C++20 and the standard library. The model uses synthetic point tracks, with no aeronautical safety semantics.

Input consists of N H R Z followed by N rows of x y z vx vy vz. All values are integers. Coordinates are in metres and velocity in metres per second. Track IDs are zero-based input indices. Motion is linear, p(t) = p + vt. N ≤ 60,000, H ≤ 60 seconds, horizontal radius R and vertical threshold Z are positive and ≤ 100. Coordinate magnitudes are below 100 million, speeds per axis ≤ 100.

For every i < j find the entire interval in [0,H] where both horizontal Euclidean distance ≤ R and absolute vertical separation ≤ Z hold. Include a single instant of contact. Return a JSON list of [i,j,enter,exit] sorted by (i,j), with time errors ≤ 1e-8 absolute or relative. At most 20,000 pairs qualify. On sparse large inputs use less than six seconds per process on the judging host. Small dense inputs are also tested. Compilation is outside that budget.

    2 20 10 4
    0 0 0 0 0 0
    -20 10 0 2 0 0

Expected output

    [[0,1,10,10]]
