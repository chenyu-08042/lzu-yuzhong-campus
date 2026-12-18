#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work out
g++ -std=c++17 -O3 -march=native -ffast-math -fopenmp src/main.cpp -o work/survey.new
mv work/survey.new work/survey

