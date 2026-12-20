include(GoogleTest)

add_executable(fifo_ghost_tests
  version_test.cpp)
target_link_libraries(fifo_ghost_tests PRIVATE
  fifo_ghost::fifo_ghost fifo_ghost::options GTest::gtest_main)
gtest_discover_tests(fifo_ghost_tests)
