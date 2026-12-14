#!/bin/bash
# One-time root install of usb-aoip-close-trace with a NOPASSWD rule (2026-12-13).
set -eu
SRC=/home/bdimaio/usb-16x16-work/closes/usb-aoip-close-trace
SHA=a519b34ba5d5f5446a6222a482ded9fa64a6281ed0581ad564368764e435b179
[ "$(sha256sum "$SRC" | cut -d' ' -f1)" = "$SHA" ] || { echo "source hash mismatch"; exit 1; }
install -o root -g root -m 0755 "$SRC" /usr/local/sbin/usb-aoip-close-trace
[ "$(sha256sum /usr/local/sbin/usb-aoip-close-trace | cut -d' ' -f1)" = "$SHA" ] || { echo "installed hash mismatch"; exit 1; }
T=$(mktemp); echo 'bdimaio ALL=(root) NOPASSWD: /usr/local/sbin/usb-aoip-close-trace' > "$T"
visudo -cf "$T"; install -o root -g root -m 0440 "$T" /etc/sudoers.d/usb-aoip-close-trace; rm -f "$T"
visudo -c >/dev/null && echo installed
