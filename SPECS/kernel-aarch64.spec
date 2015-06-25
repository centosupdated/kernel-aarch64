# We have to override the new %%install behavior because, well... the kernel is special.
%global __spec_install_pre %{___build_pre}

Summary: The Linux kernel

# % define buildid .local

# For a stable, released kernel, released_kernel should be 1. For rawhide
# and/or a kernel built from an rc or git snapshot, released_kernel should
# be 0.
%global released_kernel 1

%define rpmversion 3.19.0
%define pkgrelease 0.79.aa7a

%define pkg_release %{pkgrelease}%{?buildid}

# The kernel tarball/base version
%define rheltarball %{rpmversion}-%{pkgrelease}

# What parts do we want to build?  We must build at least one kernel.
# These are the kernels that are built IF the architecture allows it.
# All should default to 1 (enabled) and be flipped to 0 (disabled)
# by later arch-specific checks.

# The following build options are enabled by default.
# Use either --without <opt> in your rpmbuild command or force values
# to 0 in here to disable them.
#
# kernel
%define with_default   %{?_without_default:   0} %{?!_without_default:   1}
# kernel-debug
%define with_debug     %{?_without_debug:     0} %{?!_without_debug:     1}
# kernel-doc
%define with_doc       %{?_without_doc:       0} %{?!_without_doc:       1}
# kernel-headers
%define with_headers   %{?_without_headers:   0} %{?!_without_headers:   1}
# perf
%define with_perf      %{?_without_perf:      0} %{?!_without_perf:      1}
# tools
%define with_tools     %{?_without_tools:     0} %{?!_without_tools:     1}
# kernel-debuginfo
%define with_debuginfo %{?_without_debuginfo: 0} %{?!_without_debuginfo: 1}
# kernel-abi-whitelists
%define with_kernel_abi_whitelists %{?_with_kernel_abi_whitelists: 0} %{?!_with_kernel_abi_whitelists: 1}
%define with_kernel_abi_whitelists 0

# Build the kernel-doc package, but don't fail the build if it botches.
# Here "true" means "continue" and "false" means "fail the build".
%if 0%{?released_kernel}
%define doc_build_fail false
%else
%define doc_build_fail true
%endif

%define rawhide_skip_docs 0
%if 0%{?rawhide_skip_docs}
%define with_doc 0
%define doc_build_fail true
%endif

# Additional options for user-friendly one-off kernel building:
#
# Only build the base kernel (--with baseonly):
%define with_baseonly  %{?_with_baseonly:     1} %{?!_with_baseonly:     0}
# Only build the debug kernel (--with dbgonly):
%define with_dbgonly   %{?_with_dbgonly:      1} %{?!_with_dbgonly:      0}

# Control whether we perform a compat. check against published ABI.
# %define with_kabichk   %{?_without_kabichk:   0} %{?!_without_kabichk:   1}
%define with_kabichk   0

# should we do C=1 builds with sparse
%define with_sparse    %{?_with_sparse:       1} %{?!_with_sparse:       0}

# Cross compile requested?
%define with_cross    %{?_with_cross:         1} %{?!_with_cross:        0}

# Set debugbuildsenabled to 1 for production (build separate debug kernels)
#  and 0 for rawhide (all kernels are debug kernels).
# See also 'make debug' and 'make release'.
%define debugbuildsenabled 1

%define signmodules 1

%define make_target bzImage

%define KVERREL %{version}-%{release}.%{_target_cpu}
%define hdrarch %{_target_cpu}
%define asmarch %{_target_cpu}
%define cross_target %{_target_cpu}

%if !%{debugbuildsenabled}
%define with_debug 0
%endif

%if !%{with_debuginfo}
%define _enable_debug_packages 0
%endif
%define debuginfodir /usr/lib/debug

# if requested, only build base kernel
%if %{with_baseonly}
%define with_debug 0
%endif

# if requested, only build debug kernel
%if %{with_dbgonly}
%define with_default 0
%define with_tools 0
%define with_perf 0
%endif

# These arches install vdso/ directories.
# %define vdso_arches %{all_x86} x86_64 ppc ppc64 s390 s390x
%define vdso_arches aarch64

# Overrides for generic default options

# don't build noarch kernels or headers (duh)
%ifarch noarch
%define with_doc 0
%define with_debug 0
%define with_default 0
%define with_headers 0
%define with_tools 0
%define with_perf 0
%define all_arch_configs kernel-%{version}-*.config
%endif

# Per-arch tweaks

%ifarch aarch64
%define asmarch arm64
%define hdrarch arm64
%define all_arch_configs kernel-%{version}-aarch64*.config
%define make_target Image.gz
%define kernel_image arch/arm64/boot/Image.gz
%define image_install_path boot
%define with_doc 0
%endif

# Should make listnewconfig fail if there's config options
# printed out?
%define listnewconfig_fail 1

# To temporarily exclude an architecture from being built, add it to
# %%nobuildarches. Do _NOT_ use the ExclusiveArch: line, because if we
# don't build kernel-headers then the new build system will no longer let
# us use the previous build of that package -- it'll just be completely AWOL.
# Which is a BadThing(tm).

# Architectures we build tools/cpupower on
# %define cpupowerarchs x86_64 ppc64
%define cpupowerarchs aarch64

#
# Three sets of minimum package version requirements in the form of Conflicts:
# to versions below the minimum
#

#
# First the general kernel 2.6 required versions as per
# Documentation/Changes
#
%define kernel_dot_org_conflicts  ppp < 2.4.3-3, isdn4k-utils < 3.2-32, nfs-utils < 1.0.7-12, e2fsprogs < 1.37-4, util-linux < 2.12, jfsutils < 1.1.7-2, reiserfs-utils < 3.6.19-2, xfsprogs < 2.6.13-4, procps < 3.2.5-6.3, oprofile < 0.9.1-2, device-mapper-libs < 1.02.63-2, mdadm < 3.2.1-5

#
# Then a series of requirements that are distribution specific, either
# because we add patches for something, or the older versions have
# problems with the newer kernel or lack certain things that make
# integration in the distro harder than needed.
#
%define package_conflicts initscripts < 7.23, udev < 063-6, iptables < 1.3.2-1, ipw2200-firmware < 2.4, iwl4965-firmware < 228.57.2, selinux-policy-targeted < 1.25.3-14, squashfs-tools < 4.0, wireless-tools < 29-3

# We moved the drm include files into kernel-headers, make sure there's
# a recent enough libdrm-devel on the system that doesn't have those.
%define kernel_headers_conflicts libdrm-devel < 2.4.0-0.15

#
# Packages that need to be installed before the kernel is, because the %%post
# scripts use them.
#
%define kernel_prereq  fileutils, module-init-tools >= 3.16-2, initscripts >= 8.11.1-1, grubby >= 8.28-2
%define initrd_prereq  dracut >= 001-7

#
# This macro does requires, provides, conflicts, obsoletes for a kernel package.
#	%%kernel_reqprovconf <subpackage>
# It uses any kernel_<subpackage>_conflicts and kernel_<subpackage>_obsoletes
# macros defined above.
#
%define kernel_reqprovconf \
Provides: kernel = %{rpmversion}-%{pkg_release}\
Provides: kernel-%{_target_cpu} = %{rpmversion}-%{pkg_release}%{?1:.%{1}}\
Provides: kernel-drm = 4.3.0\
Provides: kernel-drm-nouveau = 16\
Provides: kernel-modeset = 1\
Provides: kernel-uname-r = %{KVERREL}%{?1:.%{1}}\
Requires(pre): %{kernel_prereq}\
Requires(pre): %{initrd_prereq}\
Requires(pre): linux-firmware >= 20100806-2\
Requires(post): %{_sbindir}/new-kernel-pkg\
Requires(preun): %{_sbindir}/new-kernel-pkg\
Conflicts: %{kernel_dot_org_conflicts}\
Conflicts: %{package_conflicts}\
%{expand:%%{?kernel%{?1:_%{1}}_conflicts:Conflicts: %%{kernel%{?1:_%{1}}_conflicts}}}\
%{expand:%%{?kernel%{?1:_%{1}}_obsoletes:Obsoletes: %%{kernel%{?1:_%{1}}_obsoletes}}}\
%{expand:%%{?kernel%{?1:_%{1}}_provides:Provides: %%{kernel%{?1:_%{1}}_provides}}}\
# We can't let RPM do the dependencies automatic because it'll then pick up\
# a correct but undesirable perl dependency from the module headers which\
# isn't required for the kernel proper to function\
AutoReq: no\
AutoProv: yes\
%{nil}

Name: kernel-aarch64%{?variant}
Group: System Environment/Kernel
License: GPLv2
URL: http://www.kernel.org/
Version: %{rpmversion}
Release: %{pkg_release}
# DO NOT CHANGE THE 'ExclusiveArch' LINE TO TEMPORARILY EXCLUDE AN ARCHITECTURE BUILD.
# SET %%nobuildarches (ABOVE) INSTEAD
ExclusiveArch: aarch64
ExclusiveOS: Linux

%kernel_reqprovconf

#
# List the packages used during the kernel build
#
BuildRequires: module-init-tools, patch >= 2.5.4, bash >= 2.03, sh-utils, tar
BuildRequires: xz, findutils, gzip, m4, perl, make >= 3.78, diffutils, gawk
BuildRequires: gcc >= 3.4.2, binutils >= 2.12
BuildRequires: hostname, net-tools, bc
BuildRequires: xmlto, asciidoc
BuildRequires: openssl
BuildRequires: hmaccalc
%ifarch x86_64
BuildRequires: pesign >= 0.109-4
%endif
%if %{with_sparse}
BuildRequires: sparse >= 0.4.1
%endif
%if %{with_perf}
BuildRequires: elfutils-devel zlib-devel binutils-devel newt-devel python-devel perl(ExtUtils::Embed) bison
BuildRequires: audit-libs-devel
%endif
%if %{with_tools}
BuildRequires: pciutils-devel gettext
%endif
%if %{with_debuginfo}
BuildRequires: rpm-build, elfutils
%define debuginfo_args --strict-build-id -r
%endif
%ifarch s390x
# required for zfcpdump
BuildRequires: glibc-static
%endif

#cross compile make
%if %{with_cross}
%define cross_opts CROSS_COMPILE=%{cross_target}-linux-gnu-
%endif

Source0: linux-%{rpmversion}-%{pkgrelease}.tar.xz

Source1: Makefile.common

Source10: sign-modules
%define modsign_cmd %{SOURCE10}
Source11: x509.genkey
Source12: extra_certificates
# Source13: redhatsecurebootca2.cer
# Source14: redhatsecureboot003.cer

Source15: merge.pl

# %if %{with_kabichk}
# Source18: check-kabi

# Source20: Module.kabi_x86_64
# Source21: Module.kabi_ppc64
# Source22: Module.kabi_s390x

# Source23: kabi_whitelist_ppc64
# Source24: kabi_whitelist_s390x
# Source25: kabi_whitelist_x86_64
# %endif

Source30: Makefile.config

# Source50: kernel-%{version}-x86_64.config
# Source51: kernel-%{version}-x86_64-debug.config

# Source60: kernel-%{version}-ppc64.config
# Source61: kernel-%{version}-ppc64-debug.config

# Source70: kernel-%{version}-s390x.config
# Source71: kernel-%{version}-s390x-debug.config
# Source72: kernel-%{version}-s390x-kdump.config

# Source80: kernel-%{version}-arm64.config
# Source81: kernel-%{version}-arm64-debug.config

# Sources for kernel-tools
Source2000: cpupower.service
Source2001: cpupower.config
Source50: config-debug-redhat
Source51: config-arm-generic
Source52: config-generic-redhat
Source53: config-local
Source54: config-arm64
Source55: config-nodebug
Source56: config-arm64-redhat
Source57: config-nodebug-redhat
Source58: config-generic
Source59: config-debug

# empty final patch to facilitate testing of kernel patches
Patch999999: linux-kernel-test.patch

BuildRoot: %{_tmppath}/kernel-%{KVERREL}-root

%description
The kernel package contains the Linux kernel (vmlinuz), the core of any
Linux operating system.  The kernel handles the basic functions
of the operating system: memory allocation, process allocation, device
input and output, etc.


%package -n kernel-doc
Summary: Various documentation bits found in the kernel source
Group: Documentation
%description -n kernel-doc
This package contains documentation files from the kernel
source. Various bits of information about the Linux kernel and the
device drivers shipped with it are documented in these files.

You'll want to install this package if you need a reference to the
options that can be passed to Linux kernel modules at load time.


%package -n kernel-headers
Summary: Header files for the Linux kernel for use by glibc
Group: Development/System
Obsoletes: glibc-kernheaders < 3.0-46
Provides: glibc-kernheaders = 3.0-46
Provides: kernel-headers
%description -n kernel-headers
Kernel-headers includes the C header files that specify the interface
between the Linux kernel and userspace libraries and programs.  The
header files define structures and constants that are needed for
building most standard programs and are also needed for rebuilding the
glibc package.

%package -n kernel-bootwrapper
Summary: Boot wrapper files for generating combined kernel + initrd images
Group: Development/System
Requires: gzip binutils
%description -n kernel-bootwrapper
Kernel-bootwrapper contains the wrapper code which makes bootable "zImage"
files combining both kernel and initial ramdisk.

%package -n kernel-debuginfo-common-%{_target_cpu}
Summary: Kernel source files used by kernel-debuginfo packages
Group: Development/Debug
%description -n kernel-debuginfo-common-%{_target_cpu}
This package is required by kernel-debuginfo subpackages.
It provides the kernel source files common to all builds.

%if %{with_perf}
%package -n perf
Summary: Performance monitoring for the Linux kernel
Group: Development/System
License: GPLv2
%description -n perf
This package contains the perf tool, which enables performance monitoring
of the Linux kernel.

%package -n perf-debuginfo
Summary: Debug information for package perf
Group: Development/Debug
Requires: kernel-debuginfo-common-%{_target_cpu} = %{version}-%{release}
AutoReqProv: no
%description -n perf-debuginfo
This package provides debug information for the perf package.

# Note that this pattern only works right to match the .build-id
# symlinks because of the trailing nonmatching alternation and
# the leading .*, because of find-debuginfo.sh's buggy handling
# of matching the pattern against the symlinks file.
%{expand:%%global debuginfo_args %{?debuginfo_args} -p '.*%%{_bindir}/perf(\.debug)?|.*%%{_libexecdir}/perf-core/.*|XXX' -o perf-debuginfo.list}

%package -n python-perf
Summary: Python bindings for apps which will manipulate perf events
Group: Development/Libraries
%description -n python-perf
The python-perf package contains a module that permits applications
written in the Python programming language to use the interface
to manipulate perf events.

%{!?python_sitearch: %global python_sitearch %(%{__python} -c "from distutils.sysconfig import get_python_lib; print get_python_lib(1)")}

%package -n python-perf-debuginfo
Summary: Debug information for package perf python bindings
Group: Development/Debug
Requires: kernel-debuginfo-common-%{_target_cpu} = %{version}-%{release}
AutoReqProv: no
%description -n python-perf-debuginfo
This package provides debug information for the perf python bindings.

# the python_sitearch macro should already be defined from above
%{expand:%%global debuginfo_args %{?debuginfo_args} -p '.*%%{python_sitearch}/perf.so(\.debug)?|XXX' -o python-perf-debuginfo.list}


%endif # with_perf

%if %{with_tools}

%package -n kernel-tools
Summary: Assortment of tools for the Linux kernel
Group: Development/System
License: GPLv2
# Provides:  cpupowerutils = 1:009-0.6.p1
# Obsoletes: cpupowerutils < 1:009-0.6.p1
# Provides:  cpufreq-utils = 1:009-0.6.p1
# Provides:  cpufrequtils = 1:009-0.6.p1
# Obsoletes: cpufreq-utils < 1:009-0.6.p1
# Obsoletes: cpufrequtils < 1:009-0.6.p1
# Obsoletes: cpuspeed < 1:1.5-16
Requires: kernel-tools-libs = %{version}-%{release}
Provides: kernel-tools
%description -n kernel-tools
This package contains the tools/ directory from the kernel source
and the supporting documentation.

%package -n kernel-tools-libs
Summary: Libraries for the kernels-tools
Group: Development/System
License: GPLv2
Provides: kernel-tools-lib
%description -n kernel-tools-libs
This package contains the libraries built from the tools/ directory
from the kernel source.

%package -n kernel-tools-libs-devel
Summary: Assortment of tools for the Linux kernel
Group: Development/System
License: GPLv2
Requires: kernel-tools = %{version}-%{release}
# Provides:  cpupowerutils-devel = 1:009-0.6.p1
# Obsoletes: cpupowerutils-devel < 1:009-0.6.p1
Requires: kernel-tools-libs = %{version}-%{release}
Provides: kernel-tools-devel
%description -n kernel-tools-libs-devel
This package contains the development files for the tools/ directory from
the kernel source.

%package -n kernel-tools-debuginfo
Summary: Debug information for package kernel-tools
Group: Development/Debug
Requires: kernel-debuginfo-common-%{_target_cpu} = %{version}-%{release}
Provides: kernel-tools-debuginfo
AutoReqProv: no
%description -n kernel-tools-debuginfo
This package provides debug information for package kernel-tools.

# Note that this pattern only works right to match the .build-id
# symlinks because of the trailing nonmatching alternation and
# the leading .*, because of find-debuginfo.sh's buggy handling
# of matching the pattern against the symlinks file.
%{expand:%%global debuginfo_args %{?debuginfo_args} -p '.*%%{_bindir}/centrino-decode(\.debug)?|.*%%{_bindir}/powernow-k8-decode(\.debug)?|.*%%{_bindir}/cpupower(\.debug)?|.*%%{_libdir}/libcpupower.*|.*%%{_libdir}/libcpupower.*|.*%%{_bindir}/turbostat(\.debug)?|.*%%{_bindir}/x86_energy_perf_policy(\.debug)?|XXX' -o kernel-tools-debuginfo.list}

%endif # with_tools

#
# This macro creates a kernel-<subpackage>-debuginfo package.
#	%%kernel_debuginfo_package <subpackage>
#
%define kernel_debuginfo_package() \
%package -n kernel-%{?1:%{1}-}debuginfo\
Summary: Debug information for package kernel%{?1:-%{1}}\
Group: Development/Debug\
Requires: kernel-debuginfo-common-%{_target_cpu} = %{version}-%{release}\
Provides: kernel%{?1:-%{1}}-debuginfo-%{_target_cpu} = %{version}-%{release}\
AutoReqProv: no\
%description -n kernel-%{?1:%{1}-}debuginfo\
This package provides debug information for package kernel%{?1:-%{1}}.\
This is required to use SystemTap with kernel%{?1:-%{1}}-%{KVERREL}.\
%{expand:%%global debuginfo_args %{?debuginfo_args} -p '/.*/%%{KVERREL}%{?1:\.%{1}}/.*|/.*%%{KVERREL}%{?1:\.%{1}}(\.debug)?' -o debuginfo%{?1}.list}\
%{nil}

#
# This macro creates a kernel-<subpackage>-devel package.
#	%%kernel_devel_package <subpackage> <pretty-name>
#
%define kernel_devel_package() \
%package -n kernel%{?1:-%{1}}-devel\
Summary: Development package for building kernel modules to match the %{?2:%{2} }kernel\
Group: System Environment/Kernel\
Provides: kernel%{?1:-%{1}}-devel-%{_target_cpu} = %{version}-%{release}\
Provides: kernel-devel-%{_target_cpu} = %{version}-%{release}%{?1:.%{1}}\
Provides: kernel-devel = %{version}-%{release}%{?1:.%{1}}\
Provides: kernel-devel-uname-r = %{KVERREL}%{?1:.%{1}}\
AutoReqProv: no\
Requires(pre): /usr/bin/find\
Requires: perl\
%description -n kernel%{?1:-%{1}}-devel\
This package provides kernel headers and makefiles sufficient to build modules\
against the %{?2:%{2} }kernel package.\
%{nil}

#
# This macro creates a kernel-<subpackage> and its -devel and -debuginfo too.
#	%%define variant_summary The Linux kernel compiled for <configuration>
#	%%kernel_variant_package [-n <pretty-name>] <subpackage>
#
%define kernel_variant_package(n:) \
%package -n kernel-%1\
Summary: %{variant_summary}\
Group: System Environment/Kernel\
%kernel_reqprovconf\
%{expand:%%kernel_devel_package %1 %{!?-n:%1}%{?-n:%{-n*}}}\
%{expand:%%kernel_debuginfo_package %1}\
%{nil}

%package -n kernel
Summary: The Linux Kernel
Group: System Environment/Kernel
%kernel_reqprovconf
%description -n kernel
The kernel package contains the Linux kernel (vmlinuz), the core of any
Linux operating system.  The kernel handles the basic functions
of the operating system: memory allocation, process allocation, device
input and output, etc.

# First the auxiliary packages of the main kernel package.
%kernel_devel_package
%kernel_debuginfo_package


# Now, each variant package.

%define variant_summary The Linux kernel compiled with extra debugging enabled
%kernel_variant_package debug
%description -n kernel-debug
The kernel package contains the Linux kernel (vmlinuz), the core of any
Linux operating system.  The kernel handles the basic functions
of the operating system:  memory allocation, process allocation, device
input and output, etc.

This variant of the kernel has numerous debugging options enabled.
It should only be installed when trying to gather additional information
on kernel bugs, as some of these options impact performance noticably.

%prep
# do a few sanity-checks for --with *only builds
%if %{with_baseonly}
%if !%{with_default}
echo "Cannot build --with baseonly, default kernel build is disabled"
exit 1
%endif
%endif

# more sanity checking; do it quietly
if [ "%{patches}" != "%%{patches}" ] ; then
  for patch in %{patches} ; do
    if [ ! -f $patch ] ; then
      echo "ERROR: Patch  ${patch##/*/}  listed in specfile but is missing"
      exit 1
    fi
  done
fi 2>/dev/null

patch_command='patch -p1 -F1 -s'
ApplyPatch()
{
  local patch=$1
  shift
  if [ ! -f $RPM_SOURCE_DIR/$patch ]; then
    exit 1
  fi
  if ! grep -E "^Patch[0-9]+: $patch\$" %{_specdir}/${RPM_PACKAGE_NAME%%%%%{?variant}}.spec ; then
    if [ "${patch:0:8}" != "patch-3." ] ; then
      echo "ERROR: Patch  $patch  not listed as a source patch in specfile"
      exit 1
    fi
  fi 2>/dev/null
  case "$patch" in
  *.bz2) bunzip2 < "$RPM_SOURCE_DIR/$patch" | $patch_command ${1+"$@"} ;;
  *.gz) gunzip < "$RPM_SOURCE_DIR/$patch" | $patch_command ${1+"$@"} ;;
  *) $patch_command ${1+"$@"} < "$RPM_SOURCE_DIR/$patch" ;;
  esac
}

# don't apply patch if it's empty
ApplyOptionalPatch()
{
  local patch=$1
  shift
  if [ ! -f $RPM_SOURCE_DIR/$patch ]; then
    exit 1
  fi
  local C=$(wc -l $RPM_SOURCE_DIR/$patch | awk '{print $1}')
  if [ "$C" -gt 9 ]; then
    ApplyPatch $patch ${1+"$@"}
  fi
}

if [ ! -d kernel-%{rheltarball}/vanilla-%{rheltarball}/ ]; then
	rm -f pax_global_header;
%setup -q -n kernel-%{rheltarball} -c
	mv linux-%{rheltarball} vanilla-%{rheltarball};
else
	cd kernel-%{rheltarball}/;
fi

if [ -d linux-%{KVERREL} ]; then
	# Just in case we ctrl-c'd a prep already
	rm -rf deleteme.%{_target_cpu}
	# Move away the stale away, and delete in background.
	mv linux-%{KVERREL} deleteme.%{_target_cpu}
	rm -rf deleteme.%{_target_cpu} &
fi

cp -rl vanilla-%{rheltarball} linux-%{KVERREL}
cd linux-%{KVERREL}

# Drop some necessary files from the source dir into the buildroot
cp $RPM_SOURCE_DIR/config-* .
cp %{SOURCE15} .

# Dynamically generate kernel .config files from config-* files
make -f %{SOURCE30} VERSION=%{version} configs

ApplyOptionalPatch linux-kernel-test.patch

# Any further pre-build tree manipulations happen here.

chmod +x scripts/checkpatch.pl

# This Prevents scripts/setlocalversion from mucking with our version numbers.
touch .scmversion

# only deal with configs if we are going to build for the arch
%ifnarch %nobuildarches

mkdir configs

# Remove configs not for the buildarch
for cfg in kernel-%{version}-*.config; do
  if [ `echo %{all_arch_configs} | grep -c $cfg` -eq 0 ]; then
    rm -f $cfg
  fi
done

%if !%{debugbuildsenabled}
rm -f kernel-%{version}-*debug.config
%endif

%define make make %{?cross_opts}

# now run oldconfig over all the config files
for i in *.config
do
  mv $i .config
  Arch=`head -1 .config | cut -b 3-`
  %{make} ARCH=$Arch listnewconfig | grep -E '^CONFIG_' >.newoptions || true
%if %{listnewconfig_fail}
  if [ -s .newoptions ]; then
    cat .newoptions
    exit 1
  fi
%endif
  rm -f .newoptions
  %{make} ARCH=$Arch oldnoconfig
  echo "# $Arch" > configs/$i
  cat .config >> configs/$i
done
# end of kernel config
%endif

# get rid of unwanted files resulting from patch fuzz
find . \( -name "*.orig" -o -name "*~" \) -exec rm -f {} \; >/dev/null

# remove unnecessary SCM files
find . -name .gitignore -exec rm -f {} \; >/dev/null

cd ..

###
### build
###
%build

%if %{with_sparse}
%define sparse_mflags	C=1
%endif

%if %{with_debuginfo}
# This override tweaks the kernel makefiles so that we run debugedit on an
# object before embedding it.  When we later run find-debuginfo.sh, it will
# run debugedit again.  The edits it does change the build ID bits embedded
# in the stripped object, but repeating debugedit is a no-op.  We do it
# beforehand to get the proper final build ID bits into the embedded image.
# This affects the vDSO images in vmlinux, and the vmlinux image in bzImage.
export AFTER_LINK=\
'sh -xc "/usr/lib/rpm/debugedit -b $$RPM_BUILD_DIR -d /usr/src/debug \
    				-i $@ > $@.id"'
%endif

cp_vmlinux()
{
  eu-strip --remove-comment -o "$2" "$1"
}

BuildKernel() {
    MakeTarget=$1
    KernelImage=$2
    Flavour=$3
    InstallName=${4:-vmlinuz}

    # Pick the right config file for the kernel we're building
    Config=kernel-%{version}-%{_target_cpu}${Flavour:+-${Flavour}}.config
    DevelDir=/usr/src/kernels/%{KVERREL}${Flavour:+.${Flavour}}

    # When the bootable image is just the ELF kernel, strip it.
    # We already copy the unstripped file into the debuginfo package.
    if [ "$KernelImage" = vmlinux ]; then
      CopyKernel=cp_vmlinux
    else
      CopyKernel=cp
    fi

    KernelVer=%{version}-%{release}.%{_target_cpu}${Flavour:+.${Flavour}}
    echo BUILDING A KERNEL FOR ${Flavour} %{_target_cpu}...

    %if 0%{?stable_update}
    # make sure SUBLEVEL is incremented on a stable release.  Sigh 3.x.
    perl -p -i -e "s/^SUBLEVEL.*/SUBLEVEL = %{?stablerev}/" Makefile
    %endif

    # make sure EXTRAVERSION says what we want it to say
    perl -p -i -e "s/^EXTRAVERSION.*/EXTRAVERSION = -%{release}.%{_target_cpu}${Flavour:+.${Flavour}}/" Makefile

    # if pre-rc1 devel kernel, must fix up PATCHLEVEL for our versioning scheme
    %if !0%{?rcrev}
    %if 0%{?gitrev}
    perl -p -i -e 's/^PATCHLEVEL.*/PATCHLEVEL = %{upstream_sublevel}/' Makefile
    %endif
    %endif

    # and now to start the build process

    %{make} -s mrproper

    cp %{SOURCE11} .	# x509.genkey
    cp %{SOURCE12} .	# extra_certificates

    cp configs/$Config .config

    Arch=`head -1 .config | cut -b 3-`
    echo USING ARCH=$Arch

    %{make} -s ARCH=$Arch oldnoconfig >/dev/null
    %{make} -s ARCH=$Arch V=1 %{?_smp_mflags} $MakeTarget %{?sparse_mflags}
    %{make} -s ARCH=$Arch V=1 %{?_smp_mflags} modules %{?sparse_mflags} || exit 1

    # from f20 kernel.spec for aarch64; build dtb for now...
%ifarch aarch64
    %{make} -s ARCH=$Arch V=1 dtbs
    mkdir -p $RPM_BUILD_ROOT/%{image_install_path}/dtb-$KernelVer
    install -m 644 arch/$Arch/boot/dts/*/*.dtb $RPM_BUILD_ROOT/%{image_install_path}/dtb-$KernelVer/
    rm -f arch/$Arch/boot/dts/*/*.dtb
%endif

    # Start installing the results
%if %{with_debuginfo}
    mkdir -p $RPM_BUILD_ROOT%{debuginfodir}/boot
    mkdir -p $RPM_BUILD_ROOT%{debuginfodir}/%{image_install_path}
%endif
    mkdir -p $RPM_BUILD_ROOT/%{image_install_path}
    install -m 644 .config $RPM_BUILD_ROOT/boot/config-$KernelVer
    install -m 644 System.map $RPM_BUILD_ROOT/boot/System.map-$KernelVer

    # We estimate the size of the initramfs because rpm needs to take this size
    # into consideration when performing disk space calculations. (See bz #530778)
    dd if=/dev/zero of=$RPM_BUILD_ROOT/boot/initramfs-$KernelVer.img bs=1M count=20

    if [ -f arch/$Arch/boot/zImage.stub ]; then
      cp arch/$Arch/boot/zImage.stub $RPM_BUILD_ROOT/%{image_install_path}/zImage.stub-$KernelVer || :
    fi
# EFI SecureBoot signing, x86_64-only
%ifarch x86_64
    %pesign -s -i $KernelImage -o $KernelImage.signed -a %{SOURCE13} -c %{SOURCE14} -n redhatsecureboot003
    mv $KernelImage.signed $KernelImage
%endif
    $CopyKernel $KernelImage \
    		$RPM_BUILD_ROOT/%{image_install_path}/$InstallName-$KernelVer
    chmod 755 $RPM_BUILD_ROOT/%{image_install_path}/$InstallName-$KernelVer

    # hmac sign the kernel for FIPS
    echo "Creating hmac file: $RPM_BUILD_ROOT/%{image_install_path}/.vmlinuz-$KernelVer.hmac"
    ls -l $RPM_BUILD_ROOT/%{image_install_path}/$InstallName-$KernelVer
    sha512hmac $RPM_BUILD_ROOT/%{image_install_path}/$InstallName-$KernelVer | sed -e "s,$RPM_BUILD_ROOT,," > $RPM_BUILD_ROOT/%{image_install_path}/.vmlinuz-$KernelVer.hmac;

    mkdir -p $RPM_BUILD_ROOT/lib/modules/$KernelVer
    mkdir -p $RPM_BUILD_ROOT/lib/modules/$KernelVer/kernel
        # Override $(mod-fw) because we don't want it to install any firmware
        # we'll get it from the linux-firmware package and we don't want conflicts
        %{make} -s ARCH=$Arch INSTALL_MOD_PATH=$RPM_BUILD_ROOT modules_install KERNELRELEASE=$KernelVer mod-fw=
%ifarch %{vdso_arches}
    %{make} -s ARCH=$Arch INSTALL_MOD_PATH=$RPM_BUILD_ROOT vdso_install KERNELRELEASE=$KernelVer
    if [ ! -s ldconfig-kernel.conf ]; then
      echo > ldconfig-kernel.conf "\
# Placeholder file, no vDSO hwcap entries used in this kernel."
    fi
    %{__install} -D -m 444 ldconfig-kernel.conf \
        $RPM_BUILD_ROOT/etc/ld.so.conf.d/kernel-$KernelVer.conf
%endif

    # And save the headers/makefiles etc for building modules against
    #
    # This all looks scary, but the end result is supposed to be:
    # * all arch relevant include/ files
    # * all Makefile/Kconfig files
    # * all script/ files

    rm -f $RPM_BUILD_ROOT/lib/modules/$KernelVer/build
    rm -f $RPM_BUILD_ROOT/lib/modules/$KernelVer/source
    mkdir -p $RPM_BUILD_ROOT/lib/modules/$KernelVer/build
    (cd $RPM_BUILD_ROOT/lib/modules/$KernelVer ; ln -s build source)
    # dirs for additional modules per module-init-tools, kbuild/modules.txt
    mkdir -p $RPM_BUILD_ROOT/lib/modules/$KernelVer/extra
    mkdir -p $RPM_BUILD_ROOT/lib/modules/$KernelVer/updates
    # first copy everything
    cp --parents `find  -type f -name "Makefile*" -o -name "Kconfig*"` $RPM_BUILD_ROOT/lib/modules/$KernelVer/build
    cp Module.symvers $RPM_BUILD_ROOT/lib/modules/$KernelVer/build
    cp System.map $RPM_BUILD_ROOT/lib/modules/$KernelVer/build
    if [ -s Module.markers ]; then
      cp Module.markers $RPM_BUILD_ROOT/lib/modules/$KernelVer/build
    fi

%if %{with_kabichk}
    # create the kABI metadata for use in packaging
    # NOTENOTE: the name symvers is used by the rpm backend
    # NOTENOTE: to discover and run the /usr/lib/rpm/fileattrs/kabi.attr
    # NOTENOTE: script which dynamically adds exported kernel symbol
    # NOTENOTE: checksums to the rpm metadata provides list.
    # NOTENOTE: if you change the symvers name, update the backend too
    echo "**** GENERATING kernel ABI metadata ****"
    gzip -c9 < Module.symvers > $RPM_BUILD_ROOT/boot/symvers-$KernelVer.gz

    echo "**** kABI checking is enabled in kernel SPEC file. ****"
    chmod 0755 $RPM_SOURCE_DIR/check-kabi
    if [ -e $RPM_SOURCE_DIR/Module.kabi_%{_target_cpu}$Flavour ]; then
        cp $RPM_SOURCE_DIR/Module.kabi_%{_target_cpu}$Flavour $RPM_BUILD_ROOT/Module.kabi
        $RPM_SOURCE_DIR/check-kabi -k $RPM_BUILD_ROOT/Module.kabi -s Module.symvers || exit 1
        rm $RPM_BUILD_ROOT/Module.kabi # for now, don't keep it around.
    else
        echo "**** NOTE: Cannot find reference Module.kabi file. ****"
    fi
%endif %{with_kabichk}

    # then drop all but the needed Makefiles/Kconfig files
    rm -rf $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/Documentation
    rm -rf $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/scripts
    rm -rf $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/include
    cp .config $RPM_BUILD_ROOT/lib/modules/$KernelVer/build
    cp -a scripts $RPM_BUILD_ROOT/lib/modules/$KernelVer/build
    if [ -d arch/$Arch/scripts ]; then
      cp -a arch/$Arch/scripts $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/arch/%{_arch} || :
    fi
    if [ -f arch/$Arch/*lds ]; then
      cp -a arch/$Arch/*lds $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/arch/%{_arch}/ || :
    fi
    rm -f $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/scripts/*.o
    rm -f $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/scripts/*/*.o
%ifarch ppc64
    cp -a --parents arch/powerpc/lib/crtsavres.[So] $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/
%endif
    if [ -d arch/%{asmarch}/include ]; then
      cp -a --parents arch/%{asmarch}/include $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/
    fi
%ifarch aarch64
    cp -a --parents arch/arm/include/asm/xen $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/
%endif
    cp -a include $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/include

    # Make sure the Makefile and version.h have a matching timestamp so that
    # external modules can be built
    touch -r $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/Makefile $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/include/generated/uapi/linux/version.h
    touch -r $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/.config $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/include/generated/autoconf.h
    # Copy .config to include/config/auto.conf so "make prepare" is unnecessary.
    cp $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/.config $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/include/config/auto.conf

%if %{with_debuginfo}
    if test -s vmlinux.id; then
      cp vmlinux.id $RPM_BUILD_ROOT/lib/modules/$KernelVer/build/vmlinux.id
    else
      echo >&2 "*** ERROR *** no vmlinux build ID! ***"
      exit 1
    fi

    #
    # save the vmlinux file for kernel debugging into the kernel-debuginfo rpm
    #
    mkdir -p $RPM_BUILD_ROOT%{debuginfodir}/lib/modules/$KernelVer
    cp vmlinux $RPM_BUILD_ROOT%{debuginfodir}/lib/modules/$KernelVer
%endif

    find $RPM_BUILD_ROOT/lib/modules/$KernelVer -name "*.ko" -type f >modnames

    # mark modules executable so that strip-to-file can strip them
    xargs --no-run-if-empty chmod u+x < modnames

    # Generate a list of modules for block and networking.

    grep -F /drivers/ modnames | xargs --no-run-if-empty nm -upA |
    sed -n 's,^.*/\([^/]*\.ko\):  *U \(.*\)$,\1 \2,p' > drivers.undef

    collect_modules_list()
    {
      sed -r -n -e "s/^([^ ]+) \\.?($2)\$/\\1/p" drivers.undef |
      LC_ALL=C sort -u > $RPM_BUILD_ROOT/lib/modules/$KernelVer/modules.$1
      if [ ! -z "$3" ]; then
        sed -r -e "/^($3)\$/d" -i $RPM_BUILD_ROOT/lib/modules/$KernelVer/modules.$1
      fi
    }

    collect_modules_list networking \
    			 'register_netdev|ieee80211_register_hw|usbnet_probe|phy_driver_register|rt2x00(pci|usb)_probe|register_netdevice'
    collect_modules_list block \
			 'ata_scsi_ioctl|scsi_add_host|scsi_add_host_with_dma|blk_alloc_queue|blk_init_queue|register_mtd_blktrans|scsi_esp_register|scsi_register_device_handler|blk_queue_physical_block_size|ahci_platform_get_resources' 'pktcdvd.ko|dm-mod.ko'
    collect_modules_list drm \
    			 'drm_open|drm_init'
    collect_modules_list modesetting \
    			 'drm_crtc_init'

    # detect missing or incorrect license tags
    rm -f modinfo
    while read i
    do
      echo -n "${i#$RPM_BUILD_ROOT/lib/modules/$KernelVer/} " >> modinfo
      /sbin/modinfo -l $i >> modinfo
    done < modnames

    grep -E -v \
    	  'GPL( v2)?$|Dual BSD/GPL$|Dual MPL/GPL$|GPL and additional rights$' \
	  modinfo && exit 1

    rm -f modinfo modnames

    # Save off the .tmp_versions/ directory.  We'll use it in the
    # __debug_install_post macro below to sign the right things
    # Also save the signing keys so we actually sign the modules with the
    # right key.
%if %{signmodules}
    cp -r .tmp_versions .tmp_versions.sign${Flavour:+.${Flavour}}
    cp signing_key.priv signing_key.priv.sign${Flavour:+.${Flavour}}
    cp signing_key.x509 signing_key.x509.sign${Flavour:+.${Flavour}}
%endif

    # remove files that will be auto generated by depmod at rpm -i time
    for i in alias alias.bin builtin.bin ccwmap dep dep.bin ieee1394map inputmap isapnpmap ofmap pcimap seriomap symbols symbols.bin usbmap
    do
      rm -f $RPM_BUILD_ROOT/lib/modules/$KernelVer/modules.$i
    done

    # Move the devel headers out of the root file system
    mkdir -p $RPM_BUILD_ROOT/usr/src/kernels
    mv $RPM_BUILD_ROOT/lib/modules/$KernelVer/build $RPM_BUILD_ROOT/$DevelDir
    ln -sf $DevelDir $RPM_BUILD_ROOT/lib/modules/$KernelVer/build

    # prune junk from kernel-devel
    find $RPM_BUILD_ROOT/usr/src/kernels -name ".*.cmd" -exec rm -f {} \;
}

###
# DO it...
###

# prepare directories
rm -rf $RPM_BUILD_ROOT
mkdir -p $RPM_BUILD_ROOT/boot
mkdir -p $RPM_BUILD_ROOT%{_libexecdir}

cd linux-%{KVERREL}

%if %{with_default}
BuildKernel %make_target %kernel_image
%endif

%if %{with_debug}
BuildKernel %make_target %kernel_image debug
%endif

%global perf_make \
  make %{?_smp_mflags} -C tools/perf -s V=1 WERROR=0 NO_LIBUNWIND=1 HAVE_CPLUS_DEMANGLE=1 NO_GTK2=1 NO_LIBNUMA=1 NO_STRLCPY=1 prefix=%{_prefix}
%if %{with_perf}
# perf
%{perf_make} all
%{perf_make} man || %{doc_build_fail}
%endif

%if %{with_tools}
%ifarch %{cpupowerarchs}
# cpupower
# make sure version-gen.sh is executable.
chmod +x tools/power/cpupower/utils/version-gen.sh
%{make} %{?_smp_mflags} -C tools/power/cpupower CPUFREQ_BENCH=false
%ifarch x86_64
    pushd tools/power/cpupower/debug/x86_64
    make %{?_smp_mflags} centrino-decode powernow-k8-decode
    popd
%endif
%ifarch x86_64
   pushd tools/power/x86/x86_energy_perf_policy/
   make
   popd
   pushd tools/power/x86/turbostat
   make
   popd
%endif #turbostat/x86_energy_perf_policy
%endif
%endif

%if %{with_doc}
# Make the HTML and man pages.
make htmldocs mandocs || %{doc_build_fail}

# sometimes non-world-readable files sneak into the kernel source tree
chmod -R a=rX Documentation
find Documentation -type d | xargs chmod u+w
%endif

# In the modsign case, we do 3 things.  1) We check the "flavour" and hard
# code the value in the following invocations.  This is somewhat sub-optimal
# but we're doing this inside of an RPM macro and it isn't as easy as it
# could be because of that.  2) We restore the .tmp_versions/ directory from
# the one we saved off in BuildKernel above.  This is to make sure we're
# signing the modules we actually built/installed in that flavour.  3) We
# grab the arch and invoke 'make modules_sign' and the mod-extra-sign.sh
# commands to actually sign the modules.
#
# We have to do all of those things _after_ find-debuginfo runs, otherwise
# that will strip the signature off of the modules.
#
# Finally, pick a module at random and check that it's signed and fail the build
# if it isn't.

%define __modsign_install_post \
  if [ "%{signmodules}" -eq "1" ]; then \
  if [ "%{with_debug}" -ne "0" ]; then \
    Arch=`head -1 configs/kernel-%{version}-%{_target_cpu}-debug.config | cut -b 3-` \
    rm -rf .tmp_versions \
    mv .tmp_versions.sign.debug .tmp_versions \
    mv signing_key.priv.sign.debug signing_key.priv \
    mv signing_key.x509.sign.debug signing_key.x509 \
    %{modsign_cmd} $RPM_BUILD_ROOT/lib/modules/%{KVERREL}.debug || exit 1 \
  fi \
    if [ "%{with_default}" -ne "0" ]; then \
    Arch=`head -1 configs/kernel-%{version}-%{_target_cpu}.config | cut -b 3-` \
    rm -rf .tmp_versions \
    mv .tmp_versions.sign .tmp_versions \
    mv signing_key.priv.sign signing_key.priv \
    mv signing_key.x509.sign signing_key.x509 \
    %{modsign_cmd} $RPM_BUILD_ROOT/lib/modules/%{KVERREL} || exit 1 \
  fi \
  fi \
%{nil}

###
### Special hacks for debuginfo subpackages.
###

# This macro is used by %%install, so we must redefine it before that.
%define debug_package %{nil}

%if %{with_debuginfo}

%define __debug_install_post \
  /usr/lib/rpm/find-debuginfo.sh %{debuginfo_args} %{_builddir}/%{?buildsubdir}\
%{nil}

%ifnarch noarch
%global __debug_package 1
%files -f debugfiles.list -n kernel-debuginfo-common-%{_target_cpu}
%defattr(-,root,root)
%endif

%endif

#
# Disgusting hack alert! We need to ensure we sign modules *after* all
# invocations of strip occur, which is in __debug_install_post if
# find-debuginfo.sh runs, and __os_install_post if not.
#
%define __spec_install_post \
  %{?__debug_package:%{__debug_install_post}}\
  %{__arch_install_post}\
  %{__os_install_post}\
  %{__modsign_install_post}

###
### install
###

%install

cd linux-%{KVERREL}

%if %{with_doc}
docdir=$RPM_BUILD_ROOT%{_datadir}/doc/kernel-doc-%{rpmversion}
man9dir=$RPM_BUILD_ROOT%{_datadir}/man/man9

# copy the source over
mkdir -p $docdir
tar -f - --exclude=man --exclude='.*' -c Documentation | tar xf - -C $docdir

# Install man pages for the kernel API.
mkdir -p $man9dir
find Documentation/DocBook/man -name '*.9.gz' -print0 |
xargs -0 --no-run-if-empty %{__install} -m 444 -t $man9dir $m
ls $man9dir | grep -q '' || > $man9dir/BROKEN
%endif # with_doc

# We have to do the headers install before the tools install because the
# kernel headers_install will remove any header files in /usr/include that
# it doesn't install itself.

%if %{with_headers}
# Install kernel headers
%{make} ARCH=%{hdrarch} INSTALL_HDR_PATH=$RPM_BUILD_ROOT/usr headers_install

# Do headers_check but don't die if it fails.
%{make} ARCH=%{hdrarch} INSTALL_HDR_PATH=$RPM_BUILD_ROOT/usr headers_check \
     > hdrwarnings.txt || :
if grep -q exist hdrwarnings.txt; then
   sed s:^$RPM_BUILD_ROOT/usr/include/:: hdrwarnings.txt
   # Temporarily cause a build failure if header inconsistencies.
   # exit 1
fi

find $RPM_BUILD_ROOT/usr/include \
     \( -name .install -o -name .check -o \
     	-name ..install.cmd -o -name ..check.cmd \) | xargs rm -f

%endif

%if %{with_kernel_abi_whitelists}
# kabi directory
INSTALL_KABI_PATH=$RPM_BUILD_ROOT/lib/modules/kabi-rhel70
mkdir -p $INSTALL_KABI_PATH

# install kabi whitelists
cp %{SOURCE23} %{SOURCE24} %{SOURCE25} $INSTALL_KABI_PATH
%endif  # with_kernel_abi_whitelists

%if %{with_perf}
# perf tool binary and supporting scripts/binaries
%{perf_make} DESTDIR=$RPM_BUILD_ROOT install-bin try-install-man
#remove the 'trace' symlink
rm -f %{buildroot}%{_bindir}/trace

# perf-python extension
%{perf_make} DESTDIR=$RPM_BUILD_ROOT install-python_ext

# perf man pages (note: implicit rpm magic compresses them later)
%{perf_make} DESTDIR=$RPM_BUILD_ROOT install-man || %{doc_build_fail}
%endif

%if %{with_tools}
%ifarch %{cpupowerarchs}
make -C tools/power/cpupower DESTDIR=$RPM_BUILD_ROOT libdir=%{_libdir} mandir=%{_mandir} CPUFREQ_BENCH=false install
rm -f %{buildroot}%{_libdir}/*.{a,la}
%find_lang cpupower
mv cpupower.lang ../
%ifarch x86_64
    pushd tools/power/cpupower/debug/x86_64
    install -m755 centrino-decode %{buildroot}%{_bindir}/centrino-decode
    install -m755 powernow-k8-decode %{buildroot}%{_bindir}/powernow-k8-decode
    popd
%endif
chmod 0755 %{buildroot}%{_libdir}/libcpupower.so*
mkdir -p %{buildroot}%{_unitdir} %{buildroot}%{_sysconfdir}/sysconfig
install -m644 %{SOURCE2000} %{buildroot}%{_unitdir}/cpupower.service
install -m644 %{SOURCE2001} %{buildroot}%{_sysconfdir}/sysconfig/cpupower
%ifarch %{ix86} x86_64
   mkdir -p %{buildroot}%{_mandir}/man8
   pushd tools/power/x86/x86_energy_perf_policy
   make DESTDIR=%{buildroot} install
   popd
   pushd tools/power/x86/turbostat
   make DESTDIR=%{buildroot} install
   popd
%endif #turbostat/x86_energy_perf_policy
%endif

%endif

###
### clean
###

%clean
rm -rf $RPM_BUILD_ROOT

###
### scripts
###

%if %{with_tools}
%post -n kernel-tools
/sbin/ldconfig

%postun -n kernel-tools
/sbin/ldconfig
%endif

# This macro defines a %%posttrans script for a kernel package.
#	%%kernel_variant_posttrans [<subpackage>]
# More text can follow to go at the end of this variant's %%post.
#
%define kernel_variant_posttrans() \
%{expand:%%posttrans -n kernel%{?1:-%{1}}}\
%{_sbindir}/new-kernel-pkg --package kernel%{?-v:-%{-v*}} --mkinitrd --dracut --depmod --update %{KVERREL}%{?-v:.%{-v*}} || exit $?\
%{_sbindir}/new-kernel-pkg --package kernel%{?1:-%{1}} --rpmposttrans %{KVERREL}%{?1:.%{1}} || exit $?\
%{nil}

#
# This macro defines a %%post script for a kernel package and its devel package.
#	%%kernel_variant_post [-v <subpackage>]
# More text can follow to go at the end of this variant's %%post.
#
%define kernel_variant_post(v:) \
%{expand:%%kernel_variant_posttrans %{?-v*}}\
%{expand:%%post -n kernel%{?-v:-%{-v*}}}\
%{expand:\
%{_sbindir}/new-kernel-pkg --package kernel%{?-v:-%{-v*}} --install %{KVERREL}%{?-v:.%{-v*}} || exit $?\
}\
%{nil}

#
# This macro defines a %%preun script for a kernel package.
#	%%kernel_variant_preun <subpackage>
#
%define kernel_variant_preun() \
%{expand:%%preun -n kernel%{?1:-%{1}}}\
%{_sbindir}/new-kernel-pkg --rminitrd --rmmoddep --remove %{KVERREL}%{?1:.%{1}} || exit $?\
%{nil}

%kernel_variant_preun
%kernel_variant_post 

%kernel_variant_preun debug
%kernel_variant_post -v debug

if [ -x /sbin/ldconfig ]
then
    /sbin/ldconfig -X || exit $?
fi

###
### file lists
###

%if %{with_headers}
%files -n kernel-headers
%defattr(-,root,root)
/usr/include/*
%endif

# only some architecture builds need kernel-doc
%if %{with_doc}
%files -n kernel-doc
%defattr(-,root,root)
%{_datadir}/doc/kernel-doc-%{rpmversion}/Documentation/*
%dir %{_datadir}/doc/kernel-doc-%{rpmversion}/Documentation
%dir %{_datadir}/doc/kernel-doc-%{rpmversion}
%{_datadir}/man/man9/*
%endif

%if %{with_kernel_abi_whitelists}
%files -n kernel-abi-whitelists
%defattr(-,root,root,-)
/lib/modules/kabi-*
%endif

%if %{with_perf}
%files -n perf
%defattr(-,root,root)
%{_bindir}/perf
%dir %{_libexecdir}/perf-core
%{_libexecdir}/perf-core/*
%{_mandir}/man[1-8]/perf*
%{_sysconfdir}/bash_completion.d/perf

%files -n python-perf
%defattr(-,root,root)
%{python_sitearch}

%if %{with_debuginfo}
%files -f perf-debuginfo.list -n perf-debuginfo
%defattr(-,root,root)

%files -f python-perf-debuginfo.list -n python-perf-debuginfo
%defattr(-,root,root)
%endif
%endif # with_perf

%if %{with_tools}
%files -n kernel-tools -f cpupower.lang
%defattr(-,root,root)
%ifarch %{cpupowerarchs}
%{_bindir}/cpupower
%ifarch x86_64
%{_bindir}/centrino-decode
%{_bindir}/powernow-k8-decode
%endif
%{_unitdir}/cpupower.service
%{_mandir}/man[1-8]/cpupower*
%config(noreplace) %{_sysconfdir}/sysconfig/cpupower
%ifarch %{ix86} x86_64
%{_bindir}/x86_energy_perf_policy
%{_mandir}/man8/x86_energy_perf_policy*
%{_bindir}/turbostat
%{_mandir}/man8/turbostat*
%endif
%endif

%if %{with_debuginfo}
%files -f kernel-tools-debuginfo.list -n kernel-tools-debuginfo
%defattr(-,root,root)
%endif

%ifarch %{cpupowerarchs}
%files -n kernel-tools-libs
%defattr(-,root,root)
%{_libdir}/libcpupower.so.0
%{_libdir}/libcpupower.so.0.0.0

%files -n kernel-tools-libs-devel
%defattr(-,root,root)
%{_libdir}/libcpupower.so
%{_includedir}/cpufreq.h
%endif

%endif # with_tools

# This is %%{image_install_path} on an arch where that includes ELF files,
# or empty otherwise.
%define elf_image_install_path %{?kernel_image_elf:%{image_install_path}}

#
# This macro defines the %%files sections for a kernel package
# and its devel and debuginfo packages.
#	%%kernel_variant_files [-k vmlinux] <condition> <subpackage>
#
%define kernel_variant_files(k:) \
%if %{1}\
%{expand:%%files -n %{2}}\
%defattr(-,root,root)\
/%{image_install_path}/%{?-k:%{-k*}}%{!?-k:vmlinuz}-%{KVERREL}%{?3:.%{3}}\
/%{image_install_path}/.vmlinuz-%{KVERREL}%{?3:.%{3}}.hmac \
%ifarch aarch64\
/%{image_install_path}/dtb-%{KVERREL}%{?3:.%{3}} \
%endif\
%attr(600,root,root) /boot/System.map-%{KVERREL}%{?3:.%{3}}\
%if %{with_kabichk}\
/boot/symvers-%{KVERREL}%{?3:.%{3}}.gz\
%endif\
/boot/config-%{KVERREL}%{?3:.%{3}}\
%dir /lib/modules/%{KVERREL}%{?3:.%{3}}\
/lib/modules/%{KVERREL}%{?3:.%{3}}/kernel\
/lib/modules/%{KVERREL}%{?3:.%{3}}/build\
/lib/modules/%{KVERREL}%{?3:.%{3}}/source\
/lib/modules/%{KVERREL}%{?3:.%{3}}/extra\
/lib/modules/%{KVERREL}%{?3:.%{3}}/updates\
%ifarch %{vdso_arches}\
/lib/modules/%{KVERREL}%{?3:.%{3}}/vdso\
/etc/ld.so.conf.d/kernel-%{KVERREL}%{?3:.%{3}}.conf\
%endif\
/lib/modules/%{KVERREL}%{?3:.%{3}}/modules.*\
%ghost /boot/initramfs-%{KVERREL}%{?3:.%{3}}.img\
%{expand:%%files -n %{?2:%{2}-}devel}\
%defattr(-,root,root)\
/usr/src/kernels/%{KVERREL}%{?3:.%{3}}\
%if %{with_debuginfo}\
%ifnarch noarch\
%{expand:%%files -f debuginfo%{?3}.list -n %{?2:%{2}-}debuginfo}\
%defattr(-,root,root)\
%endif\
%endif\
%endif\
%{nil}

%kernel_variant_files %{with_default} kernel
%kernel_variant_files %{with_debug} kernel-debug debug

%changelog
* Wed Jun 10 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.79.aa7a]
- [redhat] build mellanox mlx4 drivers into the kernel (Mark Langsdorf) [1220581]
- ahci_xgene: set ATA_HORKAGE_NOLPM for all attached disks (Kyle McMartin) [1228573]

* Thu May 28 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.78.aa7a]
- CVE-2015-3339 kernel: race condition between chown() and execve() (Torez Smith) [1218641]

* Fri May 15 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.77.aa7a]
- xgene: msi: fix crash in dump-collection kernel (Mark Salter) [1220926]
- crashkernel: Allocate 2G memory for auto reservation (Pratyush Anand)
- [redhat] don't build kernel docs (Mark Langsdorf)

* Mon May 11 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.76.aa7a]
- CVE-2015-3636 ipv4: Missing sk_nulls_node_init() in ping_unhash(). (Yulong Pei) [1218112]
- arm64: add missing PAGE_ALIGN() to __dma_free_*coherent() (Dean Nelson) [1211906]
- DONOTUPSTREAM: arm64: smp_send_stop: increase CPU stop IPI timeout to 60 seconds (Jon Masters) [1218374]
- mm: page_alloc: revert inadvertent !__GFP_FS retry behavior change (Don Dutile) [1206235]
- arm64: move kdump memory init into arm64_memblock_init() (Mark Salter) [1219838]
- arm64: support ACPI tables outside of kernel RAM (Mark Salter) [1219838]
- arm64: respect mem= for EFI (Mark Salter) [1219838]
- ACPI: update acpi_os_ioremap for arm64 (Mark Salter) [1219838]
- Add CONFIG_KEXEC_AUTO_RESERVE into generic config (Pratyush Anand) [1216287]
- crashkernel auto reservation code for ARM64 (Pratyush Anand) [1216287]
- forward port crashkernel auto reservation code (Pratyush Anand) [1216287]

* Wed Apr 29 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.75.aa7a]
- mlx4_en: Disbale GRO for incoming loopback/selftest packets (Yulong Pei) [1210603]
- arm64: KVM: Add CPU hyp mode re-initialization to complement KVM CPU reset (Wei Huang) [1169828]

* Mon Apr 27 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.74.aa7a]
- config: increase CONFIG_CMA_SIZE_MBYTES from 16 to 64MB (Jon Masters) [1201885]
- DO NOT UPSTREAM PCI: X-Gene1: Add ACPI MSI support (Jon Masters) [1201885]
- PCI: X-Gene: Add the MAINTAINERS entry for APM X-Gene v1 PCIe MSI driver (Jon Masters) [1201885]
- arm64: dts: Add the device tree entry for the APM X-Gene PCIe MSI node (Jon Masters) [1201885]
- PCI: X-Gene: Add the APM X-Gene v1 PCIe MSI/MSIX termination driver (Jon Masters) [1201885]
- documentation: dts: Add the device tree binding for APM X-Gene v1 PCIe MSI device tree node (Jon Masters) [1201885]
- KVM: arm/arm64: check IRQ number on userland injection (Wei Huang) [1210813]
- arm64: kexec: Fix relocate_new_kernel when CONFIG_DEBUG_RODATA is enabled (Pratyush Anand) [1215041]
- arm64: kexec: Remove arm64_kexec_dtb_addr refrences (Pratyush Anand) [1215036]
- : Disable CONFIG_DEBUG_RODATA for kdump to work (Pratyush Anand) [1215090]

* Wed Apr 22 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.73.aa7a]
- CVE-2015-2922 kernel: denial of service (DoS) attack against IPv6 network stacks due to improper handling of Router Advertisements (Mark Salter)
- CVE-2015-2686 kernel: sys_sendto/sys_recvfrom does not validate the user provided ubuf pointer (Mark Salter)
- arm64: redhat: Lower NR_CPUS from 4096 to 64 (Don Dutile)
- arm64: default CPUMASK_OFFSTACK for SMP (Don Dutile)
- arm64: topology: Correct core_id calculation (Don Dutile)
- Undo revert of "ahci_xgene: Skip the PHY and clock initialization if already configured by the firmware." (Kyle McMartin)
- drivers: net: xgene: Add shutdown function (Mark Salter) [1203109]
- arm64: add smp spin-table cpu hotplug support for X-Gene platform (Mark Salter) [1209589]
- Add CRASH_DUMP into generic config (Pratyush Anand)
- arm64: use ioremap_cache in copy_oldmem_page (Pratyush Anand)
- arm64/kdump: Find free area for crash kernel memory (Pratyush Anand)
- arm: kvm: add stub implementation for kvm_cpu_reset() (Pratyush Anand)
- arm64: kvm: add cpu reset at module exit (Pratyush Anand)
- arm64: kvm: add cpu reset hook for cpu hotplug (Pratyush Anand)
- arm64: kvm: allow EL2 context to be reset on shutdown (Pratyush Anand)
- arm64: kvm: add a cpu tear-down function (Pratyush Anand)
- arm64: add kdump support (Pratyush Anand)
- arm64: kdump: do not go into EL2 before starting a crash dump kernel (Pratyush Anand)
- arm64: kdump: implement machine_crash_shutdown() (Pratyush Anand)
- arm64: kdump: reserve memory for crash dump kernel (Pratyush Anand)
- arm64/kexec: Add pr_devel output (Pratyush Anand)
- arm64/kexec: Add core kexec support (Pratyush Anand)
- arm64: Add EL2 switch to soft_restart (Pratyush Anand)
- arm64: Add new hcall HVC_CALL_FUNC (Pratyush Anand)
- arm64: Convert hcalls to use HVC immediate value (Pratyush Anand)
- arm64: Fold proc-macros.S into assembler.h (Pratyush Anand)
- kexec: add IND_FLAGS macro (Pratyush Anand)
- kexec: add bit definitions for kimage entry flags (Pratyush Anand)
- kexec: simplify conditional (Pratyush Anand)
- kexec: Fix make headers_check (Pratyush Anand)
- arm64: guard asm/assembler.h against multiple inclusions (Pratyush Anand)
- arm64: kvm: decode ESR_ELx.EC when reporting exceptions (Pratyush Anand)
- arm64: kvm: remove ESR_EL2_* macros (Pratyush Anand)
- arm64: remove ESR_EL1_* macros (Pratyush Anand)
- arm64: kvm: move to ESR_ELx macros (Pratyush Anand)
- arm64: decode ESR_ELx.EC when reporting exceptions (Pratyush Anand)
- arm64: move to ESR_ELx macros (Pratyush Anand)
- arm64: introduce common ESR_ELx_* definitions (Pratyush Anand)
- arm64/efi: move virtmap init to early initcall (Pratyush Anand)
- arm64: add better page protections to arm64 (Pratyush Anand)
- arm64/efi: handle potential failure to remap memory map (Pratyush Anand)
- arm64/efi: remove idmap manipulations from UEFI code (Pratyush Anand)
- arm64/efi: remove free_boot_services() and friends (Pratyush Anand)
- arm64/efi: move SetVirtualAddressMap() to UEFI stub (Pratyush Anand)
- arm64/efi: set EFI_ALLOC_ALIGN to 64 KB (Pratyush Anand)
- efi: efistub: allow allocation alignment larger than EFI_PAGE_SIZE (Pratyush Anand)
- efi: split off remapping code from efi_config_init() (Pratyush Anand)
- arm64/mm: add create_pgd_mapping() to create private page tables (Pratyush Anand)
- arm64/mm: add explicit struct_mm argument to __create_mapping() (Pratyush Anand)

* Fri Mar 20 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.72.aa7a]
- arm64: acpi: fix acpi_register_gsi() for shared interrupts (Mark Salter) [1199662]

* Fri Mar 13 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.71.aa7a]
- Revert "delete me: turn off debug builds during scratch tests" (Mark Langsdorf)

* Fri Mar 13 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.70.aa7a]
- delete me: turn off debug builds during scratch tests (Mark Langsdorf)
- Increase NR_CPUS from 8 to 4096 for RHELSA (Don Dutile) [1189951]
- drivers: net: xgene: fix new firmware backward compatibility with older driver (Mark Langsdorf) [1189258]
- dtb: change binding name to match with newer firmware DT (Mark Langsdorf) [1189258]
- Documentation: dts: Update compatible field description for APM X-Gene (Mark Langsdorf) [1189258]
- ftrace: Fix en(dis)able graph caller when en(dis)abling record via sysctl (Pratyush Anand) [1198945]
- arm64: Invalidate the TLB corresponding to intermediate page table levels (Jon Masters) [1189225]

* Mon Mar 02 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.69.aa7a]
- amd-xgbe-phy: PHY KX/KR mode differences (Don Dutile) [1197214]
- amd-xgbe: Check per channel DMA interrupt use in main ISR (Dean Nelson) [1193233]
- amd-xgbe: Set RSS enablement based on hardware features (Dean Nelson) [1193233]
- amd-xgbe: Adjust for zero-based traffic class count (Dean Nelson) [1193233]
- amd-xgbe-phy-a0: fixup auto-negotiation even if ACPI is disabled (Mark Langsdorf)
- uprobe: Add uprobe_pre/post_sstep_notifier to NOKPROBE_SYMBOL (Pratyush Anand) [963432]
- ARM64: Add symbols in NOKPROBE_SYMBOL (Pratyush Anand) [963432]
- ARM64: Add uprobe support (Pratyush Anand) [963432]
- ARM64: rename enum debug_el to enum debug_elx to fix "wrong kind of tag" (Pratyush Anand) [963432]
- ARM64: Handle TRAP_BRKPT for user mode as well (Pratyush Anand) [963432]
- ARM64: Handle TRAP_HWBRKPT for user mode as well (Pratyush Anand) [963432]
- ARM64: Re-factor flush_ptrace_access (Pratyush Anand) [963432]
- ARM64: Add helper for link pointer (Pratyush Anand) [963432]
- ARM64: include asm-generic/ptrace.h in asm/ptrace.h (Pratyush Anand) [963432]
- ARM64: fix kgdb_step_brk_fn to ignore other's exception (Pratyush Anand) [963432]
- ARM64: kprobe: Make prepare and handler function struct kprobe independent (Pratyush Anand) [963432]
- kprobes: Add arm64 case in kprobe example module (Pratyush Anand) [963432]
- arm64: Add kernel return probes support (kretprobes) (Pratyush Anand) [963432]
- arm64: Kprobes instruction simulation support (Pratyush Anand) [963432]
- arm64: Kprobes with single stepping support (Pratyush Anand) [963432]
- arm64: Add more test functions to insn.c (Pratyush Anand) [963432]
- arm64: Add HAVE_REGS_AND_STACK_ACCESS_API feature (Pratyush Anand) [963432]
- kvm: update_memslots: clean flags for invalid memslots (Andrew Jones)
- arm64: don't state topo is unsupported if !acpi (Don Dutile) [1186788]
- xfs: only trace buffer items if they exist (Pratyush Anand) [1186517]
- arm64: Change 'Call trace' to 'Call Trace' for dump tools (Don Dutile) [1189098]
- ata: ahci_platform: Add MODULE_DEVICE_TABLE for ACPI matching (Mark Salter) [1155279]
- arm64: ignore ACPI PCI consumer _CRS resources (Mark Salter) [1195798]
- tty/console: use SPCR table to define console (Torez Smith) [1179422]
- serial: amba-pl011: Kickstart TX by explicit FIFO fill (Torez Smith) [1179422]
- drivers: PL011: add support for the ARM SBSA generic UART (Torez Smith) [1179422]
- drivers: PL011: allow to supply fixed option string (Torez Smith) [1179422]
- drivers: PL011: allow avoiding UART enabling/disabling (Torez Smith) [1179422]
- drivers: PL011: move cts_event workaround into separate function (Torez Smith) [1178422 1179422]
- drivers: PL011: replace UART_MIS reading with _RIS & _IMSC (Torez Smith) [1179422]
- drivers: PL011: refactor pl011_probe() (Torez Smith) [1179422]
- drivers: PL011: refactor pl011_set_termios() (Torez Smith) [1179422]
- drivers: PL011: refactor pl011_shutdown() (Torez Smith) [1179422]
- drivers: PL011: refactor pl011_startup() (Torez Smith) [1179422]
- drivers: PL011: avoid potential unregister_driver call (Torez Smith) [1179422]
- Revert "tty/pl011: make ttyAMA0 the active console device" (Torez Smith) [1179422]
- Revert "arm64: avoid need for console= to enable serial console" (Torez Smith) [1179422]
- Revert "tty: SBSA compatible UART" (Torez Smith) [1179422]
- Revert "tty/sbsauart: make ttySBSA the active console device" (Torez Smith) [1179422]
- firmware: dmi-sysfs: Add SMBIOS entry point area attribute (Mark Salter) [1188382]
- ARM64: gic: Do not allow bypass FIQ signals to reach to processor (Pratyush Anand) [1179954]
- kernel-aarch64.spec: disable noarch kernel-doc (Kyle McMartin)
- remove all uses of {name} in kernel-aarch64.spec.template (Mark Langsdorf) [1195790]

* Wed Feb 18 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.68.aa7a]
- update to 3.19 (Mark Langsdorf)
- kernel-aarch64.spec: implement seperate binary and src rpm names (Mark Langsdorf)
- Rename kernel.spec.template to kernel-aarch64.spec.template (Mark Langsdorf)
- Change extension to aa7a (Mark Langsdorf)
- remove legacy/non-server compile options for arm64 (Mark Langsdorf)
- [redhat] Add and modify redhat configs for 3.19 (Don Dutile)
- DO NOT UPSTREAM: amd-xgbe-phy-a0: Support auto-negotiation on early firmware (Mark Langsdorf) [1186045]
- amd-xgbe-phy: Allow certain PHY settings to be set by UEFI ("Lendacky, Thomas")
- amd-xgbe: Add ACPI support ("Lendacky, Thomas")
- amd-xgbe-phy: Use the proper auto-negotiation XNP registers ("Lendacky, Thomas")
- amd-xgbe-phy: Properly support the FEC auto-negotiation ("Lendacky, Thomas")
- amd-xgbe-phy: Change auto-negotiation logic ("Lendacky, Thomas")
- amd-xgbe: Remove need for Tx path spinlock ("Lendacky, Thomas")
- amd-xgbe: Simplify the Rx desciptor ring tracking ("Lendacky, Thomas")
- amd-xgbe: Clear all state during a device restart ("Lendacky, Thomas")
- amd-xgbe-phy: On suspend, save CTRL1 reg for use on resume ("Lendacky, Thomas")
- amd-xgbe: Add check to be sure amd-xgbe-phy driver is used ("Lendacky, Thomas")
- amd-xgbe-phy: Checkpatch fixes ("Lendacky, Thomas")
- amd-xgbe: Checkpatch fixes ("Lendacky, Thomas")
- Add the amd-xgbe/amd-xgbe-phy B0 driver (Tom Lendacky) [https://bugzilla.redhat.com/show_bug.cgi?id=1184186]
- Prepare for co-existence of the A0 and B0 driver versions (Tom Lendacky) [https://bugzilla.redhat.com/show_bug.cgi?id=1184186]
- Move A0 driver up to current level (Tom Lendacky) [https://bugzilla.redhat.com/show_bug.cgi?id=1184186]
- Make the current amd-xgbe/amd-xgbe-phy the A0 version (Tom Lendacky) [https://bugzilla.redhat.com/show_bug.cgi?id=1184186]
- amd-xgbe: AMD 10GbE driver APCI support for A0 (Mark Langsdorf) [1144125]
- drivers: net: AMD Seattle XGBE PHY support for A0 silicon (Mark Langsdorf) [1130898]
- drivers: net: AMD Seattle XGBE 10GbE support for A0 silicon (Mark Langsdorf) [1130898]
- ahci_xgene: Implement the workaround to support PMP enumeration and discovery. (Suman Tripathi)
- ahci_xgene: Implement the xgene_ahci_poll_reg_val to support PMP. (Suman Tripathi)
- ahci_xgene: Fix the DMA state machine lockup for the ATA_CMD_PACKET PIO mode command. (Suman Tripathi)
- xgene/net/acpi: don't misreport PHY as compliant with IEEE 802.3 clause 45 (Laszlo Ersek) [1177548]
- arm64: add smp parking protocol cpu hotplug support for X-Gene platform (Mark Langsdorf) [1175864]
- drivers: net: xgene: Add SGMII based 1GbE support (Mark Langsdorf) [1152275]
- drivers: net: xgene: Preparing for adding SGMII based 1GbE (Mark Langsdorf) [1152275]
- drivers: net: xgene: Add 10GbE support (Mark Langsdorf) [1152275]
- drivers: net: xgene: Preparing for adding 10GbE support (Mark Langsdorf) [1152275]
- arm64: remove wfe in arm64 spinlock to workaround Xgene Ax silicon bug (Don Dutile) [1081562]
- xgene/net/acpi: support acpi probing in xgene network driver (Mark Langsdorf) [1144126]
- Revert "ahci_xgene: Skip the PHY and clock initialization if already configured by the firmware." (Donald Dutile)
- sata/xgene: support acpi probing (Mark Salter) [1144036]
- xgene: add support for ACPI-probed serial port (Donald Dutile) [1144036]
- ata: ahci_platform: Add ACPI support for AMD Seattle SATA controller (Mark Salter) [1144036]
- xgene: remove rtc entries in dtb (Mark Langsdorf)
- Mustang dtb: support both old and new enet and sata nodes (Mark Langsdorf)
- ahci_xgene: add errata workaround for ATA_CMD_SMART (Donald Dutile)
- pmu: Adding support for Xgene PMUs (Mark Langsdorf) [1079110]
- Change POWER_RESET_XGENE to POWER_RESET_SYSCON (Don Dutile) [1065469]
- arm64: Select reboot driver for X-Gene platform (Don Dutile) [1065469]
- arm64: dts: Add X-Gene reboot driver dts node (Mark Langsdorf) [1065469]
- power: reset: Remove X-Gene reboot driver (Mark Langsdorf) [1065469]
- power: reset: Add generic SYSCON register mapped reset (Mark Langsdorf) [1065469]
- arm64: boot: dts: Add DTS entries for APM X-Gene SoC Queue Manager/Traffic Manager (Donald Dutile) [https://bugzilla.redhat.com/show_bug.cgi?id=1056211]
- arm64: fix mustang cpu-release-addr (Mark Salter) [https://bugzilla.redhat.com/show_bug.cgi?id=1058953]
- doc: Add documentation for APM X-Gene SoC Queue Manager/Traffic Manager DTS (Mark Salter)
- virtio-mmio: add ACPI probing (Don Dutile) [1093352]
- net: smc91x: add ACPI probing support (Mark Langsdorf) [1093352]
- add support for ACPI identification to xhci-platform (Mark Langsdorf) [1080659]
- make xhci platform driver use 64 bit or 32 bit DMA (Mark Langsdorf) [1080659]
- DO NOT UPSTREAM: redhat: arm64: topology: Adjust sysfs topology (Don Dutile) [1056268 1127292]
- tty/pl011: make ttyAMA0 the active console device (Mark Salter) [1166855]
- tty/sbsauart: make ttySBSA the active console device (Mark Salter) [1164335]
- arm64: avoid need for console= to enable serial console (Mark Salter) [1148461]
- tty: SBSA compatible UART (Mark Salter) [1144036]
- arm/arm64: KVM: Optimize handling of Access Flag faults (Andrew Jones)
- arm/arm64: KVM: Implement Stage-2 page aging (Andrew Jones)
- arm/arm64: KVM: Allow handle_hva_to_gpa to return a value (Andrew Jones)
- arm/arm64: KVM: add tracing support for arm64 exit handler (Wei Huang) [1169825]
- arm64: kvm: Remove acadia_kvm_acpi setting to enable KVM under ACPI (Mark Langsdorf) [1160383]
- KVM/ACPI: Enable ACPI support for KVM virt GIC (Mark Langsdorf) [1144036]
- KVM/ACPI: Enable ACPI support for virt arch timer (Wei Huang) [1144036]
- arm64: kvm: Change vgic resource size error to info (Donald Dutile)
- Fix arm64 compilation error in PNP code (Mark Salter) [1144036]
- arm64: use EFI as last resort for reboot and poweroff (Mark Langsdorf) [1129352]
- arm64: add sev to parking protocol (Mark Salter) [1144130]
- arm64: add parking protocol support (Mark Langsdorf) [1144036]
- arm/arm64: DT: Fix GICv2 CPU interface size (Don Dutile)
- arm: amba: of_platform_populate try deferred devices again (Andrew Jones) [963483]
- arm64: Change rtc-efi from module to always built-in (Don Dutile) [1080178]
- arm64: don't set READ_IMPLIES_EXEC for EM_AARCH64 ELF objects (Kyle McMartin) [1085528]
- acpi: fix arm64 acpi_register_gsi() (Mark Salter) [1185078]
- DO NOT UPSTREAM - pci/xgene: Provide fixup for ACPI MCFG support (Mark Salter) [1185078]
- DO NOT UPSTREAM - provide hook for MCFG fixups (Mark Salter) [1185078]
- arm64/pci/acpi: initial support for ACPI probing of PCI (Mark Salter) [1185078]
- pci, acpi: Share ACPI PCI config space accessors. (Mark Salter) [1185078]
- x86, acpi, pci: mmconfig_64.c becomes default implementation for arch agnostic low-level direct PCI config space accessors via MMCONFIG. (Mark Salter) [1185078]
- x86, acpi, pci: mmconfig_{32, 64}.c code refactoring - remove code duplication. (Mark Salter) [1185078]
- x86, acpi, pci: Move PCI config space accessors. (Mark Salter) [1185078]
- x86, acpi, pci: Move arch-agnostic MMCFG code out of arch/x86/ directory (Mark Salter) [1185078]
- x86, acpi, pci: Reorder logic of pci_mmconfig_insert() function (Mark Salter) [1185078]
- DO NOT UPSTREAM YET: Clean up GIC irq domain for ACPI (Mark Salter) [1185078]
- DO NOT UPSTREAM YET: Introducing ACPI support for GICv2m (Mark Salter) [1185078]
- PCI/MSI: Drop domain field from msi_controller (Mark Salter) [1185078]
- irqchip: gicv3-its: Get rid of struct msi_controller (Mark Salter) [1185078]
- irqchip: GICv2m: Get rid of struct msi_controller (Mark Salter) [1185078]
- PCI/MSI: Let pci_msi_get_domain use struct device's msi_domain (Mark Salter) [1185078]
- PCI/MSI: of: Allow msi_domain lookup using the PHB node (Mark Salter) [1185078]
- PCI/MSI: of: Add support for OF-provided msi_domain (Mark Salter) [1185078]
- PCI/MSI: Add hooks to populate the msi_domain field (Mark Salter) [1185078]
- device core: Introduce per-device MSI domain pointer (Mark Salter) [1185078]
- arm64: fix _CCA handling for ACPI (Mark Langsdorf) [1165237]
- arm64/pci: fix dma coherency inheritance for PCI devices (Mark Langsdorf) [1144172]
- arm64/perf: add ACPI support (Mark Salter) [1152120]
- acpi: add utility to test for device dma coherency (Mark Salter) [1144036]
- acpi: add arm to the platforms that use ioremap (Mark Salter) [1075801]
- iommu/arm-smmu: fix NULL dereference with ACPI PCI devices (Mark Langsdorf) [1163947]
- acpi: fix acpi_os_ioremap for arm64 (Donald Dutile) [1075801]
- crash: enable /dev/crash driver (Mark Langsdorf) [1077329]
- arm64/acpi: set ACPI enabled by default (Mark Salter) [1163947]
- acpi/arm64: remove EXPERT dependency (Mark Salter) [1163947]
- Documentation: ACPI for ARM64 (Mark Salter) [1185078]
- ARM64 / ACPI: Enable ARM64 in Kconfig (Mark Salter) [1185078]
- ARM64 / ACPI: Select ACPI_REDUCED_HARDWARE_ONLY if ACPI is enabled on ARM64 (Mark Salter) [1185078]
- ARM64 / ACPI: Parse GTDT to initialize arch timer (Mark Salter) [1185078]
- ARM64 / ACPI: Add GICv2 specific ACPI boot support (Mark Salter) [1185078]
- ARM64 / ACPI: Introduce ACPI_IRQ_MODEL_GIC and register device's gsi (Mark Salter) [1185078]
- ACPI / processor: Make it possible to get CPU hardware ID via GICC (Mark Salter) [1185078]
- ARM64 / ACPI: Parse MADT for SMP initialization (Mark Salter) [1185078]
- ACPI / table: Print GIC information when MADT is parsed (Mark Salter) [1185078]
- ARM64 / ACPI: Get PSCI flags in FADT for PSCI init (Mark Salter) [1185078]
- ARM64 / ACPI: Disable ACPI if FADT revision is less than 5.1 (Mark Salter) [1185078]
- ARM64 / ACPI: Make PCI optional for ACPI on ARM64 (Mark Salter) [1185078]
- ARM64 / ACPI: If we chose to boot from acpi then disable FDT (Mark Salter) [1185078]
- ARM64 / ACPI: Introduce early_param for "acpi" and pass acpi=force to enable ACPI (Mark Langsdorf)
- ARM64 / ACPI: Introduce sleep-arm.c (Mark Salter) [1185078]
- ARM64 / ACPI: Get RSDP and ACPI boot-time tables (Mark Salter) [1185078]
- arm64: allow late use of early_ioremap (Mark Salter) [1185078]
- acadia: Remove old acadia cruft for ACPI rebase (Mark Langsdorf)
- acadia: rm arch/arm64/kernel/acpi.c for ACPI refresh (Mark Langsdorf)
- ARM64 / ACPI: Introduce some PCI functions when PCI is enabled (Mark Langsdorf) [1144036]
- arm64: modify acpi hw reduced support in kconfig (Mark Langsdorf) [1058514]
- [debuginfo] enable generation (Donald Dutile)
- [redhat] Import redhat/ subdirectory (Mark Langsdorf)
- Linux 3.19 (Linus Torvalds)
- Linux 3.19-rc7 (Linus Torvalds)
- sched: don't cause task state changes in nested sleep debugging (Linus Torvalds)
- arc: mm: Fix build failure (Guenter Roeck)
- vm: make stack guard page errors return VM_FAULT_SIGSEGV rather than SIGBUS (Linus Torvalds)
- vm: add VM_FAULT_SIGSEGV handling support (Linus Torvalds)
- Linux 3.19-rc6 (Linus Torvalds)

* Mon Feb 02 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.rc5.67.aa7a]
- kernel-aarch64.spec: implement seperate binary and src rpm names (Kyle McMartin)

* Thu Jan 29 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.rc5.66.aa7a]
- [redhat] Use kernel-aarch64 only for srpm name (Mark Langsdorf)

* Wed Jan 28 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.rc5.65.aa7a]
- [redhat] Further rename work (Mark Langsdorf)

* Wed Jan 28 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.rc5.64.aa7a]
- [redhat] use kernel in scripts, not kernel-arch64 (Mark Langsdorf)

* Wed Jan 28 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.rc5.63.aa7a]
- [redhat] change redhat/git/files to new kernel spec name (Mark Langsdorf)

* Wed Jan 28 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.rc5.62.aa7a]
- [redhat] kernel-3.19.0-0.rc5.61.aa7a (Mark Langsdorf)
- [redhat] kernel-3.19.0-0.rc5.60.aa7a (Mark Langsdorf)
- [redhat] change references in rhpkg/Makefile (Mark Langsdorf)

* Mon Jan 26 2015 Mark Langsdorf <mlangsdo@redhat.com> [3.19.0-0.rc5.58.aa7a]
- arm/arm64: KVM: Optimize handling of Access Flag faults (Andrew Jones)
- arm/arm64: KVM: Implement Stage-2 page aging (Andrew Jones)
- arm/arm64: KVM: Allow handle_hva_to_gpa to return a value (Andrew Jones)
- arm/arm64: KVM: Use kernel mapping to perform invalidation on page fault (Andrew Jones)
- arm/arm64: KVM: Invalidate data cache on unmap (Andrew Jones)
- arm/arm64: KVM: Use set/way op trapping to track the state of the caches (Andrew Jones)
- DO NOT UPSTREAM: redhat: arm64: topology: Adjust sysfs topology (Don Dutile) [1056268 1127292]
- drivers: net: xgene: fix: Out of order descriptor bytes read (Mark Langsdorf)
- DO NOT UPSTREAM: make autonegotiation backwards compatible (Thomas Lendacky)
- arm/arm64: KVM: add tracing support for arm64 exit handler (Wei Huang) [1169825]
- amd-xgbe-phy: Allow certain PHY settings to be set by UEFI ("Lendacky, Thomas")
- amd-xgbe: Add ACPI support ("Lendacky, Thomas")
- amd-xgbe-phy: Use the proper auto-negotiation XNP registers ("Lendacky, Thomas")
- amd-xgbe-phy: Properly support the FEC auto-negotiation ("Lendacky, Thomas")
- amd-xgbe-phy: Change auto-negotiation logic ("Lendacky, Thomas")
- amd-xgbe: Remove need for Tx path spinlock ("Lendacky, Thomas")
- amd-xgbe: Simplify the Rx desciptor ring tracking ("Lendacky, Thomas")
- amd-xgbe: Clear all state during a device restart ("Lendacky, Thomas")
- amd-xgbe-phy: On suspend, save CTRL1 reg for use on resume ("Lendacky, Thomas")
- amd-xgbe: Add check to be sure amd-xgbe-phy driver is used ("Lendacky, Thomas")
- amd-xgbe-phy: Checkpatch fixes ("Lendacky, Thomas")
- amd-xgbe: Checkpatch fixes ("Lendacky, Thomas")
- Add the amd-xgbe/amd-xgbe-phy B0 driver (Tom Lendacky) [https://bugzilla.redhat.com/show_bug.cgi?id=1184186]
- Prepare for co-existence of the A0 and B0 driver versions (Tom Lendacky) [https://bugzilla.redhat.com/show_bug.cgi?id=1184186]
- Move A0 driver up to current level (Tom Lendacky) [https://bugzilla.redhat.com/show_bug.cgi?id=1184186]
- Make the current amd-xgbe/amd-xgbe-phy the A0 version (Tom Lendacky) [https://bugzilla.redhat.com/show_bug.cgi?id=1184186]
- Change extension to aa7a (Mark Langsdorf)
- rebase to 3.19-rc5 (Mark Langsdorf)
- kernel-3.19.0-0.rc4.57.sa2 (Mark Langsdorf)
- rebase to 3.19-rc4 (Mark Langsdorf)
- ahci_xgene: Implement the workaround to support PMP enumeration and discovery. (Suman Tripathi)
- ahci_xgene: Implement the xgene_ahci_poll_reg_val to support PMP. (Suman Tripathi)
- ahci_xgene: Fix the DMA state machine lockup for the ATA_CMD_PACKET PIO mode command. (Suman Tripathi)
- ahci_xgene: Fix the endianess issue in APM X-Gene SoC AHCI SATA controller driver. (Suman Tripathi)
- kernel-3.18.0-0.55.sa2 (Mark Langsdorf)
- enable ACPI_DEBUG in .debug builds (Mark Langsdorf)
- xgene/net/acpi: don't misreport PHY as compliant with IEEE 802.3 clause 45 (Laszlo Ersek) [1177548]
- arm64: add smp parking protocol cpu hotplug support for X-Gene platform (Mark Langsdorf) [1175864]
- add PL061 support (Mark Langsdorf)
- kernel-3.18.0-0.54.sa2 (Mark Langsdorf)
- Add SPI support for Seattle MMC controller (Mark Langsdorf)
- redhat/kernel.spec: signmodules and update x509.genkey name (Kyle McMartin) [1167992]
- remove legacy/non-server compile options for arm64 (Mark Langsdorf)
- rebase to 3.18 (Mark Langsdorf)
- kernel-3.17.3-0.53.sa2 (Donald Dutile)
- [redhat] kernel-3.17.3-0.52.sa2 (Donald Dutile)
- drivers: net: xgene: Add SGMII based 1GbE support (Mark Langsdorf) [1152275]
- drivers: net: xgene: Preparing for adding SGMII based 1GbE (Mark Langsdorf) [1152275]
- drivers: net: xgene: Add 10GbE support (Mark Langsdorf) [1152275]
- drivers: net: xgene: Preparing for adding 10GbE support (Mark Langsdorf) [1152275]
- redhat/config-arm64-redhat: make LOG_BUF_SHIFT bigger (Kyle McMartin) [1166262]
- tty/pl011: make ttyAMA0 the active console device (Mark Salter) [1166855]
- arm64: kvm: Remove acadia_kvm_acpi setting to enable KVM under ACPI (Mark Langsdorf) [1160383]
- tty/sbsauart: make ttySBSA the active console device (Mark Salter) [1164335]
- configs: add DMI configs for arm64 (Mark Salter) [1165234]
- arm64: fix _CCA handling for ACPI (Mark Langsdorf) [1165237]
- add CONFIG_USB_XHCI_PLATFORM to default configs (Mark Langsdorf) [1080659]
- add support for ACPI identification to xhci-platform (Mark Langsdorf) [1080659]
- make xhci platform driver use 64 bit or 32 bit DMA (Mark Langsdorf) [1080659]
- redhat/config: disable CONFIG_DEBUG_VM (Kyle McMartin) [1163945]
- arm64: remove wfe in arm64 spinlock to workaround Xgene Ax silicon bug (Don Dutile) [1081562]
- arm64/acpi: set ACPI enabled by default (Mark Salter) [1163947]
- iommu/arm-smmu: fix NULL dereference with ACPI PCI devices (Mark Langsdorf) [1163947]
- arm64: add sev to parking protocol (Mark Salter) [1144130]
- arm64: add parking protocol support (Mark Langsdorf) [1144036]
- acpi/arm64: remove EXPERT dependency (Mark Salter) [1163947]
- acpi: fix arm64 acpi_register_gsi() (Mark Salter) [1185078]
- DO NOT UPSTREAM - pci/xgene: Provide fixup for ACPI MCFG support (Mark Salter) [1185078]
- DO NOT UPSTREAM - provide hook for MCFG fixups (Mark Salter) [1185078]
- arm64/pci/acpi: initial support for ACPI probing of PCI (Mark Salter) [1185078]
- pci, acpi: Share ACPI PCI config space accessors. (Mark Salter) [1185078]
- x86, acpi, pci: mmconfig_64.c becomes default implementation for arch agnostic low-level direct PCI config space accessors via MMCONFIG. (Mark Salter) [1185078]
- x86, acpi, pci: mmconfig_{32, 64}.c code refactoring - remove code duplication. (Mark Salter) [1185078]
- x86, acpi, pci: Move PCI config space accessors. (Mark Salter) [1185078]
- x86, acpi, pci: Move arch-agnostic MMCFG code out of arch/x86/ directory (Mark Salter) [1185078]
- x86, acpi, pci: Reorder logic of pci_mmconfig_insert() function (Mark Salter) [1185078]
- DO NOT UPSTREAM YET: Introducing ACPI support for GICv2m (Mark Salter) [1185078]
- DO NOT UPSTREAM YET: Clean up GIC irq domain for ACPI (Mark Salter) [1185078]
- PCI/MSI: Drop domain field from msi_controller (Mark Salter) [1185078]
- irqchip: gicv3-its: Get rid of struct msi_controller (Mark Salter) [1185078]
- irqchip: GICv2m: Get rid of struct msi_controller (Mark Salter) [1185078]
- PCI/MSI: Let pci_msi_get_domain use struct device's msi_domain (Mark Salter) [1185078]
- PCI/MSI: of: Allow msi_domain lookup using the PHB node (Mark Salter) [1185078]
- PCI/MSI: of: Add support for OF-provided msi_domain (Mark Salter) [1185078]
- PCI/MSI: Add hooks to populate the msi_domain field (Mark Salter) [1185078]
- device core: Introduce per-device MSI domain pointer (Mark Salter) [1185078]
- Documentation: ACPI for ARM64 (Mark Salter) [1185078]
- ARM64 / ACPI: Enable ARM64 in Kconfig (Mark Salter) [1185078]
- ARM64 / ACPI: Select ACPI_REDUCED_HARDWARE_ONLY if ACPI is enabled on ARM64 (Mark Salter) [1185078]
- ARM64 / ACPI: Parse GTDT to initialize arch timer (Mark Salter) [1185078]
- ARM64 / ACPI: Add GICv2 specific ACPI boot support (Mark Salter) [1185078]
- ARM64 / ACPI: Introduce ACPI_IRQ_MODEL_GIC and register device's gsi (Mark Salter) [1185078]
- ACPI / processor: Make it possible to get CPU hardware ID via GICC (Mark Salter) [1185078]
- ARM64 / ACPI: Parse MADT for SMP initialization (Mark Salter) [1185078]
- ACPI / table: Print GIC information when MADT is parsed (Mark Salter) [1185078]
- ARM64 / ACPI: Get PSCI flags in FADT for PSCI init (Mark Salter) [1185078]
- ARM64 / ACPI: Disable ACPI if FADT revision is less than 5.1 (Mark Salter) [1185078]
- ARM64 / ACPI: Make PCI optional for ACPI on ARM64 (Mark Salter) [1185078]
- ARM64 / ACPI: If we chose to boot from acpi then disable FDT (Mark Salter) [1185078]
- ARM64 / ACPI: Introduce early_param for "acpi" and pass acpi=force to enable ACPI (Mark Langsdorf)
- ARM64 / ACPI: Introduce sleep-arm.c (Mark Salter) [1185078]
- ARM64 / ACPI: Get RSDP and ACPI boot-time tables (Mark Salter) [1185078]
- arm64: allow late use of early_ioremap (Mark Salter) [1185078]
- acadia: Remove old acadia cruft for ACPI rebase (Mark Langsdorf)
- acadia: rm arch/arm64/kernel/acpi.c for ACPI refresh (Mark Langsdorf)
- [redhat] kernel-3.17.3-0.51.sa2 (Donald Dutile)
- [redhat] rebase to 3.17.3 (Donald Dutile)
- [redhat] update Makefile.common to match kernel base version (Donald Dutile)
- [redhat] kernel-3.17.0-0.50.sa2 (Donald Dutile)
- arm64/perf: add ACPI support (Mark Salter) [1152120]
- [redhat] kernel-3.17.0-0.49.sa2 (Donald Dutile)
- [redhat] kernel-3.17.0-0.48.sa2 (Donald Dutile)
- amd-xgbe: AMD 10GbE driver APCI support for A0 (Mark Langsdorf) [1144125]
- xgene/net/acpi: support acpi probing in xgene network driver (Mark Langsdorf) [1144126]
- [redhat] kernel-3.17.0-0.47.sa2 (Donald Dutile)
- [redhat] Rebase to 3.17 final. (Donald Dutile)
- Enable CEPH client (Don Dutile) [1149851]
- arm64: avoid need for console= to enable serial console (Mark Salter) [1148461]
- virtio-mmio: add ACPI probing (Don Dutile) [1093352]
- net: smc91x: add ACPI probing support (Mark Langsdorf) [1093352]
- [redhat] kernel-3.17.0-0.rc7.46.sa2 (Donald Dutile)
- [redhat] rebase to 3.17-rc7 (Donald Dutile)
- [redhat] kernel-3.17.0-0.rc6.45.sa2 (Donald Dutile)
- [redhat] rebase to 3.17-rc6 (Donald Dutile)
- Revert "ahci_xgene: Skip the PHY and clock initialization if already configured by the firmware." (Donald Dutile)
- [redhat] kernel-3.17.0-0.rc3.44.sa2 (Donald Dutile)
- arm64/pci: fix dma coherency inheritance for PCI devices (Mark Langsdorf) [1144172]
- KVM/ACPI: Enable ACPI support for KVM virt GIC (Mark Langsdorf) [1144036]
- KVM/ACPI: Enable ACPI support for virt arch timer (Wei Huang) [1144036]
- redhat: add configs for acpi boot support (Mark Salter) [1144036]
- sata/xgene: support acpi probing (Mark Salter) [1144036]
- xgene: add support for ACPI-probed serial port (Donald Dutile) [1144036]
- ARM64 / ACPI: Introduce some PCI functions when PCI is enabled (Mark Langsdorf) [1144036]
- Fix arm64 compilation error in PNP code (Mark Salter) [1144036]
- ata: ahci_platform: Add ACPI support for AMD Seattle SATA controller (Mark Salter) [1144036]
- tty: SBSA compatible UART (Mark Salter) [1144036]
- acpi: add utility to test for device dma coherency (Mark Salter) [1144036]
- [redhat] kernel-3.17.0-0.rc3.43.sa2 (Donald Dutile)
- [redhat] kernel-3.17.0-0.rc343.sa2 (Donald Dutile)
- [redhat] rebase to 3.17-rc3 (Donald Dutile)
- arm64: kvm: Change vgic resource size error to info (Donald Dutile)
- efi-rtc: revert the functional code in arch/arm64/kernel/efi.c (Donald Dutile)
- xgene: fix duplicate entry (Donald Dutile)
- [redhat] Update configs for 3.17-rc3 (Donald Dutile)
- [redhat] kernel-3.16.0-0.42.sa2 (Donald Dutile)
- Add Mellanox drivers to arm64-redhat (Don Dutile) [1036860]
- xgene: remove rtc entries in dtb (Mark Langsdorf)
- Makefile: Update target & scratch defines to use 7.1 vs 7.0 (Don Dutile)
- [redhat] kernel-3.16.0-0.41.sa2 (Donald Dutile)
- AMD Seattle: build in AHCI platform driver (Jon Masters) [1130898]
- redhat/kernel.spec: add ahci platform drivers to modules.block (Kyle McMartin) [1100876]
- AMD Seattle: Enable XGBE 10G network MAC and PHY (Jon Masters) [1130898]
- drivers: net: AMD Seattle XGBE PHY support for A0 silicon (Mark Langsdorf) [1130898]
- drivers: net: AMD Seattle XGBE 10GbE support for A0 silicon (Mark Langsdorf) [1130898]
- [redhat] kernel-3.16.0-0.40.sa2 (Donald Dutile)
- [redhat] Rebase to 3.16 final. (Donald Dutile)
- [redhat] kernel-3.16.0-0.rc6.39.sa2 (Donald Dutile)
- arm64: use EFI as last resort for reboot and poweroff (Mark Langsdorf) [1129352]
- config: Add new options uncovered by PCI driver (Mark Salter) [1124913]
- [redhat] kernel-3.16.0-0.rc6.38.sa2 (Donald Dutile)
- [redhat] rebase to 3.16-rc6 (Donald Dutile)
- [redhat] Temp disable ACPI by default for ACADIA. (Mark Langsdorf)
- config: virt: add CONFIG_RTC_DRV_PL031 (Andrew Jones) [963483]
- [redhat] Remove XGENE_ENET_QMTM (Donald Dutile)
- ahci_xgene: add errata workaround for ATA_CMD_SMART (Donald Dutile)
- [redhat] config-arm64 additions due to 3.16 rebase (Donald Dutile)
- [redhat] kernel-3.15.0-0.37.sa2 (Donald Dutile)
- arm/arm64: DT: Fix GICv2 CPU interface size (Don Dutile)
- arm64: KVM: vgic: add GICv3 world switch (Mark Salter) [1112907]
- KVM: ARM: vgic: add the GICv3 backend (Mark Salter) [1112907]
- arm64: KVM: move HCR_EL2.{IMO, FMO} manipulation into the vgic switch code (Mark Salter) [1112907]
- arm64: KVM: split GICv2 world switch from hyp code (Mark Salter) [1112907]
- arm64: KVM: remove __kvm_hyp_code_{start, end} from hyp.S (Mark Salter) [1112907]
- KVM: ARM: vgic: revisit implementation of irqchip_in_kernel (Mark Salter) [1112907]
- KVM: ARM: vgic: split GICv2 backend from the main vgic code (Mark Salter) [1112907]
- KVM: ARM: introduce vgic_params structure (Mark Salter) [1112907]
- KVM: ARM: vgic: introduce vgic_enable (Mark Salter) [1112907]
- KVM: ARM: vgic: abstract VMCR access (Mark Salter) [1112907]
- KVM: ARM: vgic: move underflow handling to vgic_ops (Mark Salter) [1112907]
- KVM: ARM: vgic: abstract MISR decoding (Mark Salter) [1112907]
- KVM: ARM: vgic: abstract EISR bitmap access (Mark Salter) [1112907]
- KVM: ARM: vgic: abstract access to the ELRSR bitmap (Mark Salter) [1112907]
- KVM: ARM: vgic: introduce vgic_ops and LR manipulation primitives (Mark Salter) [1112907]
- KVM: arm/arm64: vgic: move GICv2 registers to their own structure (Mark Salter) [1112907]
- arm64: boot protocol documentation update for GICv3 (Mark Salter) [1112907]
- arm64: GICv3 device tree binding documentation (Mark Salter) [1112907]
- arm64: initial support for GICv3 (Mark Salter) [1112907]
- ARM: GIC: move some bits of GICv2 to a library-type file (Mark Salter) [1112907]
- arm: amba: of_platform_populate try deferred devices again (Andrew Jones) [963483]
- arm64: efi: only attempt efi map setup if booting via EFI (Leif Lindholm)
- nfs: only show Posix ACLs in listxattr if actually present (Don Dutile) [1118198]
- Revert "arm64: mm: config FORCE_MAX_ZONEORDER to 14 always for 64K pages" (Don Dutile) [1118896]
- mm: page_alloc: fix CMA area initialisation when pageblock > MAX_ORDER (Don Dutile) [1118896]
- arm64: Add __NR_* definitions for compat syscalls (Don Dutile) [963351]
- arm64: audit: Add audit hook in syscall_trace_enter/exit() (Don Dutile) [963351]
- arm64: Add audit support (Don Dutile) [963351]
- arm64: fix build error in sigcontext.h (Don Dutile) [963351]
- arm64: Provide read/write fault information in compat signal handlers (Don Dutile) [963351]
- arm64: ftrace: Add system call tracepoint (Don Dutile) [963351]
- arm64: ftrace: Add CALLER_ADDRx macros (Don Dutile) [963351]
- arm64: ftrace: Add dynamic ftrace support (Don Dutile) [963351]
- arm64: Add ftrace support (Don Dutile) [963351]
- ftrace: Add arm64 support to recordmcount (Don Dutile) [963351]
- arm64: Add 'notrace' attribute to unwind_frame() for ftrace (Don Dutile) [963351]
- arm64: add __ASSEMBLY__ in asm/insn.h (Don Dutile) [963351]
- arm64: is_compat_task is defined both in asm/compat.h and linux/compat.h (Don Dutile) [963351]
- arm64: Expose ESR_EL1 information to user when SIGSEGV/SIGBUS (Don Dutile) [963351]
- arm64: Remove the aux_context structure (Don Dutile) [963351]
- arm64: Add regs_return_value() in syscall.h (Don Dutile) [963351]
- arm64: split syscall_trace() into separate functions for enter/exit (Don Dutile) [963351]
- arm64: make a single hook to syscall_trace() for all syscall features (Don Dutile) [963351]
- arm64: debug: avoid accessing mdscr_el1 on fault paths where possible (Don Dutile) [963351]
- arm64: defer reloading a task's FPSIMD state to userland resume (Don Dutile) [963351]
- arm64: barriers: make use of barrier options with explicit barriers (Don Dutile) [963351]
- arm64: add abstractions for FPSIMD state manipulation (Don Dutile) [963351]
- Revert "arm64: make a single hook to syscall_trace() for all syscall features" (Don Dutile) [963351]
- Revert "arm64: split syscall_trace() into separate functions for enter/exit" (Don Dutile) [963351]
- Revert "arm64: Add regs_return_value() in syscall.h" (Don Dutile) [963351]
- Revert "arm64: is_compat_task is defined both in asm/compat.h and linux/compat.h" (Don Dutile) [963351]
- Revert "arm64: Add __NR_* definitions for compat syscalls" (Don Dutile) [963351]
- Revert "arm64: Merge correction for ADD __NR_* definitions for compat syscalls" (Don Dutile) [963351]
- Revert "audit: Add generic compat syscall support" (Don Dutile) [963351]
- Revert "arm64: ftrace: Add system call tracepoint" (Don Dutile) [963351]
- Revert "arm64: Add audit support" (Don Dutile) [963351]
- Revert "arm64: audit: Add audit hook in" (Don Dutile) [963351]
- Revert "arm64: introduce basic aarch64 instruction decoding helpers" (Don Dutile) [963351]
- Revert "arm64: move encode_insn_immediate() from module.c to insn.c" (Don Dutile) [963351]
- Revert "arm64: add __ASSEMBLY__ in asm/insn.h" (Don Dutile) [963351]
- Revert "arm64: Add 'notrace' attribute to unwind_frame() for ftrace" (Don Dutile) [963351]
- Revert "ftrace: Add arm64 support to recordmcount" (Don Dutile) [963351]
- Revert "arm64: Add ftrace support" (Don Dutile) [963351]
- Revert "arm64: ftrace: Add dynamic ftrace support" (Don Dutile) [963351]
- Revert "arm64: ftrace: Add CALLER_ADDRx macros" (Don Dutile) [963351]

* Wed Jun 18 2014 Donald Dutile <ddutile@redhat.com> [3.15.0-0.36.sa2]
- [redhat] rebase to 3.15 final (Donald Dutile)
- [redhat] Minor tweaks to config file for 3.15 final (Donald Dutile)
- [redhat] kernel-3.15.0-0.rc7.35.sa2 (Donald Dutile)
- [redhat} rebase to 3.15-rc7 (Donald Dutile)
- Mustang dtb: support both old and new enet and sata nodes (Donald Dutile)
-  enet: apm/xgene: support compatibility (Donald Dutile)
- arm64: Change rtc-efi from module to always built-in (Don Dutile) [1080178]
- arm64: add support for efi-rtc RTC driver (Donald Dutile)
- efi/arm64: ignore dtb= when UEFI SecureBoot is enabled (Ard Biesheuvel)
- doc: arm64: add description of EFI stub support (Mark Salter)
- arm64: efi: add EFI stub (Mark Salter)
- doc: arm: add UEFI support documentation (Leif Lindholm)
- arm64: add EFI runtime services (Donald Dutile)
- efi: Add shared FDT related functions for ARM/ARM64 (Roy Franz)
- arm64: Add function to create identity mappings (Mark Salter)
- efi: add helper function to get UEFI params from FDT (Mark Salter)
- doc: efi-stub.txt updates for ARM (Roy Franz)
- lib: add fdt_empty_tree.c (Mark Salter)
- efi: x86: Handle arbitrary Unicode characters ("H. Peter Anvin")
- efi: Add get_dram_base() helper function (Roy Franz)
- efi: Add shared printk wrapper for consistent prefixing (Roy Franz)
- efi: create memory map iteration helper (Mark Salter)
- efi: efi-stub-helper cleanup (Leif Lindholm)
- arm64: mm: config FORCE_MAX_ZONEORDER to 14 always for 64K pages (Donald Dutile)
- [redhat] change perf directory: install -> install-bin (Donald Dutile)
- [redhat] Update kernel config files for 3.15 base (Donald Dutile)
- redhat: clean temp config files on each make rh-configs (Don Dutile) [1099245]
- arm64: don't set READ_IMPLIES_EXEC for EM_AARCH64 ELF objects (Kyle McMartin) [1085528]
- redhat: stop modern rpmbuild whining about invalid versions (Kyle McMartin) [1099245]
- kernel.spec: install arm xen headers as well (Kyle McMartin) [1094366]
- redhat/configs: bring in Red Hat influenced config overrides (Kyle McMartin) [1093474]
- arm64: fix soft lockup due to large tlb flush range (Mark Salter) [1086298]
- arm64: fix unnecessary tlb flushes (Mark Salter) [1086298]
- clocksource / ACPI: Introduce clocksource_acpi_init() using CLOCKSOURCE_ACPI_DECLARE (Don Dutile) [1058514]
- clocksource: workaround patch for 3.15-rc7 build (Donald Dutile)
- ACPI / fixed-clock: Add ACPI driver for fixed clk (Mark Salter) [1093352]
- Driver / clk: add platform driver for fixed clock (Mark Salter) [1093352]
- net: smc91x: add ACPI probing support. (Mark Salter) [1093352]
- acpi: add utility acpi_keyvalue to retrieve from _DSM (Donald Dutile) [1093352]
- ACPI: add linaro devices to acpi_platform.c (Mark Salter) [1093352]
- virtio-mmio: add ACPI probing (Mark Salter) [1093352]
- ACPI/ARM: Add AMBA bus ACPI module (Mark Salter) [1093352]
- arm64: ftrace: Add CALLER_ADDRx macros (Don Dutile) [963351]
- arm64: ftrace: Add dynamic ftrace support (Donald Dutile) [953351]
- arm64: Add ftrace support (Don Dutile) [963351]
- ftrace: Add arm64 support to recordmcount (Donald Dutile) [963351]
- arm64: Add 'notrace' attribute to unwind_frame() for ftrace (Don Dutile) [963351]
- arm64: add __ASSEMBLY__ in asm/insn.h (Don Dutile) [963351]
- arm64: move encode_insn_immediate() from module.c to insn.c (Don Dutile) [963351]
- arm64: introduce interfaces to hotpatch kernel and module code (Donald Dutile) [963351]
- arm64: introduce basic aarch64 instruction decoding helpers (Donald Dutile) [963351]
- arm64: audit: Add audit hook in (Don Dutile) [963351]
- arm64: Add audit support (Donald Dutile) [963351]
- arm64: ftrace: Add system call tracepoint (Donald Dutile) [963351]
- audit: Add generic compat syscall support (Don Dutile) [963351]
- arm64: Merge correction for ADD __NR_* definitions for compat syscalls (Donald Dutile)
- arm64: Add __NR_* definitions for compat syscalls (Donald Dutile) [963351]
- arm64: is_compat_task is defined both in asm/compat.h and linux/compat.h (Donald Dutile) [963351]
- arm64: Add regs_return_value() in syscall.h (Don Dutile) [963351]
- arm64: split syscall_trace() into separate functions for enter/exit (Don Dutile) [963351]
- arm64: make a single hook to syscall_trace() for all syscall features (Don Dutile) [963351]
- arm64-redhat: change kernel page size to 64K for arm64 (Don Dutile) [1085564]
- arm64: remove wfe in arm64 spinlock to workaround Xgene Ax silicon bug (Don Dutile) [1081562]
- redhat/configs: fix Makefile logic generating kernel-debug (Kyle McMartin)
- pmu: Adding support for Xgene PMUs (Don Dutile) [1079110]
- redhat: add PAGE_POISONING to debug config (Don Dutile) [1080184]
- acpi: re-apply patchwork-id 75799 (Don Dutile) [1032783]
- arm64/process.c : temporary fixup remove IDLE_NO_OVERRIDE (Donald Dutile) [1058514]
- ARM64 / clocksource: Use clocksource_acpi_init() (Don Dutile) [1058514]
- clocksource / ACPI: Introduce clocksource_acpi_init() using CLOCKSOURCE_ACPI_DECLARE (Don Dutile) [1058514]
- clocksource / acpi: Add macro CLOCKSOURCE_ACPI_DECLARE (Donald Dutile) [1058514]
- clocksource / arch_timer: Use ACPI GTDT table to initialize arch timer (Don Dutile) [1058514]
- ACPI / GIC: Initialize GIC using the information in MADT (Don Dutile) [1058514]
- ACPI / ARM64: Update acpi_register_gsi to register with the core IRQ subsystem (Don Dutile) [1058514]
- Irqchip / gic: Set as default domain so we can access from ACPI (Don Dutile) [1058514]
- ARM64 / ACPI: Define ACPI_IRQ_MODEL_GIC needed for arm (Don Dutile) [1058514]
- ARM64 / ACPI: Use Parked Address in GIC structure for spin table SMP initialisation (Don Dutile) [1058514]
- ARM64 / ACPI: Get the enable method for SMP initialization (Don Dutile) [1058514]
- ARM64 / ACPI: Enumerate possible/present CPU set and map logical cpu id to APIC id (Don Dutile) [1058514]
- ACPI: Convert printk to pr_info in acpi/tables.c (Donald Dutile)
- ARM64 / ACPI: Implement core functions for parsing MADT table (Don Dutile) [1058514]
- ARM64 / ACPI: Select ACPI_REDUCED_HARDWARE_ONLY if ACPI is enabled on ARM64 (Don Dutile) [1058514]
- ARM64 / ACPI: Enable ARM64 in Kconfig (Donald Dutile) [1058514]
- ARM64 / ACPI: Introduce some PCI functions when PCI is enabled (Don Dutile) [1058514]
- ARM64 / ACPI: Introduce lowlevel suspend function (Don Dutile) [1058514]
- ARM64 / ACPI: Introduce arm_core.c and its related head file (Donald Dutile) [1058514]
- ARM64 / ACPI: Introduce the skeleton of _PDC related for ARM64 (Donald Dutile) [1058514]
- ARM64 : Add dummy asm/cpu.h (Don Dutile) [1058514]
- ARM64 / ACPI: Make PCI optional for ACPI on ARM64 (Donald Dutile) [1058514]
- ACPI / processor: Introduce map_gic_id() to get apic id from MADT or _MAT method (Don Dutile) [1058514]
- ACPI / processor_core: Rework _PDC related stuff to make it more arch-independent (Don Dutile) [1058514]
- acpi: add arm to the platforms that use ioremap (Mark Salter) [1075801]
- acpi: fix acpi_os_ioremap for arm64 (Donald Dutile) [1075801]
- crash: enable /dev/crash driver (Kyle McMartin) [1077329]
- redhat: add XGENE_SATA and XGENE_PHY to arm64-redhat config file (Donald Dutile) [1074821]
- redhat: enable KVM build in kernel (Don Dutile) [1072093]
- redhat: enable CONFIG_XZ_DEC for aarch64 (Don Dutile) [1071428]
- redhat: Clean up debug and nodebug kernel configs (Don Dutile) [1072093]
- Change POWER_RESET_XGENE to POWER_RESET_SYSCON (Don Dutile) [1065469]
- Documentation: power: reset: Add documentation for generic SYSCON reboot driver (Don Dutile) [1065469]
- arm64: Select reboot driver for X-Gene platform (Don Dutile) [1065469]
- arm64: dts: Add X-Gene reboot driver dts node (Don Dutile) [1065469]
- power: reset: Remove X-Gene reboot driver (Don Dutile) [1065469]
- power: reset: Add generic SYSCON register mapped reset (Donald Dutile) [1065469]
- fix secondary core boot on Mustang (Mark Salter) [1068730]
- Change xgene enet driver to built in (Don Dutile)
- xgene: enet: set DT local-macaddr to all zero (Don Dutile)
- xgene: enet: reuse existing mac addr if DT mac addr is zero. (Don Dutile)
- apm-xgene: accept kernel param for macaddr (Don Dutile)
- arm64: turn on X-Gene enet (Mark Salter)
- arm64: enet tweaks for mustang devicetree (Donald Dutile)
- drivers: net: APM X-Gene SoC Ethernet driver ethtool support (Mark Salter)
- drivers: net: APM X-Gene SoC Ethernet driver error handling (Mark Salter)
- drivers: net: APM X-Gene SoC Ethernet base driver (Mark Salter)
- arm64: dts: APM X-Gene SoC Ethernet device tree nodes (Mark Salter)
- Documentation: APM X-Gene SoC Ethernet DTS binding documentation (Mark Salter)
- misc: xgene: Add error handling for APM X-Gene SoC Queue Manager/Traffic Manager (Mark Salter)
- arm64: boot: dts: Add DTS entries for APM X-Gene SoC Queue Manager/Traffic Manager (Mark Salter)
- misc: xgene: Add base driver for APM X-Gene SoC Queue Manager/Traffic Manager (Donald Dutile)
- doc: Add documentation for APM X-Gene SoC Queue Manager/Traffic Manager DTS (Mark Salter)
- arm64: turn on X-Gene sata (Mark Salter)
- Revert "libata/ahci: accommodate tag ordered controllers" (Donald Dutile)
- arm64: fix uart clock in mustang device tree (Mark Salter)
- arm64: fix mustang cpu-release-addr (Mark Salter)
- add redhat release config file and makefile rule to merge it (Don Dutile) [1058514]
- arm64: modify acpi hw reduced support in kconfig (Don Dutile) [1058514]
- config: turn on EFI support (Donald Dutile)
- [redhat] fix PREBUILD marker to have dot at end (Donald Dutile)
- [redhat] remove 'trace' symlink (Donald Dutile)
- [redhat] update config files to Fedora tip 1/10/14 (Donald Dutile)
- [redhat] rebase to 3.13-rc7 (Donald Dutile)
- [debuginfo] enable generation (Donald Dutile)
- [redhat] Import redhat/ subdirectory (Donald Dutile)


###
# The following Emacs magic makes C-c C-e use UTC dates.
# Local Variables:
# rpm-change-log-uses-utc: t
# End:
###

