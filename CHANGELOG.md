# Changelog

## 40.15 - 25 December 2026

Normal build. Correct the version reported to Trident: return the loaded device's
software version/revision. Retain the chip revision in the controller description.
USB transfer behavior is unchanged from normal 40.13.

## 40.13 - 25 December 2026

Double RAM buffering on host bank A for full-speed bulk transfers. Prepare the
next OUT payload while the current packet runs; arm the next full bulk IN in the
other buffer before copying the previous payload. Preserve ACK/NAK ordering,
DATA toggles, short packets, retries, cancellation and silicon errata workarounds.

## Earlier work

Corrected handling of combined NAK/error status, bulk retry delays, transfer
boundaries, control status phases, cancellation, timer ownership and missed
completion interrupts. Added bounded task-context completion polling.

Versions 40.12 and 40.14 were separate diagnostic builds and are not customer
normal-driver downloads in this repository.
