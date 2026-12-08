cmake_minimum_required(VERSION 3.25)
project(quantum_update_tests LANGUAGES CXX)

set(TDESKTOP_SOURCE_DIR "" CACHE PATH "Patched tdesktop checkout")
set(sources "${TDESKTOP_SOURCE_DIR}/Telegram/SourceFiles")
if(NOT WIN32 OR NOT CMAKE_SIZEOF_VOID_P EQUAL 8)
    message(FATAL_ERROR "The QT updater tests require a Windows x64 build")
endif()
if(NOT EXISTS "${sources}/tele/tele_quantum_update_files.cpp")
    message(FATAL_ERROR "Set TDESKTOP_SOURCE_DIR to the checkout containing the QT updater")
endif()

find_package(Qt6 REQUIRED COMPONENTS Core)
find_package(OpenSSL 3.0 REQUIRED COMPONENTS Crypto)
find_package(ZLIB REQUIRED)
find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)
find_path(MINIZIP_INCLUDE_DIR minizip/unzip.h REQUIRED)
find_library(MINIZIP_LIBRARY NAMES minizip minizipstatic REQUIRED)

add_executable(quantum_update_probe
    update_probe.cpp
    "${sources}/core/update_verify.cpp"
    "${sources}/tele/tele_quantum_update_feed.cpp"
    "${sources}/tele/tele_quantum_update_files.cpp"
)
target_compile_features(quantum_update_probe PRIVATE cxx_std_20)
target_include_directories(quantum_update_probe PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/logging"
    "${sources}"
    "${TDESKTOP_SOURCE_DIR}/Telegram/lib_base"
    "${MINIZIP_INCLUDE_DIR}"
)
if(MSVC)
    target_compile_options(quantum_update_probe PRIVATE /utf-8 /permissive- /Zc:__cplusplus)
endif()
target_link_libraries(quantum_update_probe PRIVATE Qt6::Core OpenSSL::Crypto "${MINIZIP_LIBRARY}" ZLIB::ZLIB)

enable_testing()
add_test(NAME quantum_windows_update
    COMMAND "${Python3_EXECUTABLE}" -B "${CMAKE_CURRENT_SOURCE_DIR}/test_update.py" "$<TARGET_FILE:quantum_update_probe>")
