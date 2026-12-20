set -eu
d="${RECAST:-../scratch/recast}"/Recast
cache="${KIT_BINARY_CACHE:-../scratch}"
mkdir -p "$cache"
g++ -std=c++17 -O3 -I"$d"/Include src/reach.cpp "$d"/Source/*.cpp -o "$cache"/reach
