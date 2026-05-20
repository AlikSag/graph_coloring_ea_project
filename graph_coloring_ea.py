import argparse
import csv
import random
import statistics
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple, Set


@dataclass
class Graph:
    n_vertices: int
    edges: List[Tuple[int, int]]
    adjacency: List[Set[int]]

def read_dimacs_graph(file_path: str) -> Graph:
    n_vertices = None
    edges = set()

    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            parts = line.split()

            if parts[0] == "p":
                n_vertices = int(parts[2])

            elif parts[0] == "e":
                u = int(parts[1]) - 1
                v = int(parts[2]) - 1

                edge = tuple(sorted((u, v)))
                edges.add(edge)

    edge_list = sorted(edges)

    if n_vertices is None:
        raise ValueError("Graph size was not found in the file.")

    adjacency = [set() for _ in range(n_vertices)]

    for u, v in edge_list:
        adjacency[u].add(v)
        adjacency[v].add(u)

    return Graph(
        n_vertices=n_vertices,
        edges=edge_list,
        adjacency=adjacency,
    )

def count_conflicts(graph: Graph, coloring: List[int]) -> int:
    conflicts = 0

    for u, v in graph.edges:
        if coloring[u] == coloring[v]:
            conflicts += 1

    return conflicts

def count_vertex_conflicts(
    graph: Graph,
    coloring: List[int],
    vertex: int,
) -> int:
    conflicts = 0

    for neighbor in graph.adjacency[vertex]:
        if coloring[vertex] == coloring[neighbor]:
            conflicts += 1

    return conflicts

def count_used_colors(coloring: List[int]) -> int:
    return len(set(coloring))

def calculate_fitness(
    graph: Graph,
    coloring: List[int],
    conflict_penalty: int = 1000,
) -> int:
    conflicts = count_conflicts(graph, coloring)
    used_colors = count_used_colors(coloring)

    return conflicts * conflict_penalty + used_colors

def is_valid_coloring(graph: Graph, coloring: List[int]) -> bool:
    return count_conflicts(graph, coloring) == 0

def greedy_coloring(graph: Graph) -> List[int]:
    coloring = [-1] * graph.n_vertices
    vertices = list(range(graph.n_vertices))
    vertices.sort(key=lambda vertex: len(graph.adjacency[vertex]), reverse=True)

    for vertex in vertices:
        used_neighbor_colors = set()

        for neighbor in graph.adjacency[vertex]:
            if coloring[neighbor] != -1:
                used_neighbor_colors.add(coloring[neighbor])

        color = 0
        while color in used_neighbor_colors:
            color += 1

        coloring[vertex] = color

    return coloring

def create_initial_population(
    graph: Graph,
    population_size: int,
    max_colors: int,
) -> List[List[int]]:
    population = []

    greedy = greedy_coloring(graph)
    if count_used_colors(greedy) <= max_colors:
        population.append(greedy)

    while len(population) < population_size:
        coloring = []

        for _ in range(graph.n_vertices):
            color = random.randrange(max_colors)
            coloring.append(color)

        population.append(coloring)

    return population

def get_best_individual(graph: Graph, population: List[List[int]]) -> List[int]:
    best = population[0]
    best_fitness = calculate_fitness(graph, best)

    for individual in population[1:]:
        individual_fitness = calculate_fitness(graph, individual)

        if individual_fitness < best_fitness:
            best = individual
            best_fitness = individual_fitness

    return best

def tournament_selection(
    graph: Graph,
    population: List[List[int]],
    tournament_size: int,
) -> List[int]:
    tournament = random.sample(population, tournament_size)
    return get_best_individual(graph, tournament)

def uniform_crossover(parent1: List[int], parent2: List[int]) -> List[int]:
    child = []

    for i in range(len(parent1)):
        if random.random() < 0.5:
            child.append(parent1[i])
        else:
            child.append(parent2[i])

    return child

def mutate(
    coloring: List[int],
    max_colors: int,
    mutation_rate: float,
) -> List[int]:
    mutated = coloring.copy()

    for i in range(len(mutated)):
        if random.random() < mutation_rate:
            mutated[i] = random.randrange(max_colors)

    return mutated

def repair_coloring(
    graph: Graph,
    coloring: List[int],
    max_colors: int,
) -> List[int]:
    repaired = coloring.copy()

    for vertex in range(graph.n_vertices):
        if count_vertex_conflicts(graph, repaired, vertex) == 0:
            continue

        best_color = repaired[vertex]
        best_conflicts = count_vertex_conflicts(graph, repaired, vertex)

        for color in range(max_colors):
            repaired[vertex] = color
            current_conflicts = count_vertex_conflicts(graph, repaired, vertex)

            if current_conflicts < best_conflicts:
                best_color = color
                best_conflicts = current_conflicts

        repaired[vertex] = best_color

    return repaired

def local_search_coloring(
    graph: Graph,
    coloring: List[int],
    max_colors: int,
    max_passes: int = 3,
    deadline: float | None = None,
) -> List[int]:
    improved_coloring = coloring.copy()

    for _ in range(max_passes):
        if deadline is not None and time.perf_counter() >= deadline:
            break

        improved = False

        for vertex in range(graph.n_vertices):
            if deadline is not None and time.perf_counter() >= deadline:
                break

            old_color = improved_coloring[vertex]
            best_color = old_color
            best_conflicts = count_vertex_conflicts(graph, improved_coloring, vertex)

            if best_conflicts == 0:
                continue

            for color in range(max_colors):
                if color == old_color:
                    continue

                improved_coloring[vertex] = color
                current_conflicts = count_vertex_conflicts(
                    graph,
                    improved_coloring,
                    vertex,
                )

                if current_conflicts < best_conflicts:
                    best_color = color
                    best_conflicts = current_conflicts
                    improved = True

            improved_coloring[vertex] = best_color

        if not improved:
            break

    return improved_coloring

def evolutionary_algorithm(
    graph: Graph,
    max_colors: int,
    population_size: int = 50,
    generations: int = 100,
    tournament_size: int = 3,
    mutation_rate: float = 0.05,
    deadline: float | None = None,
    convergence_log: List[Dict[str, int]] | None = None,
) -> List[int]:
    population = create_initial_population(graph, population_size, max_colors)
    best = get_best_individual(graph, population)

    for generation in range(1, generations + 1):
        if deadline is not None and time.perf_counter() >= deadline:
            break

        new_population = []

        elite = get_best_individual(graph, population)
        new_population.append(elite)

        while len(new_population) < population_size:
            parent1 = tournament_selection(graph, population, tournament_size)
            parent2 = tournament_selection(graph, population, tournament_size)

            child = uniform_crossover(parent1, parent2)
            child = mutate(child, max_colors, mutation_rate)
            child = repair_coloring(graph, child, max_colors)
            child = local_search_coloring(
                graph,
                child,
                max_colors,
                deadline=deadline,
            )

            new_population.append(child)

            if deadline is not None and time.perf_counter() >= deadline:
                break

        population = new_population
        generation_best = get_best_individual(graph, population)

        if calculate_fitness(graph, generation_best) < calculate_fitness(graph, best):
            best = generation_best

        if convergence_log is not None:
            convergence_log.append(
                {
                    "generation": generation,
                    "best_fitness": calculate_fitness(graph, best),
                    "best_conflicts": count_conflicts(graph, best),
                    "best_colors": count_used_colors(best),
                }
            )

    return best

def search_min_colors(
    graph: Graph,
    population_size: int = 50,
    generations: int = 100,
    tournament_size: int = 3,
    mutation_rate: float = 0.05,
    max_color_reductions: int | None = None,
    max_time_seconds: float | None = None,
    convergence_log: List[Dict[str, int]] | None = None,
) -> List[int]:
    greedy = greedy_coloring(graph)
    best = greedy
    greedy_colors = count_used_colors(greedy)
    reductions_tried = 0
    deadline = None

    if max_time_seconds is not None:
        deadline = time.perf_counter() + max_time_seconds

    for max_colors in range(greedy_colors - 1, 0, -1):
        if deadline is not None and time.perf_counter() >= deadline:
            break

        if (
            max_color_reductions is not None
            and reductions_tried >= max_color_reductions
        ):
            break

        reductions_tried += 1
        attempt_log = [] if convergence_log is not None else None
        candidate = evolutionary_algorithm(
            graph=graph,
            max_colors=max_colors,
            population_size=population_size,
            generations=generations,
            tournament_size=tournament_size,
            mutation_rate=mutation_rate,
            deadline=deadline,
            convergence_log=attempt_log,
        )

        if convergence_log is not None and attempt_log is not None:
            for row in attempt_log:
                row["attempt"] = reductions_tried
                row["target_colors"] = max_colors
                convergence_log.append(row)

        if (
            is_valid_coloring(graph, candidate)
            and count_used_colors(candidate) <= max_colors
        ):
            best = candidate
        else:
            break

    return best

def benchmark_sort_key(path: Path) -> Tuple[str, int]:
    stem = path.stem

    if stem.startswith("gcol") and stem[4:].isdigit():
        return stem[:4], int(stem[4:])

    return stem, 0

def run_experiments(
    benchmarks_dir: str = "benchmarks",
    results_file: str = "results/results.csv",
    convergence_file: str = "results/convergence.csv",
    runs_per_graph: int = 3,
    population_size: int = 30,
    generations: int = 50,
    tournament_size: int = 3,
    mutation_rate: float = 0.05,
    base_seed: int = 42,
    max_color_reductions: int | None = 5,
    max_time_seconds: float | None = 60,
    time_limits_seconds: List[float | None] | None = None,
) -> None:
    benchmark_paths = sorted(Path(benchmarks_dir).glob("*.txt"), key=benchmark_sort_key)

    if not benchmark_paths:
        raise ValueError(f"No benchmark files found in {benchmarks_dir}.")

    results_path = Path(results_file)
    results_path.parent.mkdir(parents=True, exist_ok=True)
    convergence_path = Path(convergence_file)
    convergence_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "graph",
        "run",
        "seed",
        "vertices",
        "edges",
        "greedy_colors",
        "ea_colors",
        "improvement",
        "conflicts",
        "best_conflicts",
        "avg_conflicts",
        "valid",
        "fitness",
        "time_seconds",
        "population_size",
        "generations",
        "tournament_size",
        "mutation_rate",
        "max_color_reductions",
        "max_time_seconds",
    ]

    convergence_fieldnames = [
        "graph",
        "run",
        "seed",
        "max_time_seconds",
        "attempt",
        "target_colors",
        "generation",
        "best_fitness",
        "best_conflicts",
        "best_colors",
    ]
    if time_limits_seconds is None:
        time_limits_seconds = [max_time_seconds]

    with (
        results_path.open("w", newline="", encoding="utf-8") as results_handle,
        convergence_path.open("w", newline="", encoding="utf-8") as convergence_handle,
    ):
        writer = csv.DictWriter(results_handle, fieldnames=fieldnames)
        convergence_writer = csv.DictWriter(
            convergence_handle,
            fieldnames=convergence_fieldnames,
        )
        writer.writeheader()
        convergence_writer.writeheader()

        for benchmark_path in benchmark_paths:
            graph = read_dimacs_graph(str(benchmark_path))
            greedy = greedy_coloring(graph)
            greedy_colors = count_used_colors(greedy)

            for time_limit in time_limits_seconds:
                for run_index in range(runs_per_graph):
                    seed = base_seed + run_index
                    random.seed(seed)

                    start_time = time.perf_counter()
                    convergence_log = []
                    result = search_min_colors(
                        graph=graph,
                        population_size=population_size,
                        generations=generations,
                        tournament_size=tournament_size,
                        mutation_rate=mutation_rate,
                        max_color_reductions=max_color_reductions,
                        max_time_seconds=time_limit,
                        convergence_log=convergence_log,
                    )
                    elapsed = time.perf_counter() - start_time

                    conflicts = count_conflicts(graph, result)
                    used_colors = count_used_colors(result)
                    fitness = calculate_fitness(graph, result)
                    valid = is_valid_coloring(graph, result)
                    convergence_conflicts = [
                        row["best_conflicts"] for row in convergence_log
                    ]
                    best_conflicts = (
                        min(convergence_conflicts) if convergence_conflicts else conflicts
                    )
                    avg_conflicts = (
                        statistics.mean(convergence_conflicts)
                        if convergence_conflicts
                        else conflicts
                    )

                    for convergence_row in convergence_log:
                        convergence_writer.writerow(
                            {
                                "graph": benchmark_path.stem,
                                "run": run_index + 1,
                                "seed": seed,
                                "max_time_seconds": time_limit,
                                **convergence_row,
                            }
                        )

                    writer.writerow(
                        {
                            "graph": benchmark_path.stem,
                            "run": run_index + 1,
                            "seed": seed,
                            "vertices": graph.n_vertices,
                            "edges": len(graph.edges),
                            "greedy_colors": greedy_colors,
                            "ea_colors": used_colors,
                            "improvement": greedy_colors - used_colors,
                            "conflicts": conflicts,
                            "best_conflicts": best_conflicts,
                            "avg_conflicts": round(avg_conflicts, 2),
                            "valid": valid,
                            "fitness": fitness,
                            "time_seconds": round(elapsed, 4),
                            "population_size": population_size,
                            "generations": generations,
                            "tournament_size": tournament_size,
                            "mutation_rate": mutation_rate,
                            "max_color_reductions": max_color_reductions,
                            "max_time_seconds": time_limit,
                        }
                    )
                    results_handle.flush()
                    convergence_handle.flush()

                    print(
                        benchmark_path.name,
                        "limit",
                        time_limit,
                        "run",
                        run_index + 1,
                        "seed",
                        seed,
                        "colors",
                        used_colors,
                        "conflicts",
                        conflicts,
                        "time",
                        round(elapsed, 2),
                    )

    print("Results saved to:", results_path)
    print("Convergence log saved to:", convergence_path)

def read_known_best(known_best_file: str) -> Dict[str, int]:
    known_best_path = Path(known_best_file)

    if not known_best_path.exists():
        return {}

    known_best = {}

    with known_best_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            graph_name = row.get("graph")
            value = row.get("known_best")

            if graph_name and value:
                known_best[graph_name] = int(value)

    return known_best

def summarize_results(
    results_file: str = "results/results.csv",
    summary_file: str = "results/summary.csv",
    known_best_file: str = "results/known_best.csv",
) -> None:
    results_path = Path(results_file)

    if not results_path.exists():
        raise ValueError(f"Results file was not found: {results_file}")

    grouped_rows = {}

    with results_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            max_time_seconds = row.get("max_time_seconds", "")
            grouped_rows.setdefault((row["graph"], max_time_seconds), []).append(row)

    known_best = read_known_best(known_best_file)
    summary_path = Path(summary_file)
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "graph",
        "max_time_seconds",
        "runs",
        "vertices",
        "edges",
        "greedy_colors",
        "known_best",
        "best_ea_colors",
        "avg_ea_colors",
        "gap_to_known",
        "best_conflicts",
        "avg_conflicts",
        "avg_time_seconds",
        "improvement_over_greedy",
    ]

    with summary_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for graph_name, max_time_seconds in sorted(
            grouped_rows,
            key=lambda item: (benchmark_sort_key(Path(item[0])), float(item[1] or 0)),
        ):
            rows = grouped_rows[(graph_name, max_time_seconds)]
            ea_colors = [int(row["ea_colors"]) for row in rows]
            conflicts = [int(row["conflicts"]) for row in rows]
            times = [float(row["time_seconds"]) for row in rows]
            greedy_colors = int(rows[0]["greedy_colors"])
            best_ea_colors = min(ea_colors)
            graph_known_best = known_best.get(graph_name)

            writer.writerow(
                {
                    "graph": graph_name,
                    "max_time_seconds": max_time_seconds,
                    "runs": len(rows),
                    "vertices": rows[0]["vertices"],
                    "edges": rows[0]["edges"],
                    "greedy_colors": greedy_colors,
                    "known_best": graph_known_best if graph_known_best is not None else "",
                    "best_ea_colors": best_ea_colors,
                    "avg_ea_colors": round(sum(ea_colors) / len(ea_colors), 2),
                    "gap_to_known": (
                        best_ea_colors - graph_known_best
                        if graph_known_best is not None
                        else ""
                    ),
                    "best_conflicts": min(conflicts),
                    "avg_conflicts": round(sum(conflicts) / len(conflicts), 2),
                    "avg_time_seconds": round(sum(times) / len(times), 2),
                    "improvement_over_greedy": greedy_colors - best_ea_colors,
                }
            )

    print("Summary saved to:", summary_path)

def run_demo() -> None:
    graph = read_dimacs_graph("benchmarks/gcol1.txt")
    greedy = greedy_coloring(graph)
    best_result = search_min_colors(
        graph=graph,
        population_size=20,
        generations=20,
        tournament_size=3,
        mutation_rate=0.05,
    )

    print("Graph loaded successfully.")
    print("Number of vertices:", graph.n_vertices)
    print("Number of edges:", len(graph.edges))
    print("Greedy colors:", count_used_colors(greedy))
    print("Greedy valid:", is_valid_coloring(graph, greedy))
    print("Search colors:", count_used_colors(best_result))
    print("Search conflicts:", count_conflicts(graph, best_result))
    print("Search valid:", is_valid_coloring(graph, best_result))
    print("Search fitness:", calculate_fitness(graph, best_result))

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Evolutionary algorithm for the graph coloring problem."
    )
    parser.add_argument(
        "--experiment",
        action="store_true",
        help="Run experiments for all benchmark files and save CSV results.",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Create summary CSV from experiment results.",
    )
    parser.add_argument("--benchmarks-dir", default="benchmarks")
    parser.add_argument(
        "--results-dir",
        help=(
            "Directory for results.csv, summary.csv, and convergence.csv. "
            "Overrides --results-file, --summary-file, and --convergence-file."
        ),
    )
    parser.add_argument("--results-file", default="results/results.csv")
    parser.add_argument("--summary-file", default="results/summary.csv")
    parser.add_argument("--convergence-file", default="results/convergence.csv")
    parser.add_argument("--known-best-file", default="results/known_best.csv")
    parser.add_argument("--runs-per-graph", type=int, default=3)
    parser.add_argument("--population-size", type=int, default=30)
    parser.add_argument("--generations", type=int, default=50)
    parser.add_argument("--tournament-size", type=int, default=3)
    parser.add_argument("--mutation-rate", type=float, default=0.05)
    parser.add_argument("--base-seed", type=int, default=42)
    parser.add_argument(
        "--max-color-reductions",
        type=int,
        default=5,
        help="Maximum number of color-count reduction attempts after greedy baseline.",
    )
    parser.add_argument(
        "--max-time-seconds",
        type=float,
        default=60,
        help="Maximum time budget in seconds for one run on one graph.",
    )
    parser.add_argument(
        "--time-limits-seconds",
        type=float,
        nargs="+",
        help=(
            "Run the full experiment once for each listed time budget. "
            "Example: --time-limits-seconds 120 90 60 30 15"
        ),
    )
    return parser.parse_args()

def validate_args(args: argparse.Namespace) -> None:
    if args.runs_per_graph < 1:
        raise ValueError("--runs-per-graph must be at least 1.")

    if args.population_size < 1:
        raise ValueError("--population-size must be at least 1.")

    if args.generations < 1:
        raise ValueError("--generations must be at least 1.")

    if args.tournament_size < 1:
        raise ValueError("--tournament-size must be at least 1.")

    if args.tournament_size > args.population_size:
        raise ValueError("--tournament-size cannot be larger than --population-size.")

    if not 0 <= args.mutation_rate <= 1:
        raise ValueError("--mutation-rate must be between 0 and 1.")

    if args.max_color_reductions is not None and args.max_color_reductions < 0:
        raise ValueError("--max-color-reductions must be non-negative.")

    if args.max_time_seconds is not None and args.max_time_seconds <= 0:
        raise ValueError("--max-time-seconds must be positive.")

    if args.time_limits_seconds is not None:
        if any(time_limit <= 0 for time_limit in args.time_limits_seconds):
            raise ValueError("--time-limits-seconds values must be positive.")

def apply_results_dir(args: argparse.Namespace) -> None:
    if args.results_dir is None:
        return

    results_dir = Path(args.results_dir)
    args.results_file = str(results_dir / "results.csv")
    args.summary_file = str(results_dir / "summary.csv")
    args.convergence_file = str(results_dir / "convergence.csv")

if __name__ == "__main__":
    args = parse_args()

    apply_results_dir(args)

    try:
        validate_args(args)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        sys.exit(2)

    if args.summary:
        summarize_results(
            results_file=args.results_file,
            summary_file=args.summary_file,
            known_best_file=args.known_best_file,
        )
    elif args.experiment:
        run_experiments(
            benchmarks_dir=args.benchmarks_dir,
            results_file=args.results_file,
            convergence_file=args.convergence_file,
            runs_per_graph=args.runs_per_graph,
            population_size=args.population_size,
            generations=args.generations,
            tournament_size=args.tournament_size,
            mutation_rate=args.mutation_rate,
            base_seed=args.base_seed,
            max_color_reductions=args.max_color_reductions,
            max_time_seconds=args.max_time_seconds,
            time_limits_seconds=args.time_limits_seconds,
        )
    else:
        run_demo()
