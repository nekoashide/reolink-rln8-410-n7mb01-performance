# Measuring recorder performance

## Repeat the recording test

Use a recorder you control. Record the firmware, hardware revision, stream rates, number of cameras, file interval and workload. Keep other viewers idle for the baseline. Include a separate run with simultaneous playback. Use the same client and settings across builds.

1. Read recorder time. Query the recording index separately for main and Fluent using Search. In our API calls the display channels 3 and 4 corresponded to zero-based channels 2 and 3. Fluent used the substream.
2. Track the newest file's start, end and size. Estimate lag as recorder time at query start minus indexed end. Keep startup and missing-file observations separate. Compare size only within the same file.
3. Request playback 15 and 65 seconds behind live, including recent times beyond the listed end. Record index coverage and decode success separately. Our success criterion was twelve decoded video frames with advancing timestamps. Rebased timestamps cannot prove exact capture time.
4. At the file boundary compare the previous end with the next start. Retry the failed positions in the closed files. Decode from the new files too. Repeat over additional rotations and overwrite cycles before treating the result as stable.
5. Check disk mount, available capacity, size growth and query latency under load. File growth indicates recording activity. Measuring physical disk queue depth or sync latency requires separate instrumentation.

## What happened on hardware

Perf06 ran for about 27 minutes of monitoring across one hourly file transition. In 48 rounds, each main file grew between successive samples within the same file. The first Fluent queries still returned the previous files after restart. Both new Fluent files played within a minute. The [CSV](../data/index-lag.csv) has 48 main and 47 Fluent observations per camera for Perf06. Perf05 has 49 main and 17 Fluent observations per camera over different windows. Round numbers are local to each series. One negative Perf05 lag reflects sequential searches that outlasted the initial clock sample. Perf06 adjusted the clock estimate for request offsets.

| Playback check on cameras 3 and 4 | Successful / attempted |
|---|---:|
| Main, 15 seconds behind | 12 / 12 |
| Fluent, 15 seconds behind | 10 / 12 |
| Both qualities, 65 seconds behind | 28 / 28 |
| Closed files, including both missed positions | 14 / 14 |

Both main files closed and reopened at the same indexed second. Fluent showed one and three seconds of overlap. Both qualities played after rollover. Median search time was 660 ms, maximum 1,394 ms. Disk usage rose from 98.95% to 99.11%. The disk stayed mounted and the recording sizes advanced. The stock performance request returned error -12. Physical I/O counters and long-term overwrite behavior remain unverified.

## Recorder requests and viewing clients

These are historical measurements from one recorder. Smaller times are better. Transfer rates are higher-is-better. Clips differed and the test client capped transfers. Directory tests used six trials per method, individual command groups eight, and transfers two. The panel total is a single pass.

| Test | Factory | Perf05 | Perf06 |
|---|---:|---:|---:|
| Grouped camera directory, ms | 409.85 | 365.87 | 374.14 |
| Separate directory calls, ms | 740.25 | 704.72 | 712.47 |
| Camera status, ms | 73 | 60.41 | 61.02 |
| Encoder settings, ms | 152 | 124.17 | 140.41 |
| Four-camera Fluent transfer, Mb/s | 17.01 | 18.44 | 18.48 |
| Median panel reload, ms | 312 | 347 | 328 |
| All 13 panels, ms | 5,028 | 5,138 | 4,746 |
| First catch-up seek with injected backlog, s | 30 | 8 | 6 |

The directory benchmark reads user, status and ability information. A separate web initialization test alternated six pairs of requests for abilities, device information and status. On Perf06 the median fell from 334 ms split to 251 ms grouped. This measures those requests only.

The four-feed Chrome benchmark used three 16-second runs per build. Median startup went from 5.94 seconds on Perf05 to 6.57 on Perf06. Dropped frames rose from 93/1,392 to 119/1,368. The third Perf06 run dropped none. Recorded playback dropped 4/492 frames on Perf06. The small factory baseline was a single run.

A second test fed identical live data to two versions of the Reolink player in Chrome. We reversed player order for each camera. Neither version consistently started faster. The operator felt the native client was quicker. Native client and HDMI latency were not measured.

## Offline comparison

The original ARM harness exercised metadata writes, header reads, close and reopen with host-supplied timing and I/O. We deliberately suppressed periodic sync across eight simulated streams for two hours. Both builds closed and reopened 16 headers. Separate tests injected short writes, interrupted calls and failed syncs. The [Python model](../experiment.py) reproduces the timing decision and request counts without executing firmware.

The default block counts per hour approximate the four main and four Fluent recordings. Use `--rates` with eight positive integers in that order to try another workload. For a rough estimate, divide hourly bytes by 524,288. The model assumes steady rates, successful storage and no periodic sync. It samples once per simulated second.

| Fallback | Main peak range | Fluent peak range | Supplemental requests over two hours |
|---|---:|---:|---:|
| 64 blocks only | 41–104 s | 1,157–1,187 s | 398 |
| 8-second buckets plus 64 blocks | 7–8 s | 18 s | 5,510 |

In a separate hour with four main streams and normal sync enabled, Perf06 added 1,996 requests to 1,440 regular ones. With irregular append intervals of up to 19 seconds, peak lag reached 24 seconds. The extra disk work is the main tradeoff. These counts are simulated requests, not measured physical disk writes.
