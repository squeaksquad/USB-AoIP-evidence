set -e
. /w/scripts/env.sh
cd "$DIR"
sed -i 's/^CONFIG_BUILD_SALT=.*/CONFIG_BUILD_SALT="6.18.34+rpt-rpi-2712"/' .config
MK olddefconfig >/dev/null
sed '/CONFIG_\(MODULE_SIG_\(ALL\|KEY\)\|SYSTEM_TRUSTED_KEYS\|BUILD_SALT\)[ =]/d' .config > /w/control.config
diff /w/pi/config-6.18.34+rpt-rpi-2712 /w/control.config > /w/logs/config.diff || true
echo "kernelrelease=$(MK -s kernelrelease)"
t0=$(date +%s)
MK -j10 Image.gz modules > /w/logs/control-build.log 2>&1
t1=$(date +%s); echo "control build seconds: $((t1-t0))" | tee /w/logs/control-time.txt
