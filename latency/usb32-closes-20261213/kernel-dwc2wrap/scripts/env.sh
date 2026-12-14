# Mirrors debian/rules.real setup_env + MAKE_CLEAN for arm64 rpi 2712
export SRC=/src/linux-6.18.34/debian/build/source_rpi
export DIR=/src/linux-6.18.34/debian/build/build_arm64_rpi_2712
export LANG=C.UTF-8; unset LC_ALL LANGUAGE ARCH LOCALVERSION ABINAME FEATURESET FLAVOUR UPSTREAMVERSION KBUILD_HOSTCFLAGS HOSTCFLAGS KBUILD_HOSTLDFLAGS
export DISTRIBUTION_OFFICIAL_BUILD=1 DISTRIBUTOR=Debian DISTRIBUTION_VERSION='1:6.18.34-1+rpt1'
export KBUILD_BUILD_TIMESTAMP=@1781013328
export KBUILD_BUILD_VERSION_TIMESTAMP='Debian 1:6.18.34-1+rpt1 (2026-06-09)'
export KBUILD_BUILD_USER=serge KBUILD_BUILD_HOST=raspberrypi.com
export SOURCE_DATE_EPOCH=1781013328
MK() { make -C "$DIR" KBUILD_VERBOSE=0 \
  KCFLAGS=-fdebug-prefix-map=/src/linux-6.18.34/= KAFLAGS=-fdebug-prefix-map=/src/linux-6.18.34/= \
  KRUSTFLAGS=--remap-path-prefix=/src/linux-6.18.34/= HOSTRUSTFLAGS=--remap-path-prefix=/src/linux-6.18.34/= "$@"; }
