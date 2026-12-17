set -eu
d=../scratch/recast/Recast
g++ -std=c++17 -O3 -I"$d"/Include src/reach.cpp "$d"/Source/*.cpp -o ../scratch/reach
