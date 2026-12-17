set -eu
nifly=${NIFLY:-../scratch/nifly}
if ! test -f "$nifly/build/libnifly.a"; then
 (cd "$nifly"; mkdir -p build; cd build
 printf '%s\n' ../src/*.cpp | xargs -P2 -n1 g++ -std=c++17 -O1 -ffp-contract=off -I../include -I../external -c
 ar rcs libnifly.a *.o)
fi
g++ -std=c++17 -O1 -I"$nifly/include" -I"$nifly/external" src/writer.cpp "$nifly/build/libnifly.a" -o ../scratch/nifwrite
