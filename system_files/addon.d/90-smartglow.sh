#!/sbin/sh
#
# ADDOND_VERSION=2
#
# /system/addon.d/90-smartglow.sh
# Preserves Smart Glow driver, bridge, init script, and app across LineageOS upgrades.
#

. /tmp/backuptool.functions

list_files() {
cat <<EOF
lib/modules/leds-an30259a-smartglow.ko
bin/smartglow-bridge
etc/init/init.smartglow.rc
app/SmartGlow/SmartGlow.apk
EOF
}

case "$1" in
  backup)
    list_files | while read FILE DUMMY; do
      backup_file $S/"$FILE"
    done
  ;;
  restore)
    list_files | while read FILE REPLACEMENT; do
      R=""
      [ -n "$REPLACEMENT" ] && R="$S/$REPLACEMENT"
      [ -f "$C/$S/$FILE" ] && restore_file $S/"$FILE" "$R"
    done
  ;;
  pre-backup) ;;
  post-backup) ;;
  pre-restore) ;;
  post-restore)
    chmod 0644 "$S/lib/modules/leds-an30259a-smartglow.ko" 2>/dev/null || true
    chmod 0755 "$S/bin/smartglow-bridge" 2>/dev/null || true
    chmod 0644 "$S/etc/init/init.smartglow.rc" 2>/dev/null || true
    chmod 0755 "$S/app/SmartGlow" 2>/dev/null || true
    chmod 0644 "$S/app/SmartGlow/SmartGlow.apk" 2>/dev/null || true
  ;;
esac
