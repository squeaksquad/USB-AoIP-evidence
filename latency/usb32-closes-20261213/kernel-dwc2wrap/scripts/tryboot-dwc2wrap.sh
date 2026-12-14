#!/bin/bash
# tryboot-dwc2wrap.sh [reboot] (2026-12-14): INSTALL-PLAN.md steps 1-2 as one root script.
# Copies the hash-checked image into /boot/firmware, keeps config.txt as config.txt.pre-dwc2wrap,
# appends the [tryboot] block once, and with "reboot" boots it one time (reboot '0 tryboot').
# A plain reboot afterwards returns to kernel_2712.img.
set -eu
SRC=/home/bdimaio/usb-16x16-work/dwc2wrap/kernel_2712-dwc2wrap.img
SHA=1d30ad4a84b4e0d6f01d03b238e2eab618672aae29d34f4681e1a6a71ee8991a
B=/boot/firmware
[ "$(id -u)" = 0 ] || { echo "run as root"; exit 1; }
[ "$(sha256sum "$SRC" | cut -d' ' -f1)" = "$SHA" ] || { echo "image hash mismatch"; exit 1; }
install -m 0755 "$SRC" "$B/kernel_2712-dwc2wrap.img"
[ "$(sha256sum "$B/kernel_2712-dwc2wrap.img" | cut -d' ' -f1)" = "$SHA" ] || { echo "copied hash mismatch"; exit 1; }
[ -e "$B/config.txt.pre-dwc2wrap" ] || cp -p "$B/config.txt" "$B/config.txt.pre-dwc2wrap"
if ! grep -q '^kernel=kernel_2712-dwc2wrap.img$' "$B/config.txt"; then
  printf '\n[tryboot]\nkernel=kernel_2712-dwc2wrap.img\ninitramfs initramfs_2712 followkernel\n[all]\n' >> "$B/config.txt"
fi
diff "$B/config.txt.pre-dwc2wrap" "$B/config.txt" || true
sync
echo staged
[ "${1:-}" = reboot ] && { echo "rebooting into tryboot"; reboot '0 tryboot'; }
exit 0
