# Ship a compact rotor classifier

Use Python 3.11+ and the standard library to train a three-class classifier per input. A synthetic test rig reports eight features per shaft revolution. The first four entries are normalised powers at shaft orders 1 to 4. The last four are RMS, crest factor, sensor mean and an auxiliary channel. Labels 0–2 are local to a rig. Different rigs can use different label assignments.

Input is one JSON object containing x (150 rows of eight real numbers) and y (150 labels). The held-out rigs use the same class mapping as their training batch but different amplitude gains. Only training features and labels are sent to the process. Fit within five seconds per batch.

Print a JSON array of three objects in label order, each with exactly these fields.

    {"q":[12,-1,5,2,0,4,-2,1,3],"scale":0.03}

Each q contains nine integers in [-127,127]. The last integer is the bias. Scale is a real in (0,1]. The host computes logit k as scale[k] times the dot product of q[k] with [x...,1]. Use softmax for probabilities and the smallest class index to break ties.

The score per rig is the minimum of 1, (macro-F1 − 0.60)/0.35, and (0.60 − mean natural-log loss)/0.50, floored at zero. Full credit requires macro-F1 ≥ 0.95 and loss ≤ 0.10. No checkpoint files, code or pickles are accepted.
