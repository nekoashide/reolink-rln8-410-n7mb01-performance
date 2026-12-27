# What changed

## Finding the delay

On Perf04, camera 4's main recording index stopped advancing after 164 seconds. Its reported size stayed at 132,120,576 bytes. Direct requests beyond that point disconnected, even though live video worked. After a natural hourly close, the recorder served the same positions. This narrowed the problem to availability while the file was open. It did not identify which internal message or write had failed.

The recorder's normal sync path checks the selected channel and stream, recording state, handle and elapsed time. In ARM tests an eligible stream could request a flush every ten seconds. The actual callback history on hardware was unavailable. We kept this path intact and tested what would happen if requests stopped arriving.

## Perf05 and the cost of counting bytes

The recorder initialization path disabled the optional filesystem cache in all four flag combinations we exercised. On the uncached path we added a fallback after every 64 successful appends. We used the per-index append count because recording searches can reset a separate cache counter.

At 512 KiB per full block, 64 appends represent 32 MiB. A 6.4 Mb/s main recording takes roughly 42 seconds to fill that much space. A 0.23 Mb/s Fluent stream takes about 19 minutes. In the field, both Fluent files advanced from 32 to 64 MiB about 19 minutes apart. A fixed byte count was a poor way to bound playback delay.

## Perf06 and the recording clock

The ARM change in `libfilesystem.so` reuses the existing index flush routine. The equivalent decision is in [due()](../experiment.py). It runs on successful uncached normal or extended appends.

1. Capture the previous accepted recording end before the append. Use the file's index handle, which can differ from the file slot.
2. After the write, read the updated recording end. Use the recorder's existing timestamp checks.
3. For both ends, calculate `(minute * 60 + second + index_handle) // 8`. The handle offsets the boundaries across streams. The phase restarts each hour.
4. If the bucket changed or the successful append count is divisible by 64, request one metadata flush. Skip in-place replacements and leave the optional cached path alone.
5. If the supplemental flush fails, leave the completed media write alone. A later checkpoint or ordinary sync can publish the accumulated metadata.

This uses recording timestamps. No independent timer wakes up every eight seconds. A Fluent block that takes 19 seconds to complete still imposes that delay. An idle stream, rejected timestamp or ongoing storage error can stall publication. Offsetting the buckets reduces some simultaneous requests, but all eight streams can still flush within one second.

### Earlier write handling retained in Perf06

- Reject a short data cluster before publishing its index. Check for a complete 204-byte uncached index append.
- For sequential and positional metadata writes, retry interrupted calls and advance through a short positive write. Cap each operation at four calls.
- Stop the close-header write after rewind failure. Skip the timestamp update after a failed close-header write. Return the regular flush's sync result.

A partially written index entry cannot be rolled back by these checks. Higher-level callers can discard errors. We did not repair old files or change the storage format.

## Web and application changes

| Component | Change |
|---|---|
| Reolink web player | In supported NVR Fluent sessions, allow loading to start while the media source opens. Preserve deferred loading on Safari and old Edge. Avoid redundant successful live play calls. |
| Buffer recovery | First eligible live check after two seconds, then every four. Defer moderate corrections after two or more new dropped frames. Reset history on a new player. Keep a 20-second cooldown and about 1.8–2.3 seconds of buffered video after correction. |
| Login | Group ability, device and channel-status reads. Fall back to the earlier sequence if the combined result fails validation. |
| Settings | Share identical GetIsp and GetEnc calls for the same settings object and channel in one JavaScript turn. Give each reader a separate JSON copy. Expire the shared request at the next microtask. Keep writes independent. |
| Existing HTTP template | Use 128 KiB sendfile chunks, 8 KiB TLS buffers, a 256-request keepalive limit and a 256 KiB shared TLS session cache. |
| Interface resources | Repack 982 small existing SVG controls outside shared SquashFS fragments. Preserve their content. |

HTTP, icon placement and grouped login were carried forward. Their isolated contributions were not measured. Relative to Perf05, only the filesystem library, version metadata, web player and main settings bundle changed content.

## Where we stopped

The kernel, native recorder and player executables, decoder drivers, camera firmware, recording schedule and proprietary disk queue policy remained unchanged. We exercised native decoder decisions and pacing with simulated hardware replies. Giving frames priority improved one modeled delay while increasing web latency. Those tests cannot establish an HDMI improvement. No new service or diagnostic endpoint was added.
