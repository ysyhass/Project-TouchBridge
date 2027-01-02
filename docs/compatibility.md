# Compatibility

Project TouchBridge runs one guest system on one phone family. The per-version device history of upstream OneOS was removed from this fork.

## Host phones

Only the Samsung Galaxy S23 is accepted. Other models are refused by the app.

| Model | Chip | Host firmware | Status |
| --- | --- | --- | --- |
| Galaxy S23, SM-S911B | Snapdragon 8 Gen 2 (dm1q) | S911BXXUAGZIF (One UI 9) | Listed. Binder tables match. Not boot-tested by this project. |
| Galaxy S23, SM-S911U | Snapdragon 8 Gen 2 (dm1q) | One UI 9 (Android 17) | Listed. Not boot-tested by this project. |
| Galaxy S23, SM-S911U1 | Snapdragon 8 Gen 2 (dm1q) | S911U1UEU8GZIF (One UI 9) | Developer test phone. Used for the boots in the 0.2.x logs. |

## Guest systems

| Guest | Android | Source | Status |
| --- | --- | --- | --- |
| One UI 5.1 | 13 (SDK 33) | Samsung S911BXXS3AWIF firmware, built into the guest image | Experimental (0.2.2) |
| RisingOS 9 GAPPS | 17 (SDK 37) | RisingOS 9.0 GSI, build 20261207, built with MysticGSI | Experimental. Boot-tested on the Galaxy S23. Lock screen, fingerprint, face, and tablet QS are built in but not yet device-tested. |

## Limits

- Root: KernelSU is tested. Magisk and APatch are detected but untested.
- Free space: about 15 GB.
- Battery and heat: at least 30 percent charged, under 42 degrees Celsius.
- Known issues for this guest are listed in the README.
