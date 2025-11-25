package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"os"
	"time"
)

// AdjEdge represents an edge in the adjacency list (destination vertex and weight)
type AdjEdge struct {
	to, weight int
}

// Graph represents an adjacency list graph
type Graph struct {
	V   int
	adj [][]AdjEdge
}

// NewGraph creates a new graph with V vertices
func NewGraph(V int) *Graph {
	return &Graph{
		V:   V,
		adj: make([][]AdjEdge, V),
	}
}

// AddEdge adds an undirected edge to the graph
func (g *Graph) AddEdge(u, v, weight int) {
	g.adj[u] = append(g.adj[u], AdjEdge{v, weight})
	g.adj[v] = append(g.adj[v], AdjEdge{u, weight})
}

// HeapItem represents an item in the priority queue
type HeapItem struct {
	vertex int
	weight int
	index  int // Index in the heap (for decrease-key)
}

// PriorityQueue implements a min-heap with decrease-key support
type PriorityQueue struct {
	items    []*HeapItem
	indexMap map[int]int // vertex -> heap index mapping
}

func NewPriorityQueue() *PriorityQueue {
	return &PriorityQueue{
		items:    make([]*HeapItem, 0),
		indexMap: make(map[int]int),
	}
}

func (pq *PriorityQueue) Len() int { return len(pq.items) }

func (pq *PriorityQueue) Less(i, j int) bool {
	return pq.items[i].weight < pq.items[j].weight
}

func (pq *PriorityQueue) Swap(i, j int) {
	pq.items[i], pq.items[j] = pq.items[j], pq.items[i]
	pq.items[i].index = i
	pq.items[j].index = j
	pq.indexMap[pq.items[i].vertex] = i
	pq.indexMap[pq.items[j].vertex] = j
}

func (pq *PriorityQueue) Push(x interface{}) {
	item := x.(*HeapItem)
	item.index = len(pq.items)
	pq.items = append(pq.items, item)
	pq.indexMap[item.vertex] = item.index
}

func (pq *PriorityQueue) Pop() interface{} {
	old := pq.items
	n := len(old)
	item := old[n-1]
	item.index = -1
	pq.items = old[0 : n-1]
	delete(pq.indexMap, item.vertex)
	return item
}

// DecreaseKey updates the weight of a vertex in the heap
func (pq *PriorityQueue) DecreaseKey(vertex, newWeight int) {
	if idx, exists := pq.indexMap[vertex]; exists {
		if newWeight < pq.items[idx].weight {
			pq.items[idx].weight = newWeight
			heap.Fix(pq, idx)
		}
	}
}

// Contains checks if a vertex is in the heap
func (pq *PriorityQueue) Contains(vertex int) bool {
	_, exists := pq.indexMap[vertex]
	return exists
}

// Prim computes the Minimum Spanning Tree using Prim's algorithm
// Complexity: O(E log V) using binary heap with decrease-key
// - Main loop: O(V) iterations, each pop is O(log V) = O(V log V)
// - Edge relaxation: O(E) total edges, each decrease-key is O(log V) = O(E log V)
// Total: O(E log V)
//
// Note: This implementation uses LAZY vertex addition - vertices are only
// added to the heap when discovered, not all at once. This reduces overhead
// on sparse graphs.
func Prim(g *Graph) int {
	if g.V == 0 {
		return 0
	}

	// Track which vertices are in the MST
	inMST := make([]bool, g.V)

	// Priority queue containing (vertex, weight) pairs
	pq := NewPriorityQueue()
	heap.Init(pq)

	// Start with vertex 0
	heap.Push(pq, &HeapItem{vertex: 0, weight: 0})

	mstCost := 0

	// Process vertices in order of minimum edge weight
	for pq.Len() > 0 {
		// Extract minimum: O(log V)
		item := heap.Pop(pq).(*HeapItem)
		u := item.vertex
		weight := item.weight

		// Skip if already in MST
		if inMST[u] {
			continue
		}

		// Add to MST
		inMST[u] = true
		mstCost += weight

		// Relax all adjacent edges: O(degree(u))
		for _, edge := range g.adj[u] {
			v := edge.to

			// If v is not in MST, add/update it in the heap
			if !inMST[v] {
				if pq.Contains(v) {
					// Vertex already in heap, try to decrease its key
					pq.DecreaseKey(v, edge.weight)
				} else {
					// Vertex not in heap yet, add it
					heap.Push(pq, &HeapItem{vertex: v, weight: edge.weight})
				}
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

	// Create graph
	g := NewGraph(V)

	// Read edges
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

		g.AddEdge(u, v, w)
	}

	// Run Prim's algorithm and measure time
	start := time.Now()
	mstCost := Prim(g)
	elapsed := time.Since(start)

	// Output: MST cost and time in nanoseconds
	fmt.Printf("%d %d\n", mstCost, elapsed.Nanoseconds())
}
