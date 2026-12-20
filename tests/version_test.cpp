#include "fifo_ghost/version.hpp"

#include <string>

#include <gtest/gtest.h>

namespace {

TEST(Version, MatchesComponents) {
  const std::string expected = std::to_string(fifo_ghost::kVersionMajor) + "." +
                               std::to_string(fifo_ghost::kVersionMinor) + "." +
                               std::to_string(fifo_ghost::kVersionPatch);
  EXPECT_EQ(fifo_ghost::version(), expected);
}

}  // namespace
