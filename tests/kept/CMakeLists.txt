cmake_minimum_required(VERSION 3.25)
project(kept_deletion_tests LANGUAGES CXX)

set(TDESKTOP_SOURCE_DIR "" CACHE PATH "tdesktop checkout with the kept-message patch applied")
find_package(Qt6 REQUIRED COMPONENTS Core)
enable_testing()

add_executable(kept_deletion_test
    kept_deletion_test.cpp
    "${TDESKTOP_SOURCE_DIR}/Telegram/SourceFiles/tele/tele_kept_expiry.cpp")
target_compile_features(kept_deletion_test PRIVATE cxx_std_20)
target_include_directories(kept_deletion_test PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/stubs"
    "${TDESKTOP_SOURCE_DIR}/Telegram/SourceFiles")
target_link_libraries(kept_deletion_test PRIVATE Qt6::Core)
if(MSVC)
    target_compile_options(kept_deletion_test PRIVATE /utf-8 /Zc:__cplusplus /permissive-)
endif()
if(WIN32)
    add_custom_command(TARGET kept_deletion_test POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_if_different
            $<TARGET_FILE:Qt6::Core> $<TARGET_FILE_DIR:kept_deletion_test>)
endif()
add_test(NAME kept_deletion COMMAND kept_deletion_test)
