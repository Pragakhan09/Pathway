# Pathway

Normal `pathway.device` driver for the **PathWay SL811HS clockport USB controller**,
used with the **Poseidon USB stack**. Trident is Poseidon's configuration utility.

## Download

**Current normal version: 40.15 (25 December 2026).**

[Download the latest Amiga LHA package](https://github.com/Pragakhan09/Pathway/releases/latest/download/Pathway-driver.lha)

[All releases](https://github.com/Pragakhan09/Pathway/releases)

The archive includes the driver, installation instructions, source code and
third-party license notices. It does **not** contain the temporary measurement
driver, PathwayMeasure, Poseidon or FAT95.

## Install

1. Install Poseidon separately if it is not already present.
2. Back up your existing `DEVS:USBHardware/pathway.device`, if any.
3. Extract the LHA and copy **only** `Devs/USBHardware/pathway.device` to
   `DEVS:USBHardware/` on the Amiga.
4. Restart the Amiga completely to unload an older resident driver.
5. In Trident, add/select `DEVS:USBHardware/pathway.device`, **unit 0**, and put
   it online. Save the Poseidon configuration.

A suitable filesystem such as FAT95 is also required for FAT-formatted USB
storage. Device compatibility depends on the peripheral and Poseidon classes.
For hardware power selection and connector orientation, follow the instructions
supplied with your PathWay board.

## Features and compatibility

- SL811HS USB 1.1 full-speed host controller; 8-bit clockport access.
- Tested on the user's Amiga 1200 setup with USB flash drives and USB mice.
- Double RAM buffering for full-speed bulk transfers, with one USB packet
  outstanding at a time.
- Normal driver: no A/B measurement controls or per-byte performance counters.
- 68000, software floating point, Exec 37 / AmigaOS 2.04+ **build target**.
  The full Poseidon/filesystem combination has its own requirements and was
  not separately validated on AmigaOS 2.04.
- Isochronous transfers are not implemented.

Transfer speed depends on CPU speed, clockport timing, USB device, filesystem
and system configuration. A related instrumented build on the tested setup
measured about **225-230 kB/s**, with roughly 25% more throughput from double
buffering. This is a measurement of that setup, not a guaranteed transfer rate.

Version 40.15 changes only the information shown in Trident: it reports the
loaded software version, with the SL811HS chip revision in the description.
Its USB transfer code is unchanged from the normal 40.13 build. The 40.15 UI
change was build-tested; the hardware transfer measurements used the related
40.14 diagnostic build.

## Source and verification

The complete source tree is included **inside the LHA download**: driver source
in `src/`, tests in `tests/`, and runtime source snapshots in `runtime-source/`.
Extract the LHA before using the build/test commands below. The repository
currently hosts the downloads and documentation; PCB/PCBA files may be added
separately in future. See [BUILD.md](BUILD.md) and [CHANGELOG.md](CHANGELOG.md).

```sh
ASAN_OPTIONS=detect_leaks=0 python3 tests/run.py
python3 tests/query_abi.py
python3 tests/verify_hunk.py
```

The host tests use simulated Exec/chip-register interfaces. They do not replace
physical Amiga testing. The normal driver passed both host sanitizer builds;
the emitted HUNK file and its relocations were checked separately.

## Credits and licenses

Based on Jason S. McMullan's [poseidon-sl811hs](https://github.com/ezrec/poseidon-sl811hs).
The original driver license is retained in [LICENSE.txt](LICENSE.txt).
AROS runtime components and GCC runtime retain their own licenses, included
in the LHA under `licenses/`.
See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

This repository distributes the driver software. It does not publish or grant
an additional license for PathWay PCB designs, artwork or trademarks.
