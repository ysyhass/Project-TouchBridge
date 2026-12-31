# Changelog

All notable changes to this fork, Project TouchBridge, are listed here. The upstream baseline is OneOS 0.5.56, available at https://github.com/fahadalijaved/OneOS. Versions are this fork own version numbers; release dates are not recorded.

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
