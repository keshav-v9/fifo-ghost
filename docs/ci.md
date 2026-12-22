# Continuous integration

CI is a correctness gate only. **Never quote a performance number from it:** shared runners have noisy neighbours and varying processors. Benchmarks run on pinned local hardware, from `o3` binaries.

[`.github/workflows/ci.yml`](../.github/workflows/ci.yml) runs on every pull request and on pushes to `main`:

| Job | What it checks | Needs the compiler |
|---|---|---|
| Python | `ruff check` and `pytest` for `analysis/` | no |
| Proof policy | the build files load, and no rule sets `proved = False`, `unproved`, `unproved_tests` or `axioms` | no |
| Engine | `bazel build //...` proves every crate, `bazel test //...` runs the tests, and Rattle's formatter changes nothing | yes |

Rattle proves memory safety when it builds, so there is no sanitizer matrix.

## The Rattle toolchain

Bootstrapping Rattle's compiler takes 4-6 hours and about 32 GiB, so CI downloads one that was built beforehand. [`rattle.pin`](../rattle.pin) holds the Rattle commit and the compiler's SHA-256, and [`scripts/setup_rattle.sh`](../scripts/setup_rattle.sh) checks out that commit, downloads the compiler from this repo's releases and verifies it.

**Until a compiler is published, `RATTLE_SHA256` is empty and the Engine job fails.** That is deliberate: a skipped job would show as passed with nothing proved.

To publish the compiler, or to move to another Rattle commit:

1. Set `RATTLE_COMMIT` in `rattle.pin`.
2. On x86-64 Linux with AVX2, 32 GiB of memory and rustup, build that commit:

   ```sh
   source ./rattle.pin
   git clone https://github.com/anthropics/rattle ~/rattle
   git -C ~/rattle checkout "$RATTLE_COMMIT"
   (cd ~/rattle/antt && rustup target add x86_64-unknown-linux-musl)
   (cd ~/rattle/rattle && ./bootstrap.sh)   # prints the compiler's SHA-256 at the end
   ```

3. Publish it under the tag that `setup_rattle.sh` expects. A prerelease keeps it from showing as this project's latest release:

   ```sh
   gh release create "rattle-${RATTLE_COMMIT:0:12}" ~/rattle/rattle/build/rattle \
     --repo keshav-v9/fifo-ghost --prerelease \
     --title "Rattle compiler ${RATTLE_COMMIT:0:12}" --notes "Built with ./bootstrap.sh for CI."
   ```

4. Put the SHA-256 in `RATTLE_SHA256` and open a pull request.

The first run on `main` after that saves Bazel's disk cache, mostly the proofs of Rattle's logic and standard library, and later runs start from it. Pull requests only read it.
