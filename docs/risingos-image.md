# RisingOS 9 guest image

This page explains how the RisingOS 9 guest (RisingOS 9.0 GAPPS, Android 17, SDK 37) is made for OneOS
TouchBridge, from the RisingOS GSI to the packaged image, the pinned package set and the app build. It is the
RisingOS counterpart of [oneui51-image.md](oneui51-image.md).

TouchBridge is experimental. RisingOS is boot-tested on the Galaxy S23, with the known issues listed at the end.

## Devices

- Galaxy S23 SM-S911B, SM-S911U or SM-S911U1 (Snapdragon 8 Gen 2, board dm1q).
- The host must be One UI 9 (Android 17, SDK 37), the same as for the One UI 5.1 guest.
- The S23 CPU has no SVE, SME or MOPS instructions. The RisingOS init, libc, libutils, libbinder, surfaceflinger,
  servicemanager, app_process64 and linker64 binaries were checked and contain none of them.

## The image

| Item | Value |
| --- | --- |
| Name | RisingOS 9.0 GAPPS, Android 17, SDK 37 |
| Source | RisingOS 9.0 GSI, treble arm64 A/B GAPPS, build 20261207 |
| Build ID | CP2A.260605.016, security patch 2026-11-01 |
| Packaged file | OneOS_RisingOS9_GAPPS.img.gz |
| Packaged size | 2279643955 bytes |
| Packaged SHA-256 | 45e71ab89b0abe73429f681105ee947c032e0c3d28adb9477c1cf5f7fedd9c75 |
| Raw image size | 4778414080 bytes |
| Raw image SHA-256 | 8d2adaebfce033bb2741bbf6472835316d594d3b18aa782b37008de60ad7498d |
| Image entry | risingos9-gapps, family RISINGOS |
| Google services | On. The GmsCore payload from the image is presented. |

The app checks the packaged size and SHA-256, so only this exact build is accepted.

The image is hosted on [MediaFire](https://www.mediafire.com/file/xs2knwf66e4xfpf/OneOS_RisingOS9_GAPPS.img.gz/file). You can also build it from the RisingOS GSI as described below.

## Making the image

1. Put the RisingOS GSI in the MysticGSI systems folder, as RisingOS-9.0-GSI_treble_arm64-ab-GAPPS-20261207.img.
2. MysticGSI only recognises a single partition image named system.img, so copy the GSI to system.img in
   the same folder, then build it:

   python3 cli.py build risingos9-s23 systems/system.img

3. Two fixes in the MysticGSI clone make this work on a phone. The extractor re-roots absolute symlinks inside the
   extracted tree (tools/fs/ext4/extract.py), so patches do not write into the device own read-only partitions.
   And the Termux build needs an e2fsdroid shim (tools/bin/Android/aarch64), because the bundled mke2fs stops with
   SIGSYS in Termux. Both are in the 2.2.3 changelog.
4. The build output is a raw ext4 image. Rename it to OneOS_RisingOS9_GAPPS.img and compress it with gzip.
5. Build the overlay set from the raw image with scripts/make-overlays.sh. The RisingOS vold and
   service.incremental.so offsets and the crashrecovery-aosp.apex hash are pinned in that script. Two opt-outs are
   needed on the phone:

   ONEOS_CAMERA_NO_AUX_FILTER=1 skips the camera aux-id patch, whose loop pattern is absent in this build.
   ONEOS_GMS_NO_CHECK=1 skips the GmsCore payload check, because the x86 extract.erofs cannot run on aarch64.

   The overlays go to out/overlays_risingos_fast, and the JVM runs with the faster flags set by JVM_FAST.
6. Run the TrickyStore and DuckRkp patch on the set, after make-overlays.sh (a rebuild drops it otherwise):

   env ANDROID_HOME=SDK_SHIM APKTOOL=APKTOOL_JAR sh scripts/patch-risingos-trickystore.sh out/overlays_risingos_fast

   It patches only services_patched.jar, through scripts/patch-built-jar.sh, then updates guards.txt and the pins for both files. It takes several minutes, so on the phone start it with setsid -f and poll.
7. Build the overlays that make-overlays.sh does not produce for this set. Each is a static overlay with no code:
   - OneOSPixelDoze.apk: scripts/build-pixel-doze-rro.sh with ANDROID_HOME set to the SDK shim, into out/overlays_risingos_fast.
   - OneOSBrightnessRange.apk and OneOSBrightnessRange34.apk: from switcher/overlays/samsung_brightness_range and switcher/overlays/samsung_brightness_range_34. Build each with aapt2 compile and link, zipalign, and apksigner. No script does this yet.
   - OneOSTabletQs.apk: from switcher/overlays/nothing_tablet_qs, the same way. First check that the RisingOS SystemUIGoogle.apk has the bools config_use_split_notification_shade and config_use_large_screen_shade_header and declares no overlayable resources. Both were true for this build.
8. Add OneOSGuest.apk to the overlay folder. For the 2.2.3 test build this is the debug-signed guest app, the same as
   for One UI 5.1. It bypasses the release-signature check, so use it on a test phone only.
9. Write the SHA-256 of every changed file to app-android/packages/risingos.sha256. Changed files for this build are services_patched.jar, guards.txt and the new overlays. guards.txt must be recomputed after any edit to it. The set is 40 files.

## The package set (risingos)

- The set ID is risingos, and it carries 40 files: the guard jars and vold, the service.incremental patch, the
  libcamera and libbootanimation patches, the telephony patch, the OneOS guard and injection files, the return and
  Pixel overlays, the AOD overlay (OneOSPixelDoze), the brightness range overlays (OneOSBrightnessRange and OneOSBrightnessRange34), the tablet QS overlay (OneOSTabletQs), 21 APEX payloads (the 15 common ones, plus bt, nfcservices, telephonycore, conscrypt, profiling and gmssystem), and the guest app.
- Tethering and cellbroadcast are omitted, as for LineageOS.
- The permission payload has a hand patch (a null guard in AssistantRoleBehavior.grantAsUser, in
  service-permission.jar). It is applied to the payload and pinned, but not yet in make-overlays.sh, so a
  rebuild of the overlays drops it until it is added there.
- Not built, so the guest boots without them: ims-ext-common and the Samsung Camera tars.
- Built in, not yet tested on a phone: the lock screen (guest_local_lock), fingerprint (guest_fp_own) and face (guest_face_own) patches apply to this framework in the build.
- TrickyStore and DuckRkp are turned off in services_patched.jar by step 6 above. That is not in make-overlays.sh yet.

## Known issues

- The guest freezes and crashes. The logs show wallpaper-picker crashes, then a watchdog collision: /dev/watchdog was
  held by system_server, and persist.vendor.softdog was not set. The kernel log is now captured for the next freeze,
  so the exact trigger is still to be confirmed.
- The RisingOS Wallpaper Picker is turned off after boot, because its PreviewActivity throws a null Dialog on Apply.
- Eight background apps are turned off after boot to free memory. The launcher and Settings were being killed
  under memory pressure.
- The thermal HAL and the Samsung media converter HAL crash in the host. Not investigated yet.
- The Switching to ColorOS overlay text is Android framework text, filled in at runtime. Not traced yet.
- Integrity fails in every check (basic, device and strong) on the last tested build. TrickyStore is turned off in the current build, but that is not tested on a phone yet. The keyboxes it loaded are revoked. Logs are needed after the next setup.
- Lock screen, fingerprint and face are built in but not yet tested on a phone.
- The app defaults picker (Settings, Default apps) does not work. No logs yet.
- Always-on display works on the phone. Both brightness range overlays are included, but not yet measured.
- The tablet QS overlay is included. The density patch (nothing_qs_density) is not, so tile sizing on tablet-width screens is unchanged.
- The download is a single large file on MediaFire. Check the SHA-256 after downloading.

## Credits

RisingOS is the project of the RisingOS team. MysticGSI builds the image, and the AOSP code in the GSI belongs to Google and the AOSP contributors. TouchBridge adds the OneOS guest support on top, as for the One UI 5.1 guest.
