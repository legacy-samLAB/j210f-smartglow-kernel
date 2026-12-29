# Smart Glow for Samsung Galaxy J2 2016 (`SM-J210F`)

Enables the rear **Smart Glow (AN30259A)** LED ring on the **SM-J210F (`j2xlte`)** running LineageOS 16.0.

## What's Included

- Kernel module for the Smart Glow LED ring
- Background bridge and boot setup (works with SELinux Enforcing)
- Companion app with Quick Settings tiles
- `addon.d` backup script to survive ROM updates

## Installation

1. Download the latest `SmartGlow-j2xlte-LOS16.zip` from **Releases**.
2. Boot into TWRP recovery.
3. Flash the ZIP.
4. Reboot to system and open the **Smart Glow** app.

## Credits & Sources

- **anemia004** — Smart Glow kernel module port & build, SELinux-safe bridge, `init` boot setup, `addon.d` script, TWRP flashable installer, and companion app with Quick Settings tiles.
- **[kebabenjoyer62](https://xdaforums.com/m/kebabenjoyer62.13520055/)** — Original `j3xlte` LineageOS 16.0 kernel base that made porting and running this on `j2xlte` possible.
- **[kangenterprises](https://git.pawlick.ing/kangenterprises)** — Source reference.
- **[naimrlet/android_kernel_samsung_j2xlte](https://github.com/naimrlet/android_kernel_samsung_j2xlte)** — `j2xlte` kernel source reference.

## License

Licensed under the **GNU General Public License v3.0** — see [LICENSE](LICENSE).
