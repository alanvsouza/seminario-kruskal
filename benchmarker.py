#!/usr/bin/env python3
"""
Benchmarking script for comparing Kruskal's and Prim's MST algorithms.
Generates random graphs of varying sizes and densities, runs the Go implementations,
and produces performance comparison visualizations.
"""

import subprocess
import random
import math
import time
import sys
import os
from typing import List, Tuple

try:
    import matplotlib.pyplot as plt
except ImportError:
    print("Error: matplotlib is required. Install with: pip install matplotlib")
    sys.exit(1)


def generate_graph(V: int, E: int) -> Tuple[int, int, List[Tuple[int, int, int]]]:
    """
    Generate a random connected graph with V vertices and E edges.
    
    Args:
        V: Number of vertices
        E: Number of edges
        
    Returns:
        Tuple of (V, E, edges) where edges is a list of (u, v, weight) tuples
    """
    if E < V - 1:
        raise ValueError(f"Need at least {V-1} edges to connect {V} vertices")
    
    if E > V * (V - 1) // 2:
        E = V * (V - 1) // 2  # Maximum edges in undirected graph
    
    edges = []
    edge_set = set()
    
    # Step 1: Create a spanning tree to ensure connectivity
    vertices = list(range(V))
    random.shuffle(vertices)
    
    for i in range(1, V):
        # Connect vertex i to a random previous vertex
        j = random.randint(0, i - 1)
        u, v = vertices[j], vertices[i]
        weight = random.randint(1, 1000)
        edges.append((u, v, weight))
        edge_set.add((min(u, v), max(u, v)))
    
    # Step 2: Add remaining random edges
    remaining = E - (V - 1)
    attempts = 0
    max_attempts = remaining * 10
    
    while len(edges) < E and attempts < max_attempts:
        u = random.randint(0, V - 1)
        v = random.randint(0, V - 1)
        
        if u != v:
            edge_key = (min(u, v), max(u, v))
            if edge_key not in edge_set:
                weight = random.randint(1, 1000)
                edges.append((u, v, weight))
                edge_set.add(edge_key)
        
        attempts += 1
    
    return V, len(edges), edges


def write_graph_to_stdin(V: int, E: int, edges: List[Tuple[int, int, int]]) -> str:
    """
    Convert graph to the input format expected by Go programs.
    
    Returns:
        Graph as a string in the format:
        V E
        u1 v1 w1
        u2 v2 w2
        ...
    """
    lines = [f"{V} {E}"]
    for u, v, w in edges:
        lines.append(f"{u} {v} {w}")
    return "\n".join(lines)


def compile_programs() -> bool:
    """
    Compile the Go programs.
    
    Returns:
        True if successful, False otherwise
    """
    print("Compiling Go programs...")
    
    try:
        # Compile kruskal from cmd/kruskal
        result = subprocess.run(
            ["go", "build", "-o", "kruskal", "cmd/kruskal/main.go"],
            capture_output=True,
            text=True,
            env={**os.environ, "GO111MODULE": "off"}
        )
        if result.returncode != 0:
            print(f"Error compiling kruskal:\n{result.stderr}")
            return False
        
        # Compile prim from cmd/prim
        result = subprocess.run(
            ["go", "build", "-o", "prim", "cmd/prim/main.go"],
            capture_output=True,
            text=True,
            env={**os.environ, "GO111MODULE": "off"}
        )
        if result.returncode != 0:
            print(f"Error compiling prim:\n{result.stderr}")
            return False
        
        print("Compilation successful!\n")
        return True
        
    except FileNotFoundError:
        print("Error: Go compiler not found. Please install Go.")
        return False


def run_algorithm(program: str, graph_input: str) -> Tuple[int, int]:
    """
    Run a Go program with the given graph input.
    
    Args:
        program: Path to the compiled binary
        graph_input: Graph in the expected input format
        
    Returns:
        Tuple of (mst_cost, time_ns)
    """
    result = subprocess.run(
        [f"./{program}"],
        input=graph_input,
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        raise RuntimeError(f"Error running {program}:\n{result.stderr}")
    
    output = result.stdout.strip()
    cost, time_ns = map(int, output.split())
    return cost, time_ns


def run_benchmarks():
    """
    Run comprehensive benchmarks comparing Kruskal and Prim algorithms.
    """
    # Test configurations: (V, density_type)
    configs = []
    
    vertex_counts = [100, 500, 1000, 2000, 5000]
    
    for V in vertex_counts:
        # Sparse graph: E ≈ V * log(V)
        E_sparse = int(V * math.log2(V))
        configs.append((V, E_sparse, "sparse"))
        
        # Dense graph: E ≈ V^2 / 4
        E_dense = min(V * (V - 1) // 2, V * V // 4)
        configs.append((V, E_dense, "dense"))
    
    results = {
        "kruskal_sparse": [],
        "kruskal_dense": [],
        "prim_sparse": [],
        "prim_dense": [],
        "vertices": vertex_counts,
    }
    
    print("Running benchmarks...")
    print("=" * 80)
    
    for V, E, density in configs:
        print(f"\nTesting: V={V}, E={E} ({density})")
        
        # Generate random graph
        V, E, edges = generate_graph(V, E)
        graph_input = write_graph_to_stdin(V, E, edges)
        
        # Run Kruskal
        kruskal_cost, kruskal_time = run_algorithm("kruskal", graph_input)
        kruskal_ms = kruskal_time / 1_000_000  # Convert ns to ms
        
        # Run Prim
        prim_cost, prim_time = run_algorithm("prim", graph_input)
        prim_ms = prim_time / 1_000_000  # Convert ns to ms
        
        # Verify both algorithms produce the same MST cost
        if kruskal_cost != prim_cost:
            print(f"WARNING: MST costs differ! Kruskal={kruskal_cost}, Prim={prim_cost}")
        
        print(f"  Kruskal: {kruskal_ms:8.2f} ms (MST cost: {kruskal_cost})")
        print(f"  Prim:    {prim_ms:8.2f} ms (MST cost: {prim_cost})")
        
        # Store results
        if density == "sparse":
            results["kruskal_sparse"].append(kruskal_ms)
            results["prim_sparse"].append(prim_ms)
        else:
            results["kruskal_dense"].append(kruskal_ms)
            results["prim_dense"].append(prim_ms)
    
    print("\n" + "=" * 80)
    return results


def plot_results(results: dict):
    """
    Create visualization of benchmark results.
    
    Args:
        results: Dictionary containing benchmark results
    """
    print("\nGenerating visualization...")
    
    vertices = results["vertices"]
    
    # Create subplots for better comparison
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Plot 1: Sparse graphs
    ax1.plot(vertices, results["kruskal_sparse"], 
             marker='o', linewidth=2.5, markersize=10,
             label='Kruskal', color='#2E86AB')
    ax1.plot(vertices, results["prim_sparse"], 
             marker='^', linewidth=2.5, markersize=10,
             label='Prim', color='#C73E1D')
    
    ax1.set_xlabel('Number of Vertices (V)', fontsize=13, fontweight='bold')
    ax1.set_ylabel('Execution Time (ms)', fontsize=13, fontweight='bold')
    ax1.set_title('Sparse Graphs (E ≈ V log V)', fontsize=14, fontweight='bold', pad=15)
    ax1.legend(loc='upper left', fontsize=11, framealpha=0.95)
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.set_yscale('log')  # Log scale for better differentiation
    
    # Plot 2: Dense graphs
    ax2.plot(vertices, results["kruskal_dense"], 
             marker='o', linewidth=2.5, markersize=10,
             label='Kruskal', color='#2E86AB')
    ax2.plot(vertices, results["prim_dense"], 
             marker='^', linewidth=2.5, markersize=10,
             label='Prim', color='#C73E1D')
    
    ax2.set_xlabel('Number of Vertices (V)', fontsize=13, fontweight='bold')
    ax2.set_ylabel('Execution Time (ms)', fontsize=13, fontweight='bold')
    ax2.set_title('Dense Graphs (E ≈ V²/4)', fontsize=14, fontweight='bold', pad=15)
    ax2.legend(loc='upper left', fontsize=11, framealpha=0.95)
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.set_yscale('log')  # Log scale for better differentiation
    
    # Overall title
    fig.suptitle('MST Algorithm Performance Comparison: Kruskal vs Prim', 
                 fontsize=16, fontweight='bold', y=1.02)
    
    plt.tight_layout()
    
    # Save figure
    output_file = 'benchmark_agms.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Visualization saved to: {output_file}")
    
    # Optionally display the plot
    # plt.show()


def print_report(results: dict):
    """
    Print a detailed text report of benchmark results.
    
    Args:
        results: Dictionary containing benchmark results
    """
    print("\n" + "=" * 80)
    print("BENCHMARK REPORT")
    print("=" * 80)
    
    vertices = results["vertices"]
    
    print("\nSPARSE GRAPHS (E ≈ V log V):")
    print("-" * 80)
    print(f"{'V':<10} {'Kruskal (ms)':<15} {'Prim (ms)':<15} {'Speedup':<15}")
    print("-" * 80)
    
    for i, v in enumerate(vertices):
        k_time = results["kruskal_sparse"][i]
        p_time = results["prim_sparse"][i]
        speedup = f"{k_time/p_time:.2f}x" if p_time < k_time else f"{p_time/k_time:.2f}x"
        faster = "(Prim)" if p_time < k_time else "(Kruskal)"
        print(f"{v:<10} {k_time:<15.2f} {p_time:<15.2f} {speedup} {faster}")
    
    print("\nDENSE GRAPHS (E ≈ V²/4):")
    print("-" * 80)
    print(f"{'V':<10} {'Kruskal (ms)':<15} {'Prim (ms)':<15} {'Speedup':<15}")
    print("-" * 80)
    
    for i, v in enumerate(vertices):
        k_time = results["kruskal_dense"][i]
        p_time = results["prim_dense"][i]
        speedup = f"{k_time/p_time:.2f}x" if p_time < k_time else f"{p_time/k_time:.2f}x"
        faster = "(Prim)" if p_time < k_time else "(Kruskal)"
        print(f"{v:<10} {k_time:<15.2f} {p_time:<15.2f} {speedup} {faster}")
    
    print("\n" + "=" * 80)


def main():
    """
    Main entry point for the benchmarking script.
    """
    print("=" * 80)
    print("MST ALGORITHM BENCHMARKING TOOL")
    print("Comparing Kruskal's and Prim's Algorithms")
    print("=" * 80)
    print()
    
    # Compile programs
    if not compile_programs():
        sys.exit(1)
    
    # Run benchmarks
    results = run_benchmarks()
    
    # Generate visualization
    plot_results(results)
    
    # Print report
    print_report(results)
    
    print("\nBenchmarking complete!")


if __name__ == "__main__":
    main()
