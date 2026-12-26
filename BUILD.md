# Build and test

First extract the complete source tree from the LHA release download.
The commands below are run from that extracted directory, which contains
`src/`, `tests/`, `runtime-source/` and `Devs/USBHardware/`.

The supplied binary is an Amiga HUNK device, built for `-march=68000`,
`-msoft-float`, `-Os`, Exec API 37, using AROS m68k GCC 6.5.0.

AROS source revision used:
`4fc7c0b7f501b2c1592b5a8cc1a08cb41bb0910f`
([AROS source](https://github.com/aros-development-team/AROS)).

The original driver is based on
[ezrec/poseidon-sl811hs](https://github.com/ezrec/poseidon-sl811hs).

With an already configured AROS m68k source/build tree and its SDK/runtime libs:

```sh
python3 build_amiga.py --aros-build /path/to/aros-build \
  --aros-source /path/to/AROS --work-dir /path/to/new-build
```

If needed, supply `--extra-include /path/to/headers` for Boost preprocessor headers.
The script requires genmodule, m68k-aros-gcc, elf2hunk, AROS support/autoinit/exec/
utility libraries and libgcc. It recompiles the sources and writes the device
under `Devs/USBHardware/` plus build artifacts under `checks/`.

The `runtime-source/` directory retains relevant runtime/generated sources with
machine-local path references normalized for portability. Rebuilding regenerates
module definitions from `src/pathway.conf`. Full unmodified AROS sources are
identified by the pinned commit above.

Checks:

```sh
ASAN_OPTIONS=detect_leaks=0 python3 tests/run.py
python3 tests/query_abi.py
python3 tests/verify_hunk.py
```

The 40.15 host regression suite passed 2,232,851 assertions per build at
O0/UBSan and O2/ASan+UBSan. LeakSanitizer was disabled for the development
execution environment's ptrace restriction. `query_abi.py` checks the metadata
pointer ABI and that the version comes from the opened device rather than the
chip revision. HUNK verification checks structural loading/relocation, not a
complete AmigaOS execution. See `release.json` for binary/source hashes.
