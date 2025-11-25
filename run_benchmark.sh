#!/bin/bash

# MST Algorithm Benchmarking Coordination Script
# This script compiles the Go programs and runs the Python benchmarking suite

set -e  # Exit on error

echo "================================================================================"
echo "MST Algorithm Benchmark - Coordination Script"
echo "================================================================================"
echo ""

# Check if Go is installed
if ! command -v go &> /dev/null; then
    echo "Error: Go is not installed. Please install Go and try again."
    exit 1
fi

# Check if Python3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 is not installed. Please install Python3 and try again."
    exit 1
fi

# Check if required files exist
if [ ! -f "cmd/kruskal/main.go" ]; then
    echo "Error: kruskal.go not found"
    exit 1
fi

if [ ! -f "cmd/prim/main.go" ]; then
    echo "Error: prim.go not found"c
    exit 1
fi

if [ ! -f "benchmarker.py" ]; then
    echo "Error: benchmarker.py not found in current directory"
    exit 1
fi

# Make benchmarker.py executable
chmod +x benchmarker.py

# Run the Python benchmarking script
# (It will handle Go compilation internally)
echo "Starting benchmark execution..."
echo ""

python3 benchmarker.py

# Check if benchmark was successful
if [ $? -eq 0 ]; then
    echo ""
    echo "================================================================================"
    echo "Benchmark completed successfully!"
    echo "Results saved to: benchmark_agms.png"
    echo "================================================================================"
else
    echo ""
    echo "================================================================================"
    echo "Benchmark failed. Please check the error messages above."
    echo "================================================================================"
    exit 1
fi
