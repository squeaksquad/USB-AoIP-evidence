# INSTALL PLAN: kernel_2712-dwc2wrap.img (NOT DONE: needs the operator)

Nothing has been copied to the Pi or installed. Every step below is the operator's.

Image: `kernel_2712-dwc2wrap.img`, sha256 `1d30ad4a84b4e0d6f01d03b238e2eab618672aae29d34f4681e1a6a71ee8991a`.
Same release string (6.18.34+rpt-rpi-2712), same config, same Module.symvers as the running kernel,
so `/lib/modules/6.18.34+rpt-rpi-2712` (including the installed out-of-tree u_audio / usb_f_uac2)
and `initramfs_2712` serve it unchanged. Only `dwc2_gadget_target_frame_elapsed()` differs.

## 1. Stage (outside any measurement run; the copy shares eth0 with the audio, or use wlan0)

    scp kernel_2712-dwc2wrap.img bdimaio@<pi>:/tmp/
    ssh pi 'sha256sum /tmp/kernel_2712-dwc2wrap.img'          # must be 1d30ad4a...991a
    sudo cp /tmp/kernel_2712-dwc2wrap.img /boot/firmware/
    sudo cp /boot/firmware/config.txt /boot/firmware/config.txt.pre-dwc2wrap

Append to the END of `/boot/firmware/config.txt`:

    [tryboot]
    kernel=kernel_2712-dwc2wrap.img
    initramfs initramfs_2712 followkernel
    [all]

The explicit `initramfs` line is there because `auto_initramfs=1` derives the initramfs name
from the kernel file name and would look for a file that does not exist.

## 2. Boot it once

    sudo reboot '0 tryboot'

The tryboot flag is one-shot: the [tryboot] section applies to this boot only.

## 3. Confirm

    uname -v                       # "#2 SMP PREEMPT Debian 1:6.18.34-1+rpt1 (2026-06-09)"  (normal kernel: #1)
    od -An -tx1 /sys/kernel/notes | tr -d ' \n' | grep -o 87458bf4580d68d7314569581b9696d23da74462
    dmesg | grep -i dwc2           # controller probed in peripheral mode, no errors
    lsmod | grep -E 'u_audio|usb_f_uac2'; dmesg | grep -iE 'disagrees|version magic|taint'
    systemctl status usb-16x16 usb16x16-statime usb16x16-dante   # gadget and Dante up
    # Mac: USB-AoIP enumerates; then the usual noise probe / soak as the test plan requires.

## 4. Rollback

A plain `sudo reboot` (or a power cycle, if the tryboot boot hangs) returns to `kernel_2712.img`;
the [tryboot] section is ignored without the flag. To remove the experiment entirely, delete the
[tryboot] block (or restore `config.txt.pre-dwc2wrap`) and `/boot/firmware/kernel_2712-dwc2wrap.img`.
Remove it before any apt kernel upgrade: the pinned image would then pair with newer modules.

## Making it the default (only after acceptance)

Move `kernel=kernel_2712-dwc2wrap.img` (and the initramfs line) into `[pi5]`, or replace
`kernel_2712.img` keeping the original as `kernel_2712.img.orig`. An apt upgrade of
linux-image-rpi-2712 overwrites `kernel_2712.img` and would silently drop the patch.
