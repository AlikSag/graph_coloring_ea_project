# Development and Experimental Investigation of an Evolutionary Algorithm for the Graph Coloring Problem

## 1. Project Topic and Goal

The project focuses on the graph coloring problem and the development of an evolutionary algorithm for finding high-quality graph colorings.

The goal is to:

- implement an evolutionary algorithm in Python;
- compare it against a greedy coloring baseline;
- evaluate the algorithm on standard benchmark graphs;
- save detailed and summarized experimental results for analysis.

The algorithm is heuristic. It does not guarantee finding the chromatic number of a graph. Instead, it searches for the best feasible coloring found under a fixed computational budget.

## 2. Problem Description

The graph coloring problem requires assigning a color to every vertex of a graph so that adjacent vertices have different colors.

For every edge `(u, v)`, the coloring must satisfy:

```text
color[u] != color[v]
```

The optimization objective is to minimize the number of used colors while keeping the coloring conflict-free.

An example chromosome for a graph with six vertices:

```text
[1, 2, 1, 3, 2, 1]
```

This means:

```text
vertex 1 -> color 1
vertex 2 -> color 2
vertex 3 -> color 1
vertex 4 -> color 3
vertex 5 -> color 2
vertex 6 -> color 1
```

## 3. Implemented Algorithm

The project implements a genetic algorithm with the following components:

- DIMACS graph parser;
- greedy coloring baseline;
- initial population generation;
- fitness evaluation;
- tournament selection;
- uniform crossover;
- mutation;
- repair step for reducing conflicts;
- elitism;
- iterative reduction of the allowed number of colors;
- soft time limit for large benchmark graphs;
- CSV export of detailed and summarized results.

Each individual is represented as a list of integers:

```text
coloring[vertex] = color
```

## 4. Fitness Function

The algorithm minimizes the following fitness function:

```text
fitness = conflicts * conflict_penalty + used_colors
```

The default conflict penalty is:

```text
conflict_penalty = 1000
```

This makes valid colorings strongly preferable to invalid colorings with fewer colors.

## 5. Greedy Baseline

The greedy baseline processes vertices in descending order of degree and assigns the smallest available color that does not conflict with already colored neighbors.

The greedy result is used for:

- baseline comparison;
- initial upper bound for the number of colors;
- one individual in the initial population.

## 6. Evolutionary Operators

### Selection

Tournament selection is used:

```text
tournament_size = 3
```

Several individuals are sampled randomly, and the one with the best fitness is selected as a parent.

### Crossover

Uniform crossover is used. For each vertex, the child inherits the color from one of the two parents with equal probability.

### Mutation

Mutation randomly changes vertex colors with probability:

```text
mutation_rate = 0.05
```

### Repair

After crossover and mutation, a repair step attempts to reduce conflicts by changing conflicting vertex colors to locally better alternatives.

## 7. Search Strategy

The algorithm starts from the greedy number of colors and tries to reduce it step by step.

Example:

```text
greedy_colors = 45
try 44 colors
try 43 colors
try 42 colors
...
```

For large graphs, unrestricted reduction can be very expensive. Therefore, the implementation supports:

- `--max-color-reductions` to limit the number of reduction attempts;
- `--max-time-seconds` to limit the runtime of one run on one graph.

The time limit is soft: it is checked between generations and reduction attempts, so the actual runtime can slightly exceed the specified value.

## 8. Benchmark Data

The experiments use OR-Library graph coloring benchmark files:

```text
gcol1.txt, gcol2.txt, ..., gcol30.txt
```

The files are stored in:

```text
benchmarks/
```

The benchmark graphs are in DIMACS format.

Benchmark source:

```text
https://people.brunel.ac.uk/~mastjjb/jeb/orlib/colourinfo.html
```

## 9. Project Structure

```text
graph_coloring_ea.py
benchmarks/
results/
README.md
PROJECT_PLAN.md
requirements.txt
.gitignore
```

The project currently uses a single Python file because the implementation is compact enough for a course project. If the project grows, it can later be split into modules:

```text
src/
  graph_io.py
  greedy.py
  evolutionary.py
  experiments.py
```

## 10. Experiment Configuration

The controlled experiment used the following parameters:

```text
runs_per_graph = 3
population_size = 30
generations = 50
tournament_size = 3
mutation_rate = 0.05
max_color_reductions = 5
max_time_seconds = 60
```

Command:

```bash
python graph_coloring_ea.py --experiment \
  --results-dir results/time_limits \
  --runs-per-graph 3 \
  --population-size 30 \
  --generations 50 \
  --max-color-reductions 5 \
  --max-time-seconds 60
```

For runtime sensitivity analysis, compare several soft time limits:

```bash
python graph_coloring_ea.py --experiment \
  --runs-per-graph 3 \
  --population-size 30 \
  --generations 50 \
  --max-color-reductions 5 \
  --time-limits-seconds 120 90 60 30 15
```

After running the experiment, the summary table is generated with:

```bash
python graph_coloring_ea.py --summary --results-dir results/time_limits
```

## 11. Output Files

Detailed experimental results:

```text
results/results.csv
```

Per-generation convergence log:

```text
results/convergence.csv
```

Manual known-best or target values:

```text
results/known_best.csv
```

Summary table:

```text
results/summary.csv
```

The detailed results include:

- graph name;
- run number;
- random seed;
- number of vertices;
- number of edges;
- greedy color count;
- evolutionary algorithm color count;
- improvement over greedy baseline;
- number of conflicts;
- best and average convergence conflicts;
- validity flag;
- fitness;
- runtime;
- algorithm parameters.

The summary includes:

- number of runs;
- greedy color count;
- known-best or target color count;
- best evolutionary algorithm color count;
- average evolutionary algorithm color count;
- gap to known-best or target value;
- best and average conflicts;
- average runtime;
- improvement over greedy baseline.

## 12. Current Experimental Result Summary

The current bounded validation experiment produced valid colorings for all benchmark graphs:

```text
conflicts = 0 for all gcol1-gcol30 graphs
```

For `gcol1` to `gcol20`, the evolutionary algorithm improved the greedy baseline by approximately 1 to 2 colors in the bounded validation run.

For `gcol21` to `gcol30`, the graphs are larger and used the shorter validation time budget. The controlled report experiment should be rerun with the documented larger parameter budget before drawing final performance conclusions.

These results should be reported as best found solutions, not as proven optimal colorings.

## 13. Report Outline

The final report should include:

- title page;
- table of contents;
- introduction;
- graph coloring problem description;
- overview of evolutionary algorithms;
- description of the implemented algorithm;
- benchmark data description;
- experimental setup;
- experimental results;
- discussion;
- conclusion;
- references;
- appendix with code or additional tables if needed.

## 14. Possible Future Improvements

Potential improvements include:

- additional repeated runs per graph, for example `runs_per_graph = 5`;
- improved mutation focused on conflicting vertices;
- larger population or generation count for smaller graphs;
- separate parameter profiles for small and large graphs;
- modular project structure under `src/`;
- plotting result charts from `results/summary.csv` and convergence curves from `results/convergence.csv`.
