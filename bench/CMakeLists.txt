add_executable(fifo_ghost_bench
  version_bench.cpp)
target_link_libraries(fifo_ghost_bench PRIVATE
  fifo_ghost::fifo_ghost fifo_ghost::options benchmark::benchmark_main)
