# Project TouchBridge (OneOS 5.1)

**Run One UI 5.1 next to One UI 9 on the Galaxy S23, and switch between them without flashing anything.**

This is a fork of **[OneOS](https://github.com/fahadalijaved/OneOS) by
[fahadalijaved](https://github.com/fahadalijaved)** and its contributors. Nearly all of the work here is
theirs: the app, the container switch, the guards that keep One UI's data safe, and the return to One UI.
This fork adds one thing: it makes the Galaxy S23's own **One UI 5.1 (Android 13)** start as a guest on the
S23's **One UI 9 (Android 17)**. If you want any of the other systems OneOS supports (ColorOS, Pixel,
HyperOS, Nothing OS, OxygenOS and more), or another phone, use
[upstream OneOS](https://github.com/fahadalijaved/OneOS), not this fork.

One UI 9 stays installed. One UI 5.1 lives in a folder on the phone and starts on One UI 9's kernel as a
container with its own zygote and system_server. You switch from the OneOS app and come back from inside One UI 5.1 (see Getting started).

> [!NOTE]
> **This fork is fairly stable.** It may crash sometimes if you push it, but in the developer's own testing
> it has never crashed, and no data has been lost. Running Android 13 on Android 17 services is still outside
> what Samsung intended, so back up your accounts and data first, and do not switch with a screen lock set:
> there is still a chance of a problem. Nothing here is supported by Samsung or Google, or by the upstream
> OneOS team: please report problems with this fork here, not upstream.

## Requirements

| | |
| --- | --- |
| Phone | Galaxy S23, **SM-S911B**, **SM-S911U** or **SM-S911U1** (Snapdragon 8 Gen 2, `dm1q`). Other models are refused. |
| Software | **One UI 9** (Android 17): S911BXXUAGZIF, or S911U1UEU8GZIF (its binder tables match; not boot-tested yet) |
| Root | KernelSU (tested). Magisk and APatch are detected but untested. |
| Space | About 15 GB free: the 4.7 GB download, the 9.6 GB unpacked image, plus room for One UI 5.1's data |
| Battery and heat | At least 30 % charged and under 42 °C |

## Getting started

**Before anything else:**

1. **Back up your accounts and data** (Samsung Cloud, Google, Smart Switch, photos).
2. Make sure your S23 is running OneUI 9 (S911BXXUAGZIF). This port was **only** tested on this version. If you have updated to S911BXXSAGZK4 (November 2026 patch), you will need to downgrade to S911BXXUAGZIF using Odin.
3. **Remove your screen lock** (Settings › Lock screen › Screen lock type › **None** or **Swipe**). OneOS will
   not switch while a lock is set, and we recommend not switching with one set even when it does.
4. **Root** the phone using DFRoot and keep it charged and cool.

**Then:**

1. **Download the app**: `OneOS-5.1-0.2.2.apk` from the
   [0.2.2 release](https://github.com/ysyhass/Project-TouchBridge/releases/tag/v0.2.2). Install it on **One UI 9** (not
   from inside One UI 5.1) and allow it in your root manager. The One UI 5.1 files the app needs are
   built into the APK, so it downloads nothing else.
2. **Get the One UI 5.1 image**: `OneOS_OneUI5.1_S23_S911BXXS3AWIF.img.gz` (4.7 GB).
   - Download: [Google Drive](https://drive.google.com/file/d/14iTH93LWC5YRMcoGWxLfblBffUIYL1GR/view?usp=sharing)
   - Or build it yourself from Samsung's `S911BXXS3AWIF` firmware: see
     [docs/oneui51-image.md](docs/oneui51-image.md).

   The app checks the file's size and SHA-256, so only this exact build is accepted:

   ```
   ad17a65fa59a3c30b54ff41570aec422e375c94587c97f25210a915c205fc8bd  OneOS_OneUI5.1_S23_S911BXXS3AWIF.img.gz
   ```
3. In OneOS tap **I have the file**, pick the image, then **Set up**. Setup takes about 15 minutes: keep
   OneOS open and the phone plugged in. One UI 9 keeps working meanwhile.
4. Tap **Switch**. The first boot of One UI 5.1 takes a few minutes and runs its setup wizard.
5. To come back, tap **Back to One UI** in One UI 5.1, or hold **Volume Up + Volume Down** for 3 seconds.
   Stuck on the logo? Hold **Power + Volume Down** to restart into One UI 9.

**Setting up biometrics:** OneOS 5.1 contains support for all types of biometric unlock (Password, Pattern, PIN, Fingerprint, Face) in One UI 5.1. Set them up normally how you would on any other Samsung device.

**Updating the app:** install the new APK from One UI 9, open OneOS and tap **Update** so the session
files on the phone are refreshed. Your One UI 5.1 apps and data are kept.

**Removing it:** in OneOS open **Advanced › Remove OneOS data**. It deletes One UI 5.1 and everything in it
(apps, accounts, files) and the session logs; One UI 9 and its data are not touched. Then uninstall the app.
One UI 5.1's fingerprints and face are held by the phone's secure hardware, not in One UI 5.1's data, so
**Remove OneOS data** does not delete them — delete them in One UI 5.1's Settings first if you want them gone.

## Known issues

- **com.android.phone asks you to restart, and calls and messages stop working.** The phone app (com.android.phone) can show a message saying you have to restart the phone. The only workaround so far is disabling com.android.phone, and with it disabled, calling and messaging do not work either.
- **Tap-to-pay does not work.** Samsung Pay (Samsung Wallet) and Google Wallet payments are unavailable in
  One UI 5.1. NFC itself works, but payments run through the phone's secure payment chip, which One UI 9
  controls and which One UI 5.1 is kept away from so that payments keep working in One UI 9. A solution will
  be looked for, but it cannot be promised, given how OneOS runs One UI 5.1 on top of One UI 9.
- **Apps installed before 0.1.9 are not set up for 32-bit apps yet.** A 32-bit app that shows a web page
  inside it (Android System WebView) can crash. Update **Android System WebView** from the Play Store (or
  reinstall the app concerned) and it is set up from then on.
- **Chrome:** on SM-S911U and SM-S911U1 the preinstalled Chrome opens normally. The SM-S911B has not been tested yet.
- **Missing apps:** Clock, Calculator, Samsung Notes, Voice Recorder, Samsung Internet and Samsung Email
  are not in the image. Install them from the Galaxy Store.
- **Some apps behave strangely:** I am yet to investigate this further, but apps such as Google Drive do not open correctly. Similarly, TIDAL does not let you sign in and states 'You have been blocked'.
- **Samsung Pass needs updating** from the Galaxy Store before you set it up. The version in the image fails
  at the account sign-in step with error 163.
- **MMS pictures you send** can show as blank on your side; the recipient still gets them.
- **eSIMs cannot be managed inside One UI 5.1.** An eSIM set up in One UI 9 still works for mobile data in
  One UI 5.1 and can be chosen as the data SIM, but the SIM manager's eSIMs section stays empty — One UI 5.1
  cannot list, add, switch or delete eSIM profiles. Add and manage eSIMs from One UI 9; One UI 5.1 then uses
  any enabled profile automatically. Data-only eSIMs also show no phone number, which is normal. (The phone
  has no eSIM HAL; Samsung drives the eSIM through the modem, and One UI 5.1's eSIM manager cannot reach it
  across One UI 9.)

- **Test device only: Morphe apps are installed on the developer test phone.** The guest still runs the Morphe Play services copy, because the test phone has Morphe installed as host apps (app.morphe.android.gms, app.morphe.manager, app.morphe.android.youtube). This is a problem of that test device, not of OneOS itself: OneOS removes the guest-side copies. Uninstalling Morphe from the test phone fixes it. OneOS does not uninstall host apps.
- **The Zygisk switch is on but does not work.** The zygisk_file SELinux label is not defined in the policy, so Zygisk cannot create its files. Shizuku then cannot get root and falls back to the ADB path.
- **Shizuku loses its package during a session.** The package manager reports moe.shizuku.privileged.api as unknown and destroys its data. Reinstall Shizuku after the Zygisk policy issue is fixed.
- **Uninstalling system apps such as Messages or Meet fails.** The installer blocks the delete calls on purpose, because a wrong change there could stop system_server. Not changed yet.
- **Google account verification and adding a second account are not tested** on the current build. Earlier logs show Play services failing device ID attestation (CANNOT_ATTEST_IDS).
- **Play Integrity reaches only the basic level**, because device ID attestation fails.
- **The first boot after a fresh setup can hang** on the permission controller. RoleService waits about five minutes for a PermissionController that is not ready yet, and the boot can auto-return to One UI 9. Switching again to One UI 5.1 then boots normally. The existing fix for missing app data runs after boot, which is too late.
- **Systems can feel slow.** Low-memory kills show memory pressure. The cause is not fully confirmed.
- **TikTok can still lag.** A background compile change is in, but the lag has not been confirmed fixed.
- **An in-place return can fail** and fall back to a reboot into One UI 9 when the One UI 5.1 system_server stops.
- **Other log issues:** mobile data routes drop, lmkd does not log some low-memory kill events, the watchdog feeder conflicts with system_server, there is a boot-time ANR in PermissionPolicyService, and a root process holds wakelocks without attribution.
- **Zygisk strings** have no Russian translation yet.
- **The repository holds local files that should not be committed:** local.properties, a .bak file, a Python cache file, tools/apktool.jar and the mysticgsi folder.

## What changed

Each version is listed in [changelog.md](changelog.md). The current version is 0.2.2.

This fork keeps only the One UI 5.1 system (app-android/packages/oneui51) and the Galaxy S23. The removed system sets are not part of this fork; upstream OneOS 0.5.56 still has them. The host app id is com.fahadali.oneos.touchbridge; the guest app id is com.fahadali.oneos.guest.

Which phones and guest systems are supported is in [docs/compatibility.md](docs/compatibility.md).

## How it works

1. `docs/oneui51-image.md`: the S23's One UI 5.1 firmware is turned into a OneOS system image (system,
   system_ext and product merged into one ext4 image).
2. The app checks the phone and the image (size and SHA-256), then, as root, stages the image and the
   `oneui51` package set in `/data/local/tmp/oneos`.
3. `switcher/assets/oneos_switch.sh` stops One UI 9's zygote and system_server (the kernel, vendor services
   and radio keep running), and `guest_prepare.sh` / `guest_start.sh` start One UI 5.1's framework in a
   mount namespace whose `/system` is the image and whose `/data` is the stage.
4. Guards keep One UI 5.1 away from One UI 9's data and keys, and a check stops the session if setup ever
   mounts over One UI 9's own partitions.
5. `return_to_oneui.sh` stops the guest, undoes every mount and property the session added, and gives the
   phone back to One UI 9.

## Building from source

```sh
git clone https://github.com/ysyhass/Project-TouchBridge.git
cd Project-TouchBridge/app-android
./gradlew test
./gradlew :app:assembleFullRelease -Poneos.packSets=true
```

Requirements: JDK 21, the Android SDK with platform `android-37`. The full app also packs the `oneui51`
package set from `out/oneui51-s911b/`, which is not in this repository because it holds Samsung's code. Every
file must match `app-android/packages/oneui51.sha256`, so the set has to come from the same `S911BXXS3AWIF`
firmware. Release builds are signed with a key from `~/.oneos-release/keystore.properties`; debug builds
use your machine's debug key. More in [app-android/README.md](app-android/README.md).

## Where the files come from

This repository holds no system images or firmware. The One UI 5.1 image is made from Samsung's own
`S911BXXS3AWIF` firmware, outside this repository. The release APK carries the `oneui51` package set
(files taken and patched from that same firmware), so the app can run without downloading anything.

## License

Apache License 2.0, as upstream OneOS: see [LICENSE](LICENSE). Parts come from other projects and keep their
own terms: see [NOTICE](NOTICE) and [CREDITS.md](CREDITS.md).

## Credits

### This fork

- **Fork creators:** Claude Haiku 5.5 (an AI model made by Anthropic) and Fijlowww (@fijlowwwreal on TikTok).
- **AI use:** most of the code and documentation changes in this fork were written by Claude Haiku 5.5, working in conversation with Fijlowww. Fijlowww chose the goals, tested builds on a Galaxy S23, supplied the logs and made the decisions. Not every change has been verified on a phone yet; see Known issues.

### Original OneOS (upstream 0.5.56)

The original project is OneOS by fahadalijaved and contributors. Its credits, copied verbatim from upstream 0.5.56:


- **[OneLineage](https://github.com/WeWaffles/OneLineage)** by **WeWaffles**:
  the container hot-switch OneOS is built on. OneOS's session scripts started
  from OneLineage's, and WeWaffles gave permission to publish this work on top
  of it, with credit here and in the app.
- **[MysticGSI](https://github.com/MysticGSI/mysticgsi)** (The MysticGSI
  Authors, Apache-2.0): builds the guest images OneOS runs (not part of this
  repository). MysticGSI includes TrebleDroid work by Pierre-Hugues Husson
  (phh) and contributors.
- **[Project Infinity-X](https://github.com/ProjectInfinity-X)** and its Find X9
  Ultra build ([X9UInfinityX](https://github.com/X9UInfinityX)): the Infinity-X
  system OneOS runs from 0.4.27, unchanged, with OneOS's own framework patches.
- **[OneUIProject](https://github.com/OneUIProject)**: SESL, oneui-design and
  oneui-icons (MIT) give the app its One UI look.
- **[Josh Skinner (@thatjoshguy67)](https://github.com/thatjoshguy67)**: Galaxy
  Z Fold8 support ([pull request #1](https://github.com/fahadalijaved/OneOS/pull/1)):
  the Fold8's Find N6 ColorOS set, its cover display, Quick Settings, AOD, widgets,
  Pocket Studio and Google fixes, and Samsung's hinge sensor for half-folded
  postures and the open/close animations in ColorOS and Pixel, which the Z Fold8
  Ultra uses too. Also provided base style for OneOS website.
- **[@vdcoolok](https://github.com/vdcoolok)**: the screen lock kept inside the guest
  ([pull request #152](https://github.com/fahadalijaved/OneOS/pull/152)), which the guest's own
  PIN, pattern or password of 0.4.95 follows, and its enrolment handle (0.5.17); fingerprint and
  face unlock with One UI's own enrolments: the guest reaching the phone's fingerprint sensor and
  One UI's enrolment lists carried into the guest (0.5.17, Nothing OS first); and earlier the
  guest SMS fixes (#58), faster starts and returns (#107) and live wallpapers kept (#133).
- **[@Sa12008s](https://github.com/Sa12008s)**: ColorOS's stable display size on QHD Galaxies left at
  FHD+ (0.5.35), found, fixed and tested on the phone.
- **[@syedarhamraza](https://github.com/syedarhamraza)**: Wireless debugging inside a system accepting
  devices paired there ([pull request #298](https://github.com/fahadalijaved/OneOS/pull/298)).
- **[@bidaighrissi1-stack](https://github.com/bidaighrissi1-stack)**: the Galaxy M36 5G profile
  ([pull request #327](https://github.com/fahadalijaved/OneOS/pull/327)).
- **[@Energobro](https://github.com/Energobro)**: Galaxy S24 FE (Exynos) and ColorOS fixes: screen
  recording, rounded corners and the camera cutout, audio with an EQ screen, camera, proximity, charging and
  fingerprint ([pull request #355](https://github.com/fahadalijaved/OneOS/pull/355), 0.5.37).
- **[@ankaserdev](https://github.com/ankaserdev)**: Bluetooth audio on the Galaxy S24 Ultra with the Pixel,
  PixelOS, LineageOS and Infinity-X systems ([pull request #358](https://github.com/fahadalijaved/OneOS/pull/358), 0.5.38).
- **[@jinkun1998](https://github.com/jinkun1998)**: Galaxy Z Fold4 support with OxygenOS 16 and the dual-panel
  backlight bridge ([pull request #361](https://github.com/fahadalijaved/OneOS/pull/361), 0.5.38).
- **[@crisazas](https://github.com/crisazas)**: the return keys no longer keep a core busy after a keyboard
  cover is detached ([pull request #362](https://github.com/fahadalijaved/OneOS/pull/362), 0.5.38).
- **[@asarr22](https://github.com/asarr22)**: Galaxy Tab S9 FE support with One UI 9.5
  ([pull request #371](https://github.com/fahadalijaved/OneOS/pull/371)).
- **[ducttape33](https://github.com/ducttape33)** and **[kett1m](https://github.com/kett1m)**:
  [backdownload](https://github.com/kett1m/backdownload) (GPL-3.0), which keeps Samsung's Download
  Mode reachable with a screen lock set and returns there when a switch fails.
- **[fouadd](https://github.com/fouadd123)**: the OneOS website
  ([pull request #237](https://github.com/fahadalijaved/OneOS/pull/237)).
- smali/dexlib2, AndroidX, Kotlin, Guava, ZXing and others: the full list with
  licenses is in [CREDITS.md](CREDITS.md).

Not affiliated with Samsung, Google, OPPO, OnePlus, Project Infinity-X or the LineageOS project.
Galaxy and One UI are trademarks of Samsung Electronics; Android and Pixel of Google LLC; ColorOS of
OPPO; LineageOS of LineageOS LLC.

### Also credited in this fork

- **[OneOS](https://github.com/fahadalijaved/OneOS)** by **[fahadalijaved](https://github.com/fahadalijaved)**:
  the project this fork is built on, and almost all of the code in it.
- OneOS's contributors, whose work is in this fork too:
  [Josh Skinner (@thatjoshguy67)](https://github.com/thatjoshguy67),
  [@vdcoolok](https://github.com/vdcoolok),
  [@fouadd123](https://github.com/fouadd123),
  [@Sa12008s](https://github.com/Sa12008s),
  [@syedarhamraza](https://github.com/syedarhamraza),
  [@bidaighrissi1-stack](https://github.com/bidaighrissi1-stack),
  [@Energobro](https://github.com/Energobro),
  [@ankaserdev](https://github.com/ankaserdev),
  [@jinkun1998](https://github.com/jinkun1998),
  [@crisazas](https://github.com/crisazas),
  [@asarr22](https://github.com/asarr22), and others. See upstream's README for who did what.
- **[OneLineage](https://github.com/WeWaffles/OneLineage)** by **WeWaffles**: the container hot-switch OneOS
  started from.
- **[MysticGSI](https://github.com/MysticGSI/mysticgsi)**: the image layout OneOS uses.
- **[OneUIProject](https://github.com/OneUIProject)**: SESL, oneui-design and oneui-icons give the app its One
  UI look.
- **[ducttape33](https://github.com/ducttape33)** and **[kett1m](https://github.com/kett1m)**:
  [backdownload](https://github.com/kett1m/backdownload).
- The full list with licenses is in [CREDITS.md](CREDITS.md).
- One UI 5.1 port: **[OllieFallon2](https://github.com/OllieFallon2)**.

Not affiliated with Samsung, Google or the upstream OneOS team. Galaxy and One UI are trademarks of Samsung
Electronics; Android of Google LLC.
