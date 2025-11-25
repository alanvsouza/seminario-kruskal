# MST Algorithm Benchmark: Kruskal vs Prim

Comprehensive benchmarking comparison of Kruskal's and Prim's minimum spanning tree algorithms implemented in Go.

## Overview

This project implements both Kruskal's and Prim's algorithms with optimized data structures and provides automated benchmarking across different graph sizes and densities.

## Features

- **Kruskal's Algorithm** with Union-Find (path compression + union by rank)
- **Prim's Algorithm** with binary heap and decrease-key operation
- **Automated Benchmarking** with random graph generation
- **Performance Visualization** comparing sparse and dense graphs
- **Complexity Analysis** with detailed comments

## Project Structure

```
.
├── cmd/
│   ├── kruskal/
│   │   └── main.go       # Kruskal's algorithm implementation
│   └── prim/
│       └── main.go       # Prim's algorithm implementation
├── benchmarker.py         # Automated benchmarking script
├── run_benchmark.sh       # Coordination script
└── README.md
```

## Algorithm Implementations

### Kruskal's Algorithm
- **Complexity**: O(E log E)
- **Data Structure**: Union-Find with path compression and union by rank
- **Best For**: Sparse graphs where E ≈ V log V

### Prim's Algorithm
- **Complexity**: O(E log V)
- **Data Structure**: Binary heap with decrease-key operation
- **Best For**: Dense graphs where E ≈ V²

## Requirements

- **Go** 1.16 or higher
- **Python** 3.7 or higher
- **matplotlib** for visualization: `pip install matplotlib`

## Usage

### Run Complete Benchmark

```bash
chmod +x run_benchmark.sh
./run_benchmark.sh
```

This will:
1. Compile both Go programs
2. Run benchmarks across multiple graph sizes (100 to 5000 vertices)
3. Test both sparse (E ≈ V log V) and dense (E ≈ V²/4) graphs
4. Generate `benchmark_agms.png` with performance comparison

### Run Individual Algorithms

Test with a sample graph:

```bash
go build -o kruskal cmd/kruskal/main.go
echo "4 5
0 1 10
0 2 6
0 3 5
1 2 15
2 3 4" | ./kruskal
```

Expected output: `19 <time_ns>` (MST cost of 19)

### Input Format

```
V E
u1 v1 w1
u2 v2 w2
...
```

- `V`: Number of vertices
- `E`: Number of edges
- `ui vi wi`: Edge from vertex `ui` to `vi` with weight `wi`

## Benchmark Results

The benchmark tests graphs of varying sizes:
- **Vertices**: 100, 500, 1000, 2000, 5000
- **Sparse**: E ≈ V log₂(V)
- **Dense**: E ≈ V²/4

### Key Findings

**Sparse Graphs (E ≈ V log V)**:
- Kruskal slightly faster or comparable to Prim
- Sorting fewer edges gives Kruskal an advantage

**Dense Graphs (E ≈ V²/4)**:
- Prim significantly faster (up to 5x)
- O(E log V) complexity dominates O(E log E) as E approaches V²

## Implementation Details

### Kruskal's Union-Find
- **Path Compression**: Flattens tree structure during `find()`
- **Union by Rank**: Attaches smaller tree under root of larger tree
- **Amortized Complexity**: O(α(n)) per operation (nearly constant)

### Prim's Binary Heap
- **Lazy Vertex Addition**: Vertices added only when discovered
- **Decrease-Key**: Updates existing heap entries instead of adding duplicates
- **Heap Size**: Maintains O(V) size, not O(E)

## Visualization

The generated graph uses logarithmic scale to clearly show performance differences across different graph sizes and densities.

## License

MIT License

## Author

Alan Souza
