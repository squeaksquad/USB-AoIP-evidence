#!/bin/bash
# tryboot-select.sh stock|dwc2wrap|remove [reboot] (2026-12-14, v2): writes /boot/firmware/tryboot.txt,
# which the bootloader reads INSTEAD of config.txt when the tryboot flag is set (v1 put a [tryboot]
# section in config.txt, with no tryboot.txt, and every tryboot boot hung, the stock kernel's too).
# tryboot.txt is config.txt plus, at the end under [all], the kernel, initramfs and cmdline lines.
# config.txt itself is only checked: it must equal config.txt.pre-dwc2wrap.
#   stock     kernel_2712-stockcopy.img, a copy of the running kernel_2712.img: tests the tryboot
#             mechanism and the block alone (the dwc2wrap tryboot hung with no log).
#   dwc2wrap  kernel_2712-dwc2wrap.img (1d30ad4a), as tryboot-dwc2wrap.sh set it.
#   remove    tryboot.txt, cmdline_tryboot.txt and the two images deleted.
# Both add cmdline_tryboot.txt (cmdline.txt plus usbaoip_tryboot=<which>) so the
# booted kernel shows which section it came from in /proc/cmdline.
set -eu
B=/boot/firmware
WHICH=${1:-}; DWC_SHA=1d30ad4a84b4e0d6f01d03b238e2eab618672aae29d34f4681e1a6a71ee8991a
[ "$(id -u)" = 0 ] || { echo "run as root"; exit 1; }
[ -f "$B/config.txt.pre-dwc2wrap" ] || { echo "no config.txt.pre-dwc2wrap"; exit 1; }
case "$WHICH" in
  stock)
    cp "$B/kernel_2712.img" "$B/kernel_2712-stockcopy.img"
    cmp "$B/kernel_2712.img" "$B/kernel_2712-stockcopy.img"
    IMG=kernel_2712-stockcopy.img ;;
  dwc2wrap)
    install -m 0755 /home/bdimaio/usb-16x16-work/dwc2wrap/kernel_2712-dwc2wrap.img "$B/kernel_2712-dwc2wrap.img"
    [ "$(sha256sum "$B/kernel_2712-dwc2wrap.img" | cut -d' ' -f1)" = "$DWC_SHA" ] || { echo "dwc2wrap image hash"; exit 1; }
    IMG=kernel_2712-dwc2wrap.img ;;
  remove) IMG= ;;
  *) echo "usage: $0 stock|dwc2wrap|remove [reboot]"; exit 2 ;;
esac
cmp "$B/config.txt.pre-dwc2wrap" "$B/config.txt" || { echo "config.txt differs from config.txt.pre-dwc2wrap; refusing"; exit 1; }
if [ -n "$IMG" ]; then
  printf '%s usbaoip_tryboot=%s\n' "$(tr -d '\n' < "$B/cmdline.txt")" "$WHICH" > "$B/cmdline_tryboot.txt"
  T=$(mktemp); cp "$B/config.txt" "$T"
  printf '\n[all]\nkernel=%s\ninitramfs initramfs_2712 followkernel\ncmdline=cmdline_tryboot.txt\n' "$IMG" >> "$T"
  install -m 0755 "$T" "$B/tryboot.txt"; rm -f "$T"
  diff "$B/config.txt" "$B/tryboot.txt" || true
  cat "$B/cmdline_tryboot.txt"
else
  rm -f "$B/kernel_2712-stockcopy.img" "$B/kernel_2712-dwc2wrap.img" "$B/cmdline_tryboot.txt" "$B/tryboot.txt"
fi
sync
echo "set: $WHICH"
[ "${2:-}" = reboot ] && [ -n "$IMG" ] && { echo "rebooting into tryboot"; reboot '0 tryboot'; }
exit 0
