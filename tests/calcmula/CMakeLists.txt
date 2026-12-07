cmake_minimum_required(VERSION 3.25)
project(calcmula_tests LANGUAGES CXX)

set(TDESKTOP_SOURCE_DIR "" CACHE PATH "tdesktop checkout with the local Calcmula patch applied")
find_package(Qt6 REQUIRED COMPONENTS Core)
find_package(OpenSSL 3 REQUIRED COMPONENTS Crypto)
enable_testing()

set(src "${TDESKTOP_SOURCE_DIR}/Telegram/SourceFiles")
add_executable(calcmula_test
    calcmula_test.cpp
    "${src}/tele/tele_calcmula_local.cpp"
    "${src}/tele/tele_calcmula_local_number.cpp"
    "${src}/tele/tele_calcmula_local_parser.cpp"
    "${src}/tele/tele_calcmula_local_units.cpp")
target_compile_features(calcmula_test PRIVATE cxx_std_20)
target_precompile_headers(calcmula_test PRIVATE qt_literals.h)
target_include_directories(calcmula_test PRIVATE "${src}")
target_link_libraries(calcmula_test PRIVATE Qt6::Core OpenSSL::Crypto)
if(MSVC)
    target_compile_options(calcmula_test PRIVATE /utf-8 /Zc:__cplusplus /permissive-)
endif()
add_test(NAME calcmula_local COMMAND calcmula_test)
