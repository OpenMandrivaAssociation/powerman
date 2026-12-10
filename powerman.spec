%define	major 0
%define	libname	%mklibname powerman %{major}
%define	devname	%mklibname -d powerman

Summary:	Power to the Cluster
Name:		powerman
Version:	2.4.4
Release:	1
Group:		System/Servers
License:	GPLv2+
Url:		https://github.com/chaos/powerman
Source0:	https://github.com/chaos/%{name}/releases/download/v%{version}/%{name}-%{version}.tar.gz
Source1:	powerman.sysusers
Patch0:		powerman-2.4.4-c23.patch

BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	slibtool
BuildRequires:	make
BuildRequires:	bison
BuildRequires:	flex
BuildRequires:	pkgconfig(libcurl)
BuildRequires:	pkgconfig(jansson)
BuildRequires:	pkgconfig(netsnmp)
BuildRequires:	pkgconfig(systemd)
BuildRequires:	genders-devel
BuildRequires:	tcp_wrappers-devel
Requires:	%{libname} = %{EVRD}

%description
PowerMan is a tool for manipulating remote power control (RPC) devices from a
central location. Several RPC varieties are supported natively by PowerMan and
Expect-like configurability simplifies the addition of new devices.

%package -n	%{libname}
Summary:	PowerMan library
Group:		System/Libraries

%description -n	%{libname}
Shared library for PowerMan clients.

%package -n	%{devname}
Summary:	Development files for the PowerMan library
Group:		Development/C
Provides:	%{name}-devel = %{EVRD}
Requires:	%{libname} = %{EVRD}

%description -n	%{devname}
Headers and the pkg-config file for the PowerMan library.

%prep
%setup -q
%autopatch -p1

%build
# configure is regenerated from configure.ac. The tarball takes its version
# from git describe, and the warning flags are errors on current compilers.
# Pin both before that regeneration. rpm expands macros in comments, so this
# note must not name the configure macro.
sed -i \
	-e 's|m4_esyscmd(\[git describe --always .*\]))|[%{version}])|' \
	-e 's/WARNING_CFLAGS="-Wall -Werror"/WARNING_CFLAGS="-Wall"/' \
	-e 's/WARNING_CFLAGS="-Wall -Werror -Wno-unknown-warning-option -Wno-error=unknown-warning-option"/WARNING_CFLAGS="-Wall"/' \
	configure.ac
sed -i '/\[Service\]/a RuntimeDirectory=powerman' etc/powerman.service.in
# Bundled GNU libtool macros plus slibtool's stub ltmain.sh make libtool
# exit 0 without compiling. Keep slibtool's macros only.
rm -f config/libtool.m4 config/ltoptions.m4 config/ltsugar.m4 \
	config/ltversion.m4 config/lt~obsolete.m4 config/ltmain.sh
export ACLOCAL_PATH=/usr/share/slibtool
%configure \
	--disable-maintainer-mode \
	--disable-static \
	--with-systemdsystemunitdir=%{_unitdir} \
	--with-user=powerman \
	--with-group=powerman \
	--with-genders \
	--with-tcp-wrappers
%make_build

%install
%make_install
find %{buildroot} -name '*.la' -delete
rm -rf %{buildroot}%{_libdir}/stonith
rm -rf %{buildroot}%{_localstatedir}/run
chmod -x %{buildroot}%{_sysconfdir}/%{name}/* || :
install -D -m 644 %{SOURCE1} %{buildroot}%{_sysusersdir}/powerman.conf

%files
%doc COPYING DISCLAIMER NEWS.md README.md
%{_bindir}/pm
%{_bindir}/powerman
%{_sbindir}/httppower
%{_sbindir}/plmpower
%{_sbindir}/powermand
%{_sbindir}/redfishpower
%{_sbindir}/snmppower
%{_unitdir}/powerman.service
%{_sysusersdir}/powerman.conf
%dir %{_sysconfdir}/%{name}
%config(noreplace) %{_sysconfdir}/%{name}/*
%{_mandir}/man1/*
%{_mandir}/man5/*
%{_mandir}/man8/*

%files -n %{libname}
%{_libdir}/libpowerman.so.%{major}*

%files -n %{devname}
%{_includedir}/libpowerman.h
%{_libdir}/libpowerman.so
%{_libdir}/pkgconfig/libpowerman.pc
%{_mandir}/man3/*
