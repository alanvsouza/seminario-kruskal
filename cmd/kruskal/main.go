package main

import (
	"bufio"
	"fmt"
	"os"
	"sort"
	"time"
)

// UnionFind (Disjoint Set Union) data structure
// with path compression and union by rank
type UnionFind struct {
	parent []int
	rank   []int
}

// Edge represents a weighted edge in the graph
type Edge struct {
	u, v, weight int
}

// NewUnionFind creates a new Union-Find structure for n elements
func NewUnionFind(n int) *UnionFind {
	uf := &UnionFind{
		parent: make([]int, n),
		rank:   make([]int, n),
	}
	for i := 0; i < n; i++ {
		uf.parent[i] = i
		uf.rank[i] = 0
	}
	return uf
}

// Find returns the representative (root) of the set containing x
// Uses path compression for optimization: O(α(n)) amortized
func (uf *UnionFind) Find(x int) int {
	if uf.parent[x] != x {
		uf.parent[x] = uf.Find(uf.parent[x]) // Path compression
	}
	return uf.parent[x]
}

// Union merges the sets containing x and y
// Uses union by rank for optimization: O(α(n)) amortized
// Returns true if union was performed, false if already in same set
func (uf *UnionFind) Union(x, y int) bool {
	rootX := uf.Find(x)
	rootY := uf.Find(y)

	if rootX == rootY {
		return false // Already in the same set
	}

	// Union by rank: attach smaller rank tree under root of higher rank tree
	if uf.rank[rootX] < uf.rank[rootY] {
		uf.parent[rootX] = rootY
	} else if uf.rank[rootX] > uf.rank[rootY] {
		uf.parent[rootY] = rootX
	} else {
		uf.parent[rootY] = rootX
		uf.rank[rootX]++
	}

	return true
}

// Kruskal computes the Minimum Spanning Tree using Kruskal's algorithm
// Complexity: O(E log E) where E is the number of edges
// - Sorting edges: O(E log E)
// - Union-Find operations: O(E α(V)) where α is inverse Ackermann (nearly constant)
// Total: O(E log E)
func Kruskal(V int, edges []Edge) int {
	// Sort edges by weight in ascending order: O(E log E)
	sort.Slice(edges, func(i, j int) bool {
		return edges[i].weight < edges[j].weight
	})

	uf := NewUnionFind(V)
	mstCost := 0
	edgesAdded := 0

	// Iterate through sorted edges: O(E)
	for _, edge := range edges {
		// Check if adding this edge creates a cycle: O(α(V))
		if uf.Union(edge.u, edge.v) {
			mstCost += edge.weight
			edgesAdded++

			// MST has exactly V-1 edges
			if edgesAdded == V-1 {
				break
			}
		}
	}

	return mstCost
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Split(bufio.ScanWords)

	// Read V (vertices) and E (edges)
	scanner.Scan()
	var V int
	fmt.Sscanf(scanner.Text(), "%d", &V)

	scanner.Scan()
	var E int
	fmt.Sscanf(scanner.Text(), "%d", &E)

	// Read edges
	edges := make([]Edge, E)
	for i := 0; i < E; i++ {
		scanner.Scan()
		var u int
		fmt.Sscanf(scanner.Text(), "%d", &u)

		scanner.Scan()
		var v int
		fmt.Sscanf(scanner.Text(), "%d", &v)

		scanner.Scan()
		var w int
		fmt.Sscanf(scanner.Text(), "%d", &w)

		edges[i] = Edge{u, v, w}
	}

	// Run Kruskal's algorithm and measure time
	start := time.Now()
	mstCost := Kruskal(V, edges)
	elapsed := time.Since(start)

	// Output: MST cost and time in nanoseconds
	fmt.Printf("%d %d\n", mstCost, elapsed.Nanoseconds())
}
