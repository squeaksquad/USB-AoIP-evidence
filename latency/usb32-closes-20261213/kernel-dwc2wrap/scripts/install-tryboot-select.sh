#!/bin/bash
# One-time root install of tryboot-select.sh as /usr/local/sbin/usb-aoip-tryboot with a NOPASSWD rule (2026-12-14).
set -eu
SRC=/home/bdimaio/usb-16x16-work/dwc2wrap/tryboot-select.sh
SHA=7d22a38099574d180ee2eb8ad43cb67a93999fc371a8c1d2540591785fec823e
[ "$(sha256sum "$SRC" | cut -d' ' -f1)" = "$SHA" ] || { echo "source hash mismatch"; exit 1; }
install -o root -g root -m 0755 "$SRC" /usr/local/sbin/usb-aoip-tryboot
[ "$(sha256sum /usr/local/sbin/usb-aoip-tryboot | cut -d' ' -f1)" = "$SHA" ] || { echo "installed hash mismatch"; exit 1; }
T=$(mktemp); echo 'bdimaio ALL=(root) NOPASSWD: /usr/local/sbin/usb-aoip-tryboot' > "$T"
visudo -cf "$T"; install -o root -g root -m 0440 "$T" /etc/sudoers.d/usb-aoip-tryboot; rm -f "$T"
visudo -c >/dev/null && echo installed
