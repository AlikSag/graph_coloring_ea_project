# Evolutionary Algorithm for the Graph Coloring Problem

This project implements and experimentally evaluates an evolutionary algorithm for the graph coloring problem.

The goal is to assign colors to graph vertices so that adjacent vertices have different colors while using as few colors as possible. The algorithm does not prove the chromatic number. It searches for high-quality feasible colorings under a fixed computational budget.

## Project Structure

```text
graph_coloring_ea.py   Main implementation and command-line interface
benchmarks/            OR-Library graph coloring benchmark files
results/               Generated experiment results and summaries
PROJECT_PLAN.md        Development plan and report outline
requirements.txt       Python dependency note
```

## Algorithm

The implementation includes:

- DIMACS graph parser
- greedy coloring baseline
- fitness evaluation based on conflicts and number of colors
- tournament selection
- uniform crossover
- mutation
- repair step for reducing conflicts
- elitism
- repeated attempts to reduce the number of colors
- CSV export of experiment results

Fitness is minimized:

```text
fitness = conflicts * conflict_penalty + used_colors
```

The default conflict penalty is `1000`, so valid colorings are strongly preferred over invalid ones.

## Benchmarks

The `benchmarks/` directory contains `gcol1.txt` to `gcol30.txt` from the OR-Library graph coloring benchmark set.

Benchmark source:

```text
https://people.brunel.ac.uk/~mastjjb/jeb/orlib/colourinfo.html
```

## Requirements

Python 3.12 was used during development. The project uses only the Python standard library, so no external packages are required.

Optional virtual environment setup:

```bash
python3 -m venv venv
source venv/bin/activate
```

## Usage

Run a small demo on `gcol1.txt`:

```bash
python graph_coloring_ea.py
```

Run experiments for all benchmark files:

```bash
python graph_coloring_ea.py --experiment
```

Recommended controlled experiment:

```bash
python graph_coloring_ea.py --experiment \
  --results-dir results/time_limits \
  --runs-per-graph 3 \
  --population-size 30 \
  --generations 50 \
  --max-color-reductions 5 \
  --max-time-seconds 60
```

Recommended time-limit comparison:

```bash
python graph_coloring_ea.py --experiment \
  --runs-per-graph 3 \
  --population-size 30 \
  --generations 50 \
  --max-color-reductions 5 \
  --time-limits-seconds 120 90 60 30 15
```

Create a summary table from `results/results.csv`:

```bash
python graph_coloring_ea.py --summary --results-dir results/time_limits
```

The summary is saved to:

```text
results/summary.csv
```

## Main Parameters

| Parameter | Meaning |
| --- | --- |
| `--runs-per-graph` | Number of independent runs per benchmark graph |
| `--population-size` | Number of individuals in the population |
| `--generations` | Maximum generations for each color-count attempt |
| `--tournament-size` | Tournament size used in parent selection |
| `--mutation-rate` | Probability of mutating each vertex color |
| `--base-seed` | First random seed used for runs |
| `--results-dir` | Directory for `results.csv`, `summary.csv`, and `convergence.csv` |
| `--max-color-reductions` | Maximum number of attempts to reduce colors after the greedy baseline |
| `--max-time-seconds` | Soft time limit for one run on one graph |
| `--time-limits-seconds` | List of soft time limits for comparing several runtime budgets in one experiment |
| `--convergence-file` | CSV file for per-generation convergence data |
| `--known-best-file` | CSV file with manually recorded target color counts |

The time limit is soft: it is checked during offspring generation, local search, between generations, and between color-reduction attempts, so the actual runtime can still slightly exceed the configured value.

## Reproducibility

Each run records its random seed in the CSV output. For repeated runs, the same seed set is used for every graph:

```text
run 1 -> seed 42
run 2 -> seed 43
run 3 -> seed 44
```

This makes the experiment easier to reproduce and explain.

## Output Files

Detailed results:

```text
results/results.csv
```

Summary results:

```text
results/summary.csv
```

Convergence log:

```text
results/convergence.csv
```

Manual target values:

```text
results/known_best.csv
```

The detailed results include `greedy_colors`, `ea_colors`, `improvement`, final conflicts, best and average convergence conflicts, validity, fitness, runtime, and algorithm parameters.

The convergence log includes `generation`, `best_fitness`, `best_conflicts`, and `best_colors` for plotting convergence curves.

The summary includes:

- number of vertices and edges
- greedy baseline color count
- known best or target color count
- best evolutionary algorithm color count
- average color count
- gap to known best or target
- conflicts
- average runtime
- improvement over greedy baseline

## GitHub Notes

The repository should include:

- `graph_coloring_ea.py`
- `README.md`
- `PROJECT_PLAN.md`
- `requirements.txt`
- `.gitignore`
- `benchmarks/`
- optionally `results/results.csv` and `results/summary.csv`

Do not upload:

- `venv/`
- `__pycache__/`
- `.pyc` files

These generated files are ignored by `.gitignore`.

## Example Result Interpretation

If a row contains:

```text
greedy_colors = 45
best_ea_colors = 43
conflicts = 0
```

then the evolutionary algorithm found a valid coloring using two fewer colors than the greedy baseline. This should be described as the best found solution, not as a proven optimum.
