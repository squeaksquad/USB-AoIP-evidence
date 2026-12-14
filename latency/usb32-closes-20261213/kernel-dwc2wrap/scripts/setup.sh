set -e
. /w/scripts/env.sh
mkdir -p /src/linux-6.18.34/debian/build
rsync -a --exclude=/debian --exclude=/.pc /src/linux-6.18.34/ "$SRC"/
rm -rf "$DIR"; mkdir "$DIR"
cp /w/pi/config-6.18.34+rpt-rpi-2712 "$DIR/.config"
cat > "$DIR/.kernelvariables" <<'KV'
override ARCH = arm64
override KERNELRELEASE = 6.18.34+rpt-rpi-2712
CCACHE = ccache
CC = $(if $(DEBIAN_KERNEL_USE_CCACHE),$(CCACHE)) $(CROSS_COMPILE)gcc-14
DEB_BUILD_ARCH ?= $(shell dpkg --print-architecture)
override CROSS_COMPILE = aarch64-linux-gnu-
override CROSS_COMPILE_COMPAT = arm-linux-gnueabihf-
override CROSS32_COMPILE = arm-linux-gnueabihf-
export CROSS_COMPILE_COMPAT CROSS32_COMPILE
DEBIAN_KERNEL_NO_CC_VERSION_CHECK = y
KV
make -C "$SRC" O="$DIR" KBUILD_VERBOSE=0 listnewconfig
make -C "$SRC" O="$DIR" KBUILD_VERBOSE=0 olddefconfig
diff /w/pi/config-6.18.34+rpt-rpi-2712 "$DIR/.config" > /w/logs/config.diff || true
echo "--- config diff:"; cat /w/logs/config.diff
MK -s kernelrelease
