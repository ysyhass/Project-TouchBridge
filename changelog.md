# Changelog

All notable changes to this fork, Project TouchBridge, are listed here. The upstream baseline is OneOS 0.5.56, available at https://github.com/fahadalijaved/OneOS. Versions are this fork own version numbers; release dates are not recorded.

## 2.2.3

TouchBridge is experimental. Touch the screen and it bridges into a guest system that is not in OneOS mainline. This release adds RisingOS 9 as a second guest next to One UI 5.1, and fixes the kernel log that kept filling storage.

### Added: RisingOS 9.0 GAPPS guest, Android 17 SDK 37
- New guest image: RisingOS 9.0 GAPPS, built from the treble arm64 A/B GAPPS GSI 20261207 with MysticGSI. Packaged as OneOS_RisingOS9_GAPPS.img.gz, 2279643955 bytes, SHA-256 45e71ab89b0abe73429f681105ee947c032e0c3d28adb9477c1cf5f7fedd9c75. The raw image is 4778414080 bytes, SHA-256 8d2adaeb... Build ID CP2A.260605.016, security patch 2026-11-01.
- Image entry ID risingos9-gapps, family RISINGOS with its own guest data, detected by the org.risingos. package prefix and checked before the LineageOS check. Google services are on and the GmsCore payload is presented.
- Package set risingos: 36 files pinned in app-android/packages/risingos.sha256, covering services, framework, telephony-common, vold, service.incremental, libcamera, telephony, the OneOS guard and injection files, the return and Pixel overlays, 21 APEX payloads including gmssystem, and the guest app. Tethering and cellbroadcast are left out, as for LineageOS.
- Return-path pins for RisingOS vold and service.incremental.so, covering the start and try_start code, and for crashrecovery-aosp.apex with AOSP RescueParty, so Back to One UI works in place.
- Series risingos for the Galaxy S23 SM-S911. The S23 moves out of the S25 series, and the series carries both the One UI 5.1 and RisingOS sets.
- Profile s-8550 offers RisingOS beside One UI 5.1.
- RisingOS artwork os_risingos.webp, os_risingos_header.webp and the os_risingos card, copies of the PixelOS artwork, mapped in the host and guest artwork views. Swap these files later to change it.
- Prepare accepts RisingOS on the S23, with rows for profile, set, image, image family, set file list and the data family in oneos_root.sh.
- The session uses the AOSP framework path, since the image has no oplus-services.jar.
- CPU check: RisingOS runs on the S23 CPU. No SVE, SME or MOPS instructions in init, libc, libutils, libbinder, surfaceflinger, servicemanager, app_process64 or linker64.
- Unit tests: ImagesTest and PackageSetsTest updated for the trimmed image and set tables, with RisingOS checks for sizes, hashes, set files, return app and omitted modules.

### Added: build tools and the RisingOS image path
- scripts/make-overlays.sh: a RisingOS 9 table entry with the vold and service.incremental.so NUL-string offsets, the try_start offset, and the crashrecovery-aosp.apex hash.
- scripts/make-overlays.sh: ONEOS_CAMERA_NO_AUX_FILTER=1 skips the camera aux-id patch when the loop pattern is absent. ONEOS_GMS_NO_CHECK=1 skips the GmsCore payload check when the x86 extract.erofs cannot run.
- Faster overlay builds: the JVM runs with serial GC and C1-only JIT, set by JVM_FAST. Override with JVM_FAST empty to disable. This applies in make-overlays.sh, patch-built-jar.sh and patch-framework-camera.sh. Measured 4 s down to 1 s on a 5 MB jar decode.
- Execute bits on the patch helpers host-installd-table.sh, patch-framework-camera.sh, patch-built-jar.sh and patch-camera-native.sh.
- build.gradle.kts packs the risingos set from out/overlays_risingos_fast, with the omitted modules.

### Added: fixes and features on the guest side
- guest_start.sh turns off the RisingOS Wallpaper Picker after boot, because its PreviewActivity throws a null Dialog on Apply. The stock wallpaper picker is used.
- guest_start.sh turns off eight background apps after boot to free memory: Facebook, Telegram, Morphe YouTube, Google Turbo, Google Wellbeing, Google Files, Samsung media search and Samsung Lool.
- oneos_switch.sh sets the WLAN chip 0000:01:00.0 to power/control=on for the session, before the guest starts. This stops the runtime suspend and retry loop that stalled the modem and network.
- The thermal status pass-through GUEST_THERMAL_MAP now includes RisingOS, so the guest gets thermal data and the heat cap can work.

### Added: role-race patch in the permission payload
- AssistantRoleBehavior.grantAsUser in service-permission.jar, line 83: a null guard on VoiceInteractionManager, so the assistant-role grant no longer kills system_server when voiceinteraction is not yet published. Applied to the RisingOS permission payload, and the payload hash is updated in risingos.sha256. It is not in make-overlays.sh yet.

### Changed: kernel log and snapshot capture, One UI 5.1 and RisingOS
- oneos_kmsg.sh caps kmsg.log and snapshot.log at 32 MB, keeping the newest 16 MB. Each cap is logged to kmsg_status.log.
- return_to_oneui.sh stops the kernel log and snapshot watchers when the return starts. They used to keep writing after One UI was back, which filled storage.
- The kernel log fix needs a reprepare or app update to reach the phone, because the scripts are copied into the stage then.

### Changed: project text and version
- Version 2.2.3, versionCode 223. It was 0.2.2, versionCode 220.
- Download links: the app offers only the Google Drive file for One UI 5.1 and only the MediaFire file for RisingOS 9. The SourceForge and gofile mirrors are not offered for these two images.
- README and this changelog describe TouchBridge as an experimental project, with One UI 5.1 and RisingOS 9 as guests.
- New docs/risingos-image.md, next to docs/oneui51-image.md.

### Fixed
- The RisingOS package set no longer writes into the device partitions. Absolute symlinks in the extracted image are re-rooted inside the extraction, in the MysticGSI clone, tools/fs/ext4/extract.py.
- The e2fsdroid shim in tools/bin/Android/aarch64 lets mke2fs run from Termux, because the bundled mke2fs stops with SIGSYS there.
- The picker on the S23 showed one card, One UI 5.1, and looped. It now shows one card per image the profile offers, with the real count, starting on the selected system.
- Prepare refused S23 plus RisingOS with the message profile s-8550 does not run risingos9-gapps. The tables now include RisingOS.
- The setup screen showed the ColorOS poster for RisingOS. Host and guest artwork now map RisingOS.

### Changed, not yet tested on the phone: TrickyStore off in the RisingOS guest
- RisingOS services_patched.jar starts TrickyStoreService from AxSpoofManager.enableSpoofing(), which loads the keyboxes the guest imported. Both keyboxes are revoked, so every Play Integrity verdict fails, basic included. switcher/patches/guest_no_trickystore_start.py removes that one start call.
- DuckRkpManager.masterEnabled() defaults to on. It controls the keybox load at boot and DuckRkp automatic provisioning. switcher/patches/guest_no_duckrkp_master.py makes it return false.
- scripts/patch-risingos-trickystore.sh applies both to the RisingOS set only: services_patched.jar, through scripts/patch-built-jar.sh. It then updates that one line of app-android/packages/risingos.sha256. The rest of the set is not rebuilt. A reprepare is needed before it takes effect.

- The RisingOS set guards.txt and its pin now name the patched services_patched.jar. Without that, the preflight refused to start the guest ("services_patched.jar is missing or not the guarded build in guards.txt"). scripts/patch-risingos-trickystore.sh updates guards.txt too.

- RisingOS AOD: OneOSPixelDoze.apk is now in the RisingOS set, with its file list entry and pin. The AOD condition in guest_prepare.sh already passes on RisingOS because SystemUIGoogle.apk is present, so the APK was never staged before.
- RisingOS brightness: OneOSBrightnessRange.apk and OneOSBrightnessRange34.apk are built from switcher/overlays and added to the set with pins. guest_prepare.sh picks one by the panel brightness maximum.
- RisingOS lock screen, fingerprint and face: the guest-lock, fingerprint (guest_fp_own) and face (guest_face_own) patches apply to the RisingOS framework in the build. Built in, not yet tested on the phone: a reprepare and device test are needed. Tablet quick settings: OneOSTabletQs.apk is built from the RisingOS SystemUIGoogle.apk (both bools present, no overlayable resources) and added to the set. Not done: the SystemUI density patch (nothing_qs_density), so tablet-width tile sizing is unchanged. Built in, not yet tested on a phone.

### Investigated, no change
- DNS lookup failures in the wallpaper picker, EAI_NODATA, happen right after the restart, while the network is still coming up. The resolver initializes correctly. The Outgoing transactions must be FLAG_ONEWAY message is a benign Binder warning.
- The One UI 5.1 lmkd fix for re-entry LMK command 11 does not apply to RisingOS. Its services.jar has no re-entry flag, and its log has no invalid-packet lines. Its kills are normal lmkd reclaim under memory pressure.
- The Switching to ColorOS text comes from Android framework-res.apk, the Switching to 1 s template, with the name supplied at runtime. Not yet traced to its caller.

### Known issues
- RisingOS freezes and crashes. The freeze recorded in the logs follows wallpaper-picker crashes and a watchdog collision: /dev/watchdog was held by system_server, and persist.vendor.softdog was not set. Kernel-level confirmation is pending, since the kernel log is now captured.
- RisingOS always-on display, brightness range and tablet quick settings overlays are not built, so the guest boots without them.
- The RisingOS image is hosted on MediaFire, and One UI 5.1 on Google Drive.
- The Switching to ColorOS overlay text is not fixed yet.
- The thermal@1.0 HAL and vendor.samsung.hardware.media.converter HAL crash in the host, with SIGSEGV and SIGABRT. Not investigated yet.
- The permission payload patch is applied by hand, so an overlay rebuild will drop it until it is added to make-overlays.sh.
- The ril-daemon can exit with status 255 during a watchdog collision, taking telephony down.
- The repository unit tests still fail in places left from the trimmed fork, with removed profiles and images, and missing oneui51 test resources.
- The unit tests were not rerun after the download-link change in this build. Run them before a release.
- See the Known issues section of README.md for the One UI 5.1 issues, which still apply.

## 0.2.2

### Added
- Zygisk switch under Advanced > Risky. Off by default. Turning it on shows the red warning dialog with a five-second wait and lists the risks. The choice is sent to root with each launch; off means the root feature is not enabled for that session.
- Thirteenth launch argument (Zygisk) in the app and in the root script, validated as 0 or 1.

### Changed
- Forked Play services (Morphe) are removed from the guest on every prepare. The stock Play services from the One UI 5.1 image runs instead. Data folders are kept.
- Background app compile waits while available memory is under 1.5 GB, runs at nice 19 instead of 10, and uses two threads by default instead of three.
- README rewritten for this fork. Credits now name the fork creators, acknowledge AI use, and keep the upstream credits verbatim. The separate FORK.md was merged into this file and the README.

### Removed
- The Linux guest (Plasma Mobile) attempt. It was never released and was reverted: the project was restored from the backup made before that work, and its build output was kept.

### Known issues
- See the Known issues section of README.md.

## 0.2.1

- adb over USB stays connected in One UI 5.1. OneOS re-binds the USB controller during the session if it drops.
- Clear data and Clear cache in One UI 5.1 Settings now actually clear the app data and cache. Before, they did nothing. The clear stays inside One UI 5.1 and never touches One UI 9 copies.

## 0.2.0

- Face and fingerprint are One UI 5.1 own: both can be enrolled, changed and deleted in One UI 5.1 Settings. Each guest biometric is held under a throwaway secure user, separate from One UI 9.
- Face isolation added on top of the 0.1 fingerprint isolation.

## 0.1.10

- When a request to the Knox integrity service failed on its way to One UI 9, One UI 5.1 stopped and dropped back to One UI 9. It now gets an error back and keeps running.
- OneOS no longer offers Update after every session.

## 0.1.9

- One UI 5.1 runs 32-bit (armeabi-v7a, armeabi) apps again, with its own 32-bit app process.

## 0.1.8

- App updates no longer leave old copies behind; old copies are removed at the next switch.

## 0.1.7

- One UI 5.1 no longer stops and drops back to One UI 9 on its own. The Knox security services are started at the switch and kept running for the session.

## 0.1.6

- Memory management: One UI 5.1 apps now get the priorities Android uses to close background apps when RAM runs low. Before this, RAM could fill completely and the phone could crash and reboot. Updating is strongly recommended.

## 0.1.5

- NFC is on in One UI 5.1, and tags and cards are read and passed to apps. The NFC stack no longer hangs at start-up on One UI 9 NFC firmware.
- A return no longer ends in a reboot when Samsung app freezer had paused apps.

## 0.1.4

- Battery usage in Device care works, using One UI 5.1 Device Health Manager.
- A return no longer ends in a reboot when an app such as Gallery still holds session files.
- Wi-Fi Calling covers the interfaces the modem recreates during a session.

## 0.1.3

- Samsung Pass and Samsung lazy services: 16 system services that One UI 5.1 starts on first use now start in the session.
- Wi-Fi Calling after a SIM swap comes back in seconds instead of about two and a half minutes. Duplicate address detection is off on the mobile data interfaces for the session.

## Earlier (initial fork)

- One UI 5.1 (Android 13, SDK 33) can start as a guest on One UI 9 (Android 17, SDK 37). Binder interfaces renumbered between the two are translated, and Android 13 APEX modules, binder libraries and patched framework jars are supplied (the oneui51 package set).
- Camera on One UI 9 camera service, including document scanning, the scene optimizer and Bixby Vision, using One UI 5.1 camera AI models (docs/oneui51-camera).
- Mobile data, calls over Wi-Fi, eSIM handling and carrier settings set up for an Android 13 guest.
- Quieter logging at One UI own levels during a session.
- Settings opens the first time, instead of closing on its first launch after boot.
- Only One UI 5.1 on the Galaxy S23: the other systems, phones and OEM patch code were removed, along with update checks against upstream releases.
