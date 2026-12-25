# Crinkle's own licence, as an SPDX expression; its text belongs in packaging/licenses/crinkle.txt. Not decided yet:
# scripts/copr-publish.py refuses while the committed line says UNDECIDED or the text is missing.
%global app_license LicenseRef-UNDECIDED
# scripts/build-srpm.sh fills in these four.
%global app_version 0
%global app_release 0
%global commit 0000000000000000000000000000000000000000
%global commit_day Thu Jan 01 1970

%global blood_version 0.0.22
%global wgpu_version 29.0.1.1
# The program is linked stripped, and Blood writes no debug information that gdb could use.
%global debug_package %{nil}
# Blood compiles with clang, and optimises across modules by itself.
%global toolchain clang
%global _lto_cflags %{nil}

Name:           crinkle
Version:        %{app_version}
Release:        %{app_release}%{?dist}
Summary:        Music player for Navidrome servers
# After Crinkle itself: Blood's library, a Wayland protocol in it, the crates in wgpu-native, and the fonts.
License:        %{app_license} AND MIT AND Apache-2.0 AND (Apache-2.0 WITH LLVM-exception) AND BSD-3-Clause AND CC0-1.0 AND HPND-sell-variant AND ISC AND OFL-1.1 AND SunPro AND Unicode-3.0 AND Zlib
URL:            https://copr.fedorainfracloud.org/coprs/aaditagrawal/apps/
Source0:        crinkle-%{version}.tar.gz
Source1:        https://github.com/anomalyco/blood/releases/download/v%{blood_version}/blood-%{blood_version}-linux-x86_64.tar.gz
Source2:        blood-packages-%{blood_version}.tar.xz
Source3:        wgpu-native-%{wgpu_version}.tar.xz
# Blood comes as a program for this processor only.
ExclusiveArch:  x86_64

BuildRequires:  binutils
BuildRequires:  cargo
BuildRequires:  cargo-rpm-macros
BuildRequires:  clang
BuildRequires:  desktop-file-utils
BuildRequires:  gcc
BuildRequires:  libappstream-glib
BuildRequires:  patch
BuildRequires:  rust
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-randr)
BuildRequires:  pkgconfig(xkbcommon)
# For the picture in the check: a Vulkan driver that needs no graphics card.
BuildRequires:  mesa-vulkan-drivers
BuildRequires:  vulkan-loader

# Opened while running, so rpm cannot see them: libvulkan.so.1, and the certificates for https.
Requires:       ca-certificates
Requires:       hicolor-icon-theme
Requires:       vulkan-loader%{?_isa}
Recommends:     mesa-vulkan-drivers%{?_isa}

Provides:       bundled(blood) = %{blood_version}
Provides:       bundled(wgpu-native) = %{wgpu_version}

%description
Crinkle plays the music on a Navidrome server. FLAC and WAV files arrive as
they are, without gaps between songs. It needs a Navidrome server, an account
on it, and a graphics card with a Vulkan driver.

%prep
%setup -q -a 2 -a 3
mkdir blood
tar -xzf %{SOURCE1} -C blood
. scripts/wgpu-lean.sh
wgpu_lean_source wgpu-native
wgpu_lean_crates wgpu-native/vendor
mkdir wgpu-native/.cargo
cat > wgpu-native/.cargo/config.toml <<TOML
[source.crates-io]
replace-with = "vendor"
[source.vendor]
directory = "vendor"
TOML

%build
export HOME="$PWD/home"
mkdir -p "$HOME"
. scripts/wgpu-lean.sh
# The flags of scripts/build-wgpu.sh, but for every x86-64 processor.
(
  cd wgpu-native
  export RUSTFLAGS="$WGPU_RUSTFLAGS --remap-path-prefix=$PWD=/wgpu-native --remap-path-prefix=$PWD/vendor=/cargo"
  env "${WGPU_PROFILE[@]}" cargo rustc --offline --locked --release --lib --crate-type staticlib "${WGPU_FEATURES[@]}" %{?_smp_mflags}
)
wgpu_install wgpu-native wgpu-native/target/release wgpu

export PATH="$PWD/blood:$PATH" BLOOD_OFFLINE=1 BLOOD_PKG_CACHE="$PWD/blood-packages"
# rpm sets this number while it builds. Its macro for it would write the packing machine's into the source RPM.
export BLOOD_CPU=generic BLOOD_JOBS="$RPM_BUILD_NCPUS"
DISTRO=1 LDFLAGS="%{build_ldflags}" VERSION=%{version} DEV=/usr WGPU="$PWD/wgpu" scripts/build-linux.sh dist

%install
mkdir -p %{buildroot}%{_prefix}
cp -a dist/crinkle-linux/bin dist/crinkle-linux/share %{buildroot}%{_prefix}/
# rpm reads this list and says which crates are inside.
sed -nE 's/^([A-Za-z0-9_-]+) ([0-9][^ ]*): .*/\1 v\2/p' packaging/licenses/wgpu-crates.txt \
  > %{buildroot}%{_datadir}/licenses/crinkle/cargo-vendor.txt

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/crinkle.desktop
appstream-util validate-relax --nonet %{buildroot}%{_datadir}/metainfo/*.metainfo.xml
# Nothing in the program may point back at the machine that built it.
if grep -aF "$PWD" %{buildroot}%{_bindir}/crinkle; then exit 1; fi
# The sign-in page, drawn without a window, a sound or a graphics card.
export HOME="$PWD/check"
mkdir -p "$HOME"
unset XDG_CONFIG_HOME XDG_STATE_HOME XDG_CACHE_HOME XDG_RUNTIME_DIR
export CRINKLE_OUTPUT=null VK_DRIVER_FILES="$(ls %{_datadir}/vulkan/icd.d/lvp_icd*.json)"
timeout 300 %{buildroot}%{_bindir}/crinkle --headless-render "$HOME/window.png" --frames 5 > "$HOME/log" 2>&1 || touch "$HOME/failed"
cat "$HOME/log"
# It saves a picture even when the driver could not draw it.
if [ -e "$HOME/failed" ] || [ ! -s "$HOME/window.png" ] || grep -qF "wgpu error" "$HOME/log"; then exit 1; fi

%files
%license %{_datadir}/licenses/crinkle/
%doc README.md
%{_bindir}/crinkle
%dir %{_datadir}/crinkle
%dir %{_datadir}/crinkle/fonts
%{_datadir}/crinkle/fonts/*.ttf
%license %{_datadir}/crinkle/fonts/*.txt
%{_datadir}/applications/crinkle.desktop
%{_datadir}/icons/hicolor/*/apps/crinkle*
%{_datadir}/metainfo/*.metainfo.xml

%changelog
* %{commit_day} Crinkle maintainers - %{version}-%{release}
- Built from %{commit}
