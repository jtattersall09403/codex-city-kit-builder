# Shared sampling compiler trial

The staged Thorn binding and the workshop source at `kits/core/tooling.py` were byte-identical before this trial. The compiler input is `kits/core/sampling.cpp`. The current Python memoization avoids a second compile inside one interpreter. It expires on every process exit.

## Scope

The proposal changes only the loader for the sampling functions. It leaves the C++ source and all binding signatures unchanged. An unset or empty `KIT_SAMPLING_CACHE` retains the original process-private temporary build. To opt in on Linux, set an absolute path in a trusted private work area outside the checkout. The parent must exist. For example, a user with a private home can export `KIT_SAMPLING_CACHE="$HOME/.city-kit-sampling"`. A dedicated directory is created with mode 0700 if absent. A shared directory, symlink, relative path, parent traversal or writable ancestor is rejected. Never point this variable at a repository, public scratch folder, externally supplied cache or shared service account.

- The key includes the source hash, compiler driver digest, driver path, version and target report, flags and preprocessed input. Each process runs the preprocessor once on first binding use. Compilation consumes that exact snapshot, including system headers. Absolute source paths in line markers can limit reuse across separate working trees.
- A directory lock serializes lookups and compilation in this dedicated cache. Concurrent processes can preprocess independently. Only the first process compiles a missing key. Atomic renames publish the library and then its receipt. A later reader repairs missing or mismatched pairs. A failed compile does not publish partial output.
- The loader checks ownership, regular-file status, hard-link count and permissions before matching SHA-256. This detects accidental damage. A same-account writer or compromised compiler could alter both files. The toolchain and the account are trusted. The linker, assembler, runtime, compiler back end and indirect toolchain configuration are not all independently fingerprinted. Use a fresh directory after a toolchain replacement.
- Use a local filesystem with POSIX lock and rename semantics. The cache has no automatic eviction. Unset the variable to return to a temporary build. Retire the dedicated directory only after all local jobs stop.

## Reproduce

The trial uses a clean copy of the original binding and an adjacent copy of its C++ file in OLD. NEW contains the proposed binding and the identical C++ file. WORK is an existing directory under a trusted user-owned path. Run from the directory containing this report with NumPy available.

```sh
python -B verify_cache.py "$OLD" "$NEW" "$WORK"
```

The harness creates an isolated test copy inside WORK. Only that temporary copy is altered for the source-change test. The Python audit hook counts compiler invocations with an output argument. The timing covers first library access including preprocessing, lock wait and loading. It excludes interpreter startup and the geometry tests. Concurrent cold starts share a wall-clock interval. The times are observations under shared CPU load.

Each successful child runs the existing tooling self-test, including UV seams, coverage, ribbon sampling, displacement and corner normals. It also hashes dtype, shape and raw output bytes for two subdivision methods, a ribbon variant, float and double indexing, displaced geometry and smoothed normals. The stress run rejects a shared directory, a directory symlink and parent traversal. It then races four cold starts, tests repeated warm starts, truncates an inactive test library to force recovery, and changes the test source to verify invalidation. No generated native binaries belong in the workshop or its evidence.

## Measured run

[Process receipt](proof.json) records 52.020 seconds for the original uncached binding. Four concurrent processes with an empty cache launched one compiler build, all finishing first access in 51.46–52.29 seconds. Four subsequent fresh processes launched zero compiler builds, with first accesses of 1.03–2.52 seconds and median 1.629 seconds. The deliberate corruption test paid for a full rebuild, as did the source change. All ten successful cached processes returned identical self-test results and array hashes to the original. These are binding timings only. Any change to the shared loader still requires the workshop's normal staging, dependency and scope checks.
