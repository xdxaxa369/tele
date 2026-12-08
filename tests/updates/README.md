# Windows updater regression tests

Run from an x64 Windows developer shell with CMake 3.25+, C++20, Qt 6 Core, OpenSSL 3, zlib, classic minizip, and x64 Python 3.11+ with `cryptography`. Point `TDESKTOP_SOURCE_DIR` at a checkout with the QT updater patch applied. Put shared runtime DLLs on `PATH` if using a shared SDK.

```powershell
cmake -S tests/updates -B build/update-tests -DTDESKTOP_SOURCE_DIR=D:/src/tdesktop
cmake --build build/update-tests --config Release
ctest --test-dir build/update-tests -C Release --output-on-failure
```

Set `CMAKE_PREFIX_PATH` if Qt is outside the CMake search path. For a source-built minizip, set `MINIZIP_INCLUDE_DIR` to the directory containing `minizip/unzip.h` and `MINIZIP_LIBRARY` to the library for the chosen configuration.

The release signer generates each fixture with a new in-memory Ed25519 key. Tests exercise the native signature verifier, signed metadata parser, version decision, ZIP reader, staging, installation, helper repair and rollback. They verify the installed binaries and compare existing portable profile files byte for byte. All files used for installation live in temporary directories. The application logger is stubbed. Network delivery, the live settings page and restarting the running app require separate integration checks.
