-----BEGIN PGP SIGNED MESSAGE-----
Hash: SHA512

Format: 3.0 (quilt)
Source: strongswan
Binary: strongswan, libstrongswan, libstrongswan-standard-plugins, libstrongswan-extra-plugins, libcharon-extauth-plugins, libcharon-extra-plugins, strongswan-starter, strongswan-libcharon, strongswan-charon, strongswan-nm, charon-cmd, strongswan-pki, strongswan-swanctl, charon-systemd
Architecture: any all
Version: 6.0.1-6+deb13u7
Maintainer: strongSwan Maintainers <pkg-swan-devel@lists.alioth.debian.org>
Uploaders: Yves-Alexis Perez <corsac@debian.org>
Homepage: http://www.strongswan.org
Standards-Version: 4.7.1
Vcs-Browser: https://salsa.debian.org/debian/strongswan
Vcs-Git: https://salsa.debian.org/debian/strongswan.git
Testsuite: autopkgtest
Build-Depends: bison, bzip2, debhelper-compat (= 12), dh-apparmor, dpkg-dev (>= 1.16.2), flex, gperf, libiptc-dev [linux-any], libcap-dev [linux-any], libcurl4-openssl-dev | libcurl3-dev | libcurl2-dev, libgcrypt20-dev | libgcrypt11-dev, libgmp3-dev, libkrb5-dev, libldap2-dev, libnm-dev [linux-any], libpam0g-dev, libsqlite3-dev, libssl-dev (>= 0.9.8), libsystemd-dev [linux-any], libtool, libtss2-dev, libxml2-dev, pkgconf, po-debconf, systemd-dev [linux-any], tzdata
Package-List:
 charon-cmd deb net optional arch=any
 charon-systemd deb net optional arch=linux-any
 libcharon-extauth-plugins deb net optional arch=any
 libcharon-extra-plugins deb net optional arch=any
 libstrongswan deb net optional arch=any
 libstrongswan-extra-plugins deb net optional arch=any
 libstrongswan-standard-plugins deb net optional arch=any
 strongswan deb net optional arch=all
 strongswan-charon deb net optional arch=any
 strongswan-libcharon deb net optional arch=any
 strongswan-nm deb net optional arch=linux-any
 strongswan-pki deb net optional arch=any
 strongswan-starter deb net optional arch=any
 strongswan-swanctl deb net optional arch=any
Checksums-Sha1:
 25cb159b4fedec58fed147fdda8230e5363baa20 4844260 strongswan_6.0.1.orig.tar.bz2
 5adc2e335e396551657b38d9b85829209ba37833 659 strongswan_6.0.1.orig.tar.bz2.asc
 c6fba5b4f16f4befc814bccfcb1caa9b1477c891 155268 strongswan_6.0.1-6+deb13u7.debian.tar.xz
Checksums-Sha256:
 212368cbc674fed31f3292210303fff06da8b90acad2d1387375ed855e6879c4 4844260 strongswan_6.0.1.orig.tar.bz2
 da977644f98277849dffabaa84ccb1560473abecc1f4c647c55512ba64b24d46 659 strongswan_6.0.1.orig.tar.bz2.asc
 1a07f23da2ee47b2ce48264a4682c2fec97b757ddd9a12f6ce5c62106741826b 155268 strongswan_6.0.1-6+deb13u7.debian.tar.xz
Files:
 c3ddc81d1d11ce3d5431e15da7718748 4844260 strongswan_6.0.1.orig.tar.bz2
 a49da804cbd7502ce7564d153f14e91a 659 strongswan_6.0.1.orig.tar.bz2.asc
 26a7b86c9ad32e1054c037053e302576 155268 strongswan_6.0.1-6+deb13u7.debian.tar.xz

-----BEGIN PGP SIGNATURE-----

iQEzBAEBCgAdFiEE8vi34Qgfo83x35gF3rYcyPpXRFsFAmqWudQACgkQ3rYcyPpX
RFtBqwf9FM0YV06nMbA3yUBwjM7wRq62FtJcR3q++8nPFHNOBVhFngDekY5YnMMx
ER5nASAmMQtn4NALCB2ICAEnXVSMzBe5kgtShRkTFHEN8OZVxMulyVe/daRJCN6h
gAn7oMhRJknhn0bP7/kq/9Qsx4ujsI5M0/qZJaOqZmtXFGvW9F4njmVko4rI2nZ6
mX3PeEEkfJ8isER6khxG3vv2RXqzHw9PeT9WfZPJR51ch4G5mU5LaTj+STObICHC
e55a7ycB8teoCPcituj/B/wdbu2jXH8m/un3LzLSCrW/YDtIHgq5PPFzRC5RJ26C
eTcHsHqCgBUsGv3OSBYPRxd6dahbPA==
=Gxr/
-----END PGP SIGNATURE-----
