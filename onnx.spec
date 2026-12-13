# TODO: python interface (BR: nanobind)
#
# Conditional build:
%bcond_without	tests	# C++ unit tests

Summary:	ONNX - Open Neural Network Exchange library
Summary(pl.UTF-8):	ONNX - biblioteka Open Neural Network Exchange
Name:		onnx
Version:	1.22.0
Release:	2
License:	Apache v2.0
Group:		Libraries
#Source0Download: https://github.com/onnx/onnx/releases
Source0:	https://github.com/onnx/onnx/archive/v%{version}/%{name}-%{version}.tar.gz
# Source0-md5:	bb6a698aa7666662cac675d15922fd33
Patch0:		%{name}-soversion.patch
Patch1:		%{name}-default-visibility.patch
URL:		https://onnx.ai/
BuildRequires:	cmake >= 3.26
BuildRequires:	libstdc++-devel >= 6:7
BuildRequires:	protobuf >= 4.25.1
BuildRequires:	protobuf-devel >= 4.25.1
BuildRequires:	python3 >= 1:3.9
BuildRequires:	rpmbuild(macros) >= 2.047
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
Requires:	%{name}%{?_isa} = %{version}-%{release}
Requires:	libstdc++-devel%{?_isa} >= 6:7
Requires:	protobuf-devel%{?_isa} >= 4.25.1

%description devel
Header files for ONNX library.

%description devel -l pl.UTF-8
Pliki nagłówkowe biblioteki ONNX.

%prep
%setup -q
%patch -P0 -p1
%patch -P1 -p1

%build
%cmake -B build \
	-DBUILD_SHARED_LIBS=ON \
	-DONNX_BUILD_PYTHON=OFF \
	-DONNX_BUILD_TESTS=%{__ON_OFF tests} \
	-DONNX_ML=ON \
	-DONNX_USE_LITE_PROTO=OFF \
	-DONNX_USE_PROTOBUF_SHARED_LIBS=ON

%{__make} -C build

%if %{with tests}
%{__make} -C build test
%endif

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
