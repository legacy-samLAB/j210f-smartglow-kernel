# Smart Glow Suite for SM-J210F (`j2xlte` / LineageOS 16.0)

Kernel module (`leds-an30259a-smartglow.ko`), SELinux-safe loopback bridge, `init` service, and companion Android app + Quick Settings tiles to bring the **Samsung Galaxy J2 2016 (`SM-J210F`)** rear **Smart Glow (AN30259A)** LED ring back to life on LineageOS 16.0.

## What's Included

| File Installed | Purpose |
|---|---|
| `/system/lib/modules/leds-an30259a-smartglow.ko` | AN30259A Smart Glow LED kernel driver |
| `/system/bin/smartglow-bridge` | Localhost TCP command validator & property bridge (`127.0.0.1:41937`) |
| `/system/etc/init/init.smartglow.rc` | Loads the `.ko` module on boot and bridges `u:r:shell:s0` → `init` sysfs writes |
| `/system/addon.d/90-smartglow.sh` | Preserves Smart Glow across dirty ROM updates |
| `/system/app/SmartGlow/SmartGlow.apk` | Control app & Quick Settings tiles (`com.anemia.smartglow`) |

## How the SELinux-Safe Bridge Works

On Enforcing LineageOS 16.0 builds, `init` blocks direct `init → su` transitions and `execute_no_trans` on `/system/bin/toybox`. To work cleanly without modifying `boot.img`:

1. `init.smartglow.rc` launches `/system/bin/smartglow-bridge` via `/system/bin/sh` under `u:r:shell:s0` listening on `127.0.0.1:41937`.
2. Incoming commands (`PING`, `0`, or LED color/timing frames) are validated and forwarded via `setprop debug.smartglow.cmd` + `debug.smartglow.trigger=1`.
3. `init` (`u:r:init:s0`) handles `on property:debug.smartglow.trigger=1` and writes directly to `/sys/class/leds/smartglow/animate`.

## Installation (TWRP)

1. Download the latest `SmartGlow-j2xlte-LOS16.zip` from **Releases**.
2. Push the ZIP to your device and reboot to TWRP:
   ```cmd
   adb push SmartGlow-j2xlte-LOS16.zip /sdcard/Download/
   adb reboot recovery
   ```
3. Flash `Download/SmartGlow-j2xlte-LOS16.zip` in TWRP.
   - Verify TWRP prints `- Verified all 5 files in /system.`
4. Reboot to system.

## Verification

After booting past the lock screen (~10 seconds), run:

```cmd
adb shell "getprop init.svc.smartglow_bridge; echo PING | toybox nc 127.0.0.1 41937"
```

Expected output:

```text
running
PONG OK
```

To test the ring directly (red blink):

```cmd
adb shell "echo '1 FF0000 500 500' | toybox nc 127.0.0.1 41937"
```

To turn it off:

```cmd
adb shell "echo 0 | toybox nc 127.0.0.1 41937"
```

## Credits

- **[kebabenjoyer62](https://xdaforums.com/m/kebabenjoyer62.13520055/)** — Original `j3xlte` LineageOS 16.0 port that powers the ROM base for this module.
- **anemia004** — AN30259A kernel module packaging, SELinux-safe bridge, TWRP installer, and Smart Glow companion app.

## License

This project is licensed under the **GNU General Public License v3.0** — see [LICENSE](LICENSE) for details.
