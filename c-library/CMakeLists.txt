cmake_minimum_required(VERSION 3.10)
project(PowerMeasurement C)

# Set C standard
set(CMAKE_C_STANDARD 99)
set(CMAKE_C_STANDARD_REQUIRED ON)

# Compiler flags
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -Wall -Wextra -O2 -fPIC")

# Find required libraries
find_package(Math REQUIRED)

# Source files
set(LIBRARY_SOURCES
    power_measurement.c
)

set(EXAMPLE_BASIC_SOURCES
    example_basic.c
    power_measurement.c
)

set(EXAMPLE_DEVICE_SOURCES
    example_device.c
    power_measurement.c
)

# Output directories
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)

# Create static library
add_library(power STATIC ${LIBRARY_SOURCES})
target_link_libraries(power PRIVATE m)

# Create shared library
add_library(power_shared SHARED ${LIBRARY_SOURCES})
target_link_libraries(power_shared PRIVATE m)
set_target_properties(power_shared PROPERTIES OUTPUT_NAME power)

# Create example programs
add_executable(example_basic ${EXAMPLE_BASIC_SOURCES})
target_link_libraries(example_basic PRIVATE m)

add_executable(example_device ${EXAMPLE_DEVICE_SOURCES})
target_link_libraries(example_device PRIVATE m)

# Add custom targets for convenience
add_custom_target(run_basic
    COMMAND ${CMAKE_RUNTIME_OUTPUT_DIRECTORY}/example_basic
    DEPENDS example_basic
)

add_custom_target(run_device
    COMMAND ${CMAKE_RUNTIME_OUTPUT_DIRECTORY}/example_device
    DEPENDS example_device
)

add_custom_target(run
    COMMAND ${CMAKE_RUNTIME_OUTPUT_DIRECTORY}/example_basic
    COMMAND ${CMAKE_RUNTIME_OUTPUT_DIRECTORY}/example_device
    DEPENDS example_basic example_device
)

# Installation
install(TARGETS power power_shared example_basic example_device
    LIBRARY DESTINATION lib
    ARCHIVE DESTINATION lib
    RUNTIME DESTINATION bin
)

install(FILES power_measurement.h DESTINATION include)

# Print configuration
message(STATUS "")
message(STATUS "╔════════════════════════════════════════════════════════╗")
message(STATUS "║  3-Phase Power Measurement Library - CMake Config      ║")
message(STATUS "╚════════════════════════════════════════════════════════╝")
message(STATUS "")
message(STATUS "Build Type: ${CMAKE_BUILD_TYPE}")
message(STATUS "C Compiler: ${CMAKE_C_COMPILER}")
message(STATUS "C Flags: ${CMAKE_C_FLAGS}")
message(STATUS "")
message(STATUS "Output directories:")
message(STATUS "  - Libraries: ${CMAKE_LIBRARY_OUTPUT_DIRECTORY}")
message(STATUS "  - Executables: ${CMAKE_RUNTIME_OUTPUT_DIRECTORY}")
message(STATUS "")
message(STATUS "Build targets:")
message(STATUS "  - make          → Build all targets")
message(STATUS "  - make power    → Build static library")
message(STATUS "  - make power_shared → Build shared library")
message(STATUS "  - make example_basic → Build basic example")
message(STATUS "  - make example_device → Build device example")
message(STATUS "  - make run_basic → Run basic example")
message(STATUS "  - make run_device → Run device example")
message(STATUS "  - make run      → Run all examples")
message(STATUS "")
