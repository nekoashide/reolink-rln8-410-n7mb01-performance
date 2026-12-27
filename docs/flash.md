# How we built and flashed Perf06

This is a record of one successful lab installation. The project does not distribute a firmware package or a complete build environment. A wrong image can leave a recorder unbootable or interrupt recording. Use a spare recorder and test disk, preserve important footage elsewhere, and verify a recovery path before attempting your own trial. We did not establish a hardware recovery procedure.

## 1. Match the exact target

| Item | Tested value |
|---|---|
| Recorder | RLN8-410 |
| Hardware | N7MB01 |
| Base | v3.6.5.562_26062933 |
| Source package SHA-256 | `fda48ef2c668bf65d0144dc494e50e7724b9ee60e35382f1982ed3a3461993b9` |
| Experimental application image | `RLN8-410.N7MB01-perf06.paks` |
| Image length | 27,656,384 bytes |
| Image SHA-256 | `a8eb7578734e88a5ea2181c588e38590bb6ca22e26333a3ba3a0834b1671c2d8` |

We matched the model, hardware revision and base version from the recorder before uploading. The source digest identifies the factory package used in this experiment. The second digest identifies our exact build. It cannot validate a different custom build or establish compatibility by itself.

## 2. Assemble and validate offline

We extracted the application volume from the matching factory package. We assembled the [recording changes](changes.md) for ARMv7, applied them to the matching filesystem library and updated the existing Reolink web resources and version metadata. We rebuilt the SquashFS application filesystem in its UBI volume, preserving file ownership, permissions and inventory. We packaged only the application component, updating lengths and integrity checks. The kernel and bootloader were outside the update.

The build had 7,088 filesystem entries. Two independent builds matched byte for byte. We compared the extracted result against the previous image, checked the change list, loaded the library under ARM emulation and ran simulated installer and interruption tests. The simulated receiver read back all 211 application blocks. These checks do not guarantee successful hardware installation.

## 3. Upload over the local network

We used the recorder's authenticated HTTPS upgrade interface from a local client. We verified the recorder's certificate against its saved fingerprint, checked a local encrypted configuration backup, recorded current settings and checked camera and disk state. The recorder was already running Perf05.

1. Sign in with an authorized administrator session and verify the target again. Keep power and the wired connection stable throughout the update.
2. Send the recorder's `UpgradePrepare` command with the verified filename and byte length. In this trial `restoreCfg=0` kept settings reset disabled and `ipcChnBit="0"` selected no camera firmware targets.
3. After a successful response, use the `Upgrade` operation to send the package as ordered multipart chunks of 40,960 bytes with a shorter final chunk. Use a single transfer identifier, zero-based chunk numbers and the full package length. Wait for acknowledgment of each chunk before advancing.
4. We received 676 acknowledgments covering all 27,656,384 bytes. The recorder went offline and restarted automatically. We did not issue another reboot or repeat the upload. If status is ambiguous, establish recorder state before considering another action.

The upload client and authentication material are excluded. The fields above describe the tested workflow. They are not a universal API contract for other versions.

## 4. Verify the installation

The device continued to report the factory base version. We fetched both web assets without using the browser cache and compared SHA-256 digests of their decompressed contents with the built image.

| Served asset | SHA-256 |
|---|---|
| `/js/BcH5Player.js` | `90300a7c42372276116f16529b873b27be066d2405426bdd55c477fe0bc90440` |
| `/js/main.17d6ee46.js` | `580979f63fae2416f2afe00bb5757338836836076d607420630916080589ae89` |

Both matched. We did not read back raw flash on the physical recorder. The camera list and settings comparison agreed with preflight. All four cameras resumed recording after a **151–152 second gap**. We checked disk mount, fresh searches, decoded playback and the next hourly file boundary using the [test plan](testing.md).
