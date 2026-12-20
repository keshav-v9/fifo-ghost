# Warning, optimization and sanitizer settings for fifo-ghost's own targets.
# Third-party code fetched with FetchContent does not link this target, so
# strict warnings never fail on dependency headers or sources.

add_library(fifo_ghost_options INTERFACE)
add_library(fifo_ghost::options ALIAS fifo_ghost_options)

if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  target_compile_options(fifo_ghost_options INTERFACE
    -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Wsign-conversion
    -Wold-style-cast -Wnon-virtual-dtor -Woverloaded-virtual)
  if(FIFO_GHOST_WERROR)
    target_compile_options(fifo_ghost_options INTERFACE -Werror)
  endif()
  if(FIFO_GHOST_NATIVE)
    target_compile_options(fifo_ghost_options INTERFACE
      $<$<CONFIG:Release,RelWithDebInfo>:-march=native>)
  endif()
elseif(MSVC)
  target_compile_options(fifo_ghost_options INTERFACE /W4 /permissive-)
  if(FIFO_GHOST_WERROR)
    target_compile_options(fifo_ghost_options INTERFACE /WX)
  endif()
endif()

# Sanitizers must apply to every translation unit, dependencies included, or
# ASan reports false container-overflow errors across library boundaries.
if(FIFO_GHOST_SANITIZERS)
  if(NOT CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    message(FATAL_ERROR "FIFO_GHOST_SANITIZERS needs GCC or Clang")
  endif()
  add_compile_options(-fsanitize=${FIFO_GHOST_SANITIZERS}
                      -fno-omit-frame-pointer -fno-sanitize-recover=all)
  add_link_options(-fsanitize=${FIFO_GHOST_SANITIZERS})
endif()

if(FIFO_GHOST_LTO)
  include(CheckIPOSupported)
  check_ipo_supported(RESULT fifo_ghost_ipo_ok OUTPUT fifo_ghost_ipo_msg LANGUAGES CXX)
  if(fifo_ghost_ipo_ok)
    set(CMAKE_INTERPROCEDURAL_OPTIMIZATION ON)
  else()
    message(WARNING "LTO requested but not supported: ${fifo_ghost_ipo_msg}")
  endif()
endif()
