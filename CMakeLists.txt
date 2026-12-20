cmake_minimum_required(VERSION 3.24)

project(fifo_ghost
  VERSION 0.1.0
  DESCRIPTION "Queue-aware market-making backtests on Nasdaq TotalView-ITCH 5.0"
  LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

option(FIFO_GHOST_WERROR "Treat compiler warnings as errors" OFF)
option(FIFO_GHOST_NATIVE "Tune Release builds for the host CPU (-march=native)" ON)
option(FIFO_GHOST_LTO "Enable link-time optimization" OFF)
option(FIFO_GHOST_BUILD_TESTS "Build the unit tests" ON)
option(FIFO_GHOST_BUILD_BENCHMARKS "Build the benchmarks" ON)
set(FIFO_GHOST_SANITIZERS "" CACHE STRING
  "Comma-separated -fsanitize= list for every target, e.g. address,undefined")

if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
  set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

list(APPEND CMAKE_MODULE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/cmake")
include(FifoGhostOptions)

add_subdirectory(src)

if(FIFO_GHOST_BUILD_TESTS OR FIFO_GHOST_BUILD_BENCHMARKS)
  include(FifoGhostDependencies)
endif()

if(FIFO_GHOST_BUILD_TESTS)
  enable_testing()
  add_subdirectory(tests)
endif()

if(FIFO_GHOST_BUILD_BENCHMARKS)
  add_subdirectory(bench)
endif()
