#
# Conditional build:
%bcond_without	tests	# C++ unit tests

Summary:	ONNX - Open Neural Network Exchange
Summary(pl.UTF-8):	ONNX - Open Neural Network Exchange
Name:		onnx
Version:	1.23.0
Release:	1
License:	Apache v2.0
Group:		Libraries
#Source0Download: https://github.com/onnx/onnx/releases
Source0:	https://github.com/onnx/onnx/archive/v%{version}/%{name}-%{version}.tar.gz
# Source0-md5:	f3083c6e2188b5885513d7af9980975c
Patch0:		%{name}-soversion.patch
URL:		https://onnx.ai/
BuildRequires:	cmake >= 3.26
BuildRequires:	libstdc++-devel >= 6:7
BuildRequires:	protobuf
BuildRequires:	protobuf-devel
BuildRequires:	python3 >= 1:3.9
BuildRequires:	rpmbuild(macros) >= 1.605
%if %{with tests}
BuildRequires:	gtest-devel
%endif
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

# TLS symbol _ZN6google8protobuf8internal15ThreadSafeArena13thread_cache_E comes from
# libprotobuf (DT_NEEDED, ldd -r clean); the checker misreads undefined TLS objects
%define		skip_post_check_so libonnx.so.* libonnx_proto.so.*

%description
ONNX (Open Neural Network Exchange) is an open format for representing
machine learning models. This package contains the C++ library with
the ONNX protobuf definitions, operator schemas, shape inference and
checker.

%description -l pl.UTF-8
ONNX (Open Neural Network Exchange) to otwarty format reprezentacji
modeli uczenia maszynowego. Ten pakiet zawiera bibliotekę C++ z
definicjami protobuf ONNX, schematami operatorów, wnioskowaniem
kształtów i narzędziem sprawdzającym.

%package devel
Summary:	Header files for ONNX library
Summary(pl.UTF-8):	Pliki nagłówkowe biblioteki ONNX
Group:		Development/Libraries
Requires:	%{name} = %{version}-%{release}
Requires:	libstdc++-devel >= 6:7
Requires:	protobuf-devel

%description devel
Header files for ONNX library.

%description devel -l pl.UTF-8
Pliki nagłówkowe biblioteki ONNX.

%prep
%setup -q
%patch -P0 -p1

%build
%if %{with tests}
# tests link library internals, which the hidden-visibility shared libonnx does not export
%cmake -B build-static \
	-DBUILD_SHARED_LIBS=OFF \
	-DONNX_BUILD_PYTHON=OFF \
	-DONNX_BUILD_TESTS=ON \
	-DONNX_ML=ON \
	-DONNX_USE_LITE_PROTO=OFF \
	-DONNX_USE_PROTOBUF_SHARED_LIBS=ON

%{__make} -C build-static
%{__make} -C build-static test
%endif

%cmake -B build \
	-DBUILD_SHARED_LIBS=ON \
	-DONNX_BUILD_PYTHON=OFF \
	-DONNX_BUILD_TESTS=OFF \
	-DONNX_ML=ON \
	-DONNX_USE_LITE_PROTO=OFF \
	-DONNX_USE_PROTOBUF_SHARED_LIBS=ON

%{__make} -C build

%install
rm -rf $RPM_BUILD_ROOT

%{__make} -C build install \
	DESTDIR=$RPM_BUILD_ROOT

%clean
rm -rf $RPM_BUILD_ROOT

%post	-p /sbin/ldconfig
%postun	-p /sbin/ldconfig

%files
%defattr(644,root,root,755)
%doc LICENSE README.md
%{_libdir}/libonnx.so.*.*
%ghost %{_libdir}/libonnx.so.1
%{_libdir}/libonnx_proto.so.*.*
%ghost %{_libdir}/libonnx_proto.so.1

%files devel
%defattr(644,root,root,755)
%{_libdir}/libonnx.so
%{_libdir}/libonnx_proto.so
%{_includedir}/onnx
%{_libdir}/cmake/ONNX
