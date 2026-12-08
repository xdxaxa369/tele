cmake_minimum_required(VERSION 3.25)
project(quantum_slowmode_test LANGUAGES CXX)

set(TDESKTOP_SOURCE_DIR "" CACHE PATH "Patched tdesktop checkout")
add_executable(slowmode_test slowmode_test.cpp)
target_compile_features(slowmode_test PRIVATE cxx_std_20)
target_include_directories(slowmode_test PRIVATE "${TDESKTOP_SOURCE_DIR}/Telegram/SourceFiles")
enable_testing()
add_test(NAME slowmode_countdown COMMAND slowmode_test)
