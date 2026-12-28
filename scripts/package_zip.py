import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
KO_PATH = ROOT / "prebuilt" / "leds-an30259a-smartglow.ko"
APK_PATH = ROOT / "prebuilt" / "SmartGlow.apk"
DIST = ROOT / "dist"
OUT_ZIP = DIST / "SmartGlow-j2xlte-LOS16.zip"

UPDATE_BINARY = """#!/sbin/sh
OUTFD=$2
ZIPFILE=$3

ui_print() {
    echo "ui_print $1" > /proc/self/fd/$OUTFD
    echo "ui_print" > /proc/self/fd/$OUTFD
}

abort() {
    ui_print "! ERROR: $1"
    exit 1
}

ui_print "***************************************"
ui_print " Smart Glow Suite - SM-J210F (LOS 16)  "
ui_print "***************************************"

ui_print "- Mounting /system..."
mount /system 2>/dev/null || mount -t ext4 -o rw /dev/block/mmcblk0p25 /system 2>/dev/null
mount -o remount,rw /system 2>/dev/null
[ -d /system/bin ] || abort "/system is not mounted"
touch /system/.sg_write_test 2>/dev/null || abort "/system is read-only"
rm -f /system/.sg_write_test

TMPDIR=/tmp/smartglow_install
rm -rf "$TMPDIR" && mkdir -p "$TMPDIR"

ui_print "- Extracting package..."
unzip -o "$ZIPFILE" -d "$TMPDIR" >/dev/null 2>&1 || abort "unzip failed"
[ -f "$TMPDIR/system/app/SmartGlow/SmartGlow.apk" ] || abort "SmartGlow.apk missing after extract"
[ -f "$TMPDIR/system/bin/smartglow-bridge" ] || abort "smartglow-bridge missing after extract"

mkdir -p /system/lib/modules /system/bin /system/etc/init /system/addon.d /system/app/SmartGlow

ui_print "- Copying files to /system..."
cp -f "$TMPDIR/system/lib/modules/leds-an30259a-smartglow.ko" /system/lib/modules/ || abort "copy .ko failed"
cp -f "$TMPDIR/system/bin/smartglow-bridge" /system/bin/ || abort "copy bridge failed"
cp -f "$TMPDIR/system/etc/init/init.smartglow.rc" /system/etc/init/ || abort "copy init.rc failed"
cp -f "$TMPDIR/system/addon.d/90-smartglow.sh" /system/addon.d/ || abort "copy addon.d failed"
cp -f "$TMPDIR/system/app/SmartGlow/SmartGlow.apk" /system/app/SmartGlow/ || abort "copy APK failed"

chmod 0644 /system/lib/modules/leds-an30259a-smartglow.ko
chmod 0755 /system/bin/smartglow-bridge
chmod 0644 /system/etc/init/init.smartglow.rc
chmod 0755 /system/addon.d/90-smartglow.sh
chmod 0755 /system/app/SmartGlow
chmod 0644 /system/app/SmartGlow/SmartGlow.apk

chcon u:object_r:system_file:s0 /system/lib/modules/leds-an30259a-smartglow.ko 2>/dev/null || true
chcon u:object_r:system_file:s0 /system/bin/smartglow-bridge 2>/dev/null || true
chcon u:object_r:system_file:s0 /system/etc/init/init.smartglow.rc 2>/dev/null || true
chcon u:object_r:system_file:s0 /system/addon.d/90-smartglow.sh 2>/dev/null || true
chcon u:object_r:system_file:s0 /system/app/SmartGlow 2>/dev/null || true
chcon u:object_r:system_file:s0 /system/app/SmartGlow/SmartGlow.apk 2>/dev/null || true

PORTFIX=/system/etc/init/init.j2xlte_portfix.rc
if [ -f "$PORTFIX" ]; then
    sed -i '/leds-an30259a-smartglow\\.ko/d; /smartglow\\/animate/d' "$PORTFIX"
fi

[ -f /system/app/SmartGlow/SmartGlow.apk ] || abort "APK verify failed"
[ -f /system/bin/smartglow-bridge ] || abort "bridge verify failed"
[ -f /system/etc/init/init.smartglow.rc ] || abort "init.rc verify failed"

rm -rf "$TMPDIR"
sync
umount /system 2>/dev/null
ui_print "- Verified all 5 files in /system."
ui_print "- Smart Glow installed. Reboot to activate."
exit 0
"""

def add_bytes(zf, arcname, data, mode):
    zi = zipfile.ZipInfo(arcname)
    zi.create_system = 3
    zi.compress_type = zipfile.ZIP_DEFLATED
    zi.external_attr = (0o100000 | mode) << 16
    zf.writestr(zi, data)

if not KO_PATH.exists():
    print(f"ERROR: Missing kernel module at {KO_PATH}", file=sys.stderr)
    sys.exit(1)

if not APK_PATH.exists():
    print(f"ERROR: Missing SmartGlow.apk at {APK_PATH}", file=sys.stderr)
    sys.exit(1)

DIST.mkdir(parents=True, exist_ok=True)

with zipfile.ZipFile(OUT_ZIP, "w") as zf:
    add_bytes(zf, "META-INF/com/google/android/update-binary", UPDATE_BINARY.encode("utf-8"), 0o755)
    add_bytes(zf, "META-INF/com/google/android/updater-script", b"#DUMMY\n", 0o644)
    add_bytes(zf, "system/lib/modules/leds-an30259a-smartglow.ko", KO_PATH.read_bytes(), 0o644)
    add_bytes(zf, "system/bin/smartglow-bridge", (ROOT / "system_files/bin/smartglow-bridge").read_bytes(), 0o755)
    add_bytes(zf, "system/etc/init/init.smartglow.rc", (ROOT / "system_files/etc/init/init.smartglow.rc").read_bytes(), 0o644)
    add_bytes(zf, "system/addon.d/90-smartglow.sh", (ROOT / "system_files/addon.d/90-smartglow.sh").read_bytes(), 0o755)
    add_bytes(zf, "system/app/SmartGlow/SmartGlow.apk", APK_PATH.read_bytes(), 0o644)

print(f"Built ZIP: {OUT_ZIP} ({OUT_ZIP.stat().st_size} bytes)")
