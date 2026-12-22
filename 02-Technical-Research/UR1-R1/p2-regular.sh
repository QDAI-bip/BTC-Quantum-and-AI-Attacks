set -eu
root=$(cd "$(dirname "$0")" && pwd)
core="$root/core_prototyp/bitcoin"
cmake -S "$core" -B "$core/build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DENABLE_WALLET=ON -DBUILD_TESTS=OFF -DBUILD_BENCH=OFF -DBUILD_TX=OFF -DBUILD_UTIL=OFF -DBUILD_GUI=OFF -DBUILD_CLI=OFF -DPython3_EXECUTABLE="$(command -v python3.10)"
cmake --build "$core/build" --target bitcoind -j 5
