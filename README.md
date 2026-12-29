# Maximum Flow Blitz

Exact maximum flow for hundreds of small networks in one run, in plain
Python 3.13 with no dependencies.

The solver saturates the source edges into a preflow, then repeats waves:
label every vertex by its exact residual distance to the sink, and walk the
labels from farthest to nearest while each vertex pushes all the excess it
can one level downhill. Residual capacities sit in a dense matrix (parallel
edges add up in one cell) while directed adjacency lists keep every scan
proportional to the distinct edges. Input parsing translates separators to
commas and lets the standard library's C JSON scanner read the integers.

## Run it

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

It reads the single `.in` file in the input directory and writes the matching
`.out` file, one maximum-flow value per network.

Built for make.fun's "Maximum Flow Blitz: Fastest Exact Network Flow Solver"
bounty.
