# Reolink RLN8-410 performance experiments

**Hardware N7MB01 · Reolink base v3.6.5.562_26062933 · Four cameras recording continuously**

On one RLN8-410, playback could fail for recent footage even while the live feed worked. Asking for the same footage after the recorder closed the file often succeeded. The most useful change was to publish the recording index as recording time advanced, instead of relying on a fixed amount of new video for the fallback.

Peak observed delay between the recorder clock and the latest searchable recording end fell from nearly 19 minutes to **21 seconds or less on Fluent**. Both main streams peaked at 9 seconds.

| Camera and quality | Perf05 peak | Perf06 peak | Perf06 median |
|---|---:|---:|---:|
| 3 main | 104 s | 9 s | 4 s |
| 4 main | 43 s | 9 s | 4 s |
| 3 Fluent | 1,129 s | 20 s | 11 s |
| 4 Fluent | 1,124 s | 21 s | 12 s |

Perf05 and Perf06 are unofficial experimental builds. Both use the stock Reolink application stack. The figures compare two observation windows on the same recorder. We have no equivalent factory index trace. In the Perf06 run, two of twelve Fluent seeks 15 seconds behind live still failed. All 28 seeks 65 seconds behind live played across both qualities.

The native client felt more responsive to the operator. Browser results were mixed, with slower median startup and more dropped frames in the main comparison. We did not measure native application or HDMI latency.

## Try the experiment without a recorder

Download or clone this repository. From its root, run these commands with Python 3.9 or later. No additional packages, network connection or camera credentials are needed.

```sh
python3 experiment.py
python3 experiment.py --interval 16
python3 -m unittest -v
```

The script first summarizes [the measured index delays](data/index-lag.csv). It then models two hours of recording with periodic sync disabled. Compare peak lag with the number of supplemental flush requests. A shorter interval can increase disk pressure, and the index cannot publish a block that has yet to finish.

## Project notes

- [What changed and why](docs/changes.md) covers the writer, failure handling, streaming, web settings and unchanged components.
- [How we built, flashed and verified the update](docs/flash.md) records the application-only update procedure and the observed interruption.
- [Measurements and repeatable test plan](docs/testing.md) separates hardware results, browser measurements and simulation.

This is an independent research project. Reolink has not endorsed these builds. No firmware image, proprietary code, installer or recovery image is included. The Python model cannot produce a flashable package. Do not assume compatibility with another RLN8-410 hardware revision.

If you share results, include the hardware revision, base version, stream rates, recording schedule, sample counts and whether playback worked before file closure. Remove identifiers, credentials, recording names, IP addresses and footage.
