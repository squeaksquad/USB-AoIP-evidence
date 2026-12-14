set -e
. /w/scripts/env.sh
cd "$SRC"; patch -p1 < /w/dwc2-isoc-frame-wrap-6.18.34.patch
cd "$DIR"
find . -name '*.o' -newer /w/control.marker | sort > /w/logs/pre-patched-newer.txt || true
t0=$(date +%s)
MK -j10 Image.gz modules > /w/logs/patched-build.log 2>&1
t1=$(date +%s); echo "patched build seconds: $((t1-t0))" | tee /w/logs/patched-time.txt
find . \( -name '*.o' -o -name vmlinux -o -name Image -o -name Image.gz -o -name '*.ko' -o -name Module.symvers \) -newer /w/control.marker | sort > /w/logs/patched-relinked.txt
cp Module.symvers /w/Module.symvers.patched
cp arch/arm64/boot/Image.gz /w/kernel_2712-dwc2wrap.img
cp arch/arm64/boot/Image /w/Image-dwc2wrap.raw
sed '/CONFIG_\(MODULE_SIG_\(ALL\|KEY\)\|SYSTEM_TRUSTED_KEYS\|BUILD_SALT\)[ =]/d' .config > /w/patched.config
