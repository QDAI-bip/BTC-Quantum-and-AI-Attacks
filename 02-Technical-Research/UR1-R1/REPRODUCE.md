# Reproduce UR1-R1

Use an isolated regtest environment with Python 3.10, CMake, Ninja, a supported C++ toolchain and the Bitcoin Core v32.1 build dependencies, including the wallet's SQLite dependency. The recorded run used AppleClang 21.0.0, CMake 4.5.1, Ninja 1.13.2 and Python 3.10.22. The functional runner needs local IPv4 or IPv6 loopback ports for RPC and P2P traffic.

## Reconstruct the verified sources

Run this from `02-Technical-Research/UR1-R1` in the repository. The upstream checkout is pinned by commit. For offline reconstruction, copy an existing Git checkout of Bitcoin Core at that revision into the work directory instead of cloning.

```sh
set -eu
release_dir=$PWD
work_dir=$(mktemp -d)
mkdir "$work_dir/core_prototyp"

git clone https://github.com/bitcoin/bitcoin.git "$work_dir/core_prototyp/bitcoin"
git -C "$work_dir/core_prototyp/bitcoin" checkout --detach f0de87f040621468b956f01f526a43a010310501
test "$(git -C "$work_dir/core_prototyp/bitcoin" rev-parse HEAD)" = f0de87f040621468b956f01f526a43a010310501
git -C "$work_dir/core_prototyp/bitcoin" apply --check "$release_dir/bitcoin-core-ur1-r1.patch"
git -C "$work_dir/core_prototyp/bitcoin" apply "$release_dir/bitcoin-core-ur1-r1.patch"
cp -R "$release_dir/werkzeuge" "$work_dir/"
cp "$release_dir/p2-regular.sh" "$work_dir/"
cd "$work_dir"
shasum -a 256 -c "$release_dir/SOURCE-SHA256SUMS"
```

The source manifest verifies the reproducible technical tree. The release-facing draft is covered by the repository package checksum and identified in the version manifest.

The patch expects a Git checkout. An upstream source archive may already have expanded the Git export placeholders in two files. The patch incorporates the exact expanded file content used in the tested R1 tree.

## Build and run the existing functional tests

Continue from the reconstructed work directory. Save the runner output and the CSV with any reproduced result.

```sh
sh p2-regular.sh
build_dir="$PWD/core_prototyp/bitcoin/build"
run_dir=$(mktemp -d)
printf 'Results directory: %s\n' "$run_dir"
env -u PYTHONPATH BITCOIND="$build_dir/bin/bitcoind" K1_AUTH=M K1_TRAEGER=K1 \
  python3.10 -B "$build_dir/test/functional/test_runner.py" --jobs=1 \
  --tmpdirprefix="$run_dir" --resultsfile="$run_dir/results.csv" \
  feature_k1_p2_order.py feature_k1_p2_snapshot.py feature_k1_p2_peer.py \
  feature_k1_template_history.py feature_k1_history_fetch.py \
  feature_k1_profile_compat.py feature_k1_pruning.py feature_k1_p2_child.py
```

The recorded run has eight individual `Passed` rows and a passing aggregate row. Six other scripts are selectable by name for specialized stock or instrumented daemon setups. Those runs were outside the R1 terminal evidence.

[Evidence and scope](evidence/README.md) · [Version manifest](VERSION.md)
