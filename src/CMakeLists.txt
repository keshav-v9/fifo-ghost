configure_file(
  ${PROJECT_SOURCE_DIR}/include/fifo_ghost/version.hpp.in
  ${PROJECT_BINARY_DIR}/include/fifo_ghost/version.hpp
  @ONLY)

add_library(fifo_ghost
  version.cpp)
add_library(fifo_ghost::fifo_ghost ALIAS fifo_ghost)

target_include_directories(fifo_ghost PUBLIC
  $<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>
  $<BUILD_INTERFACE:${PROJECT_BINARY_DIR}/include>)
target_compile_features(fifo_ghost PUBLIC cxx_std_20)
target_link_libraries(fifo_ghost PRIVATE fifo_ghost::options)
