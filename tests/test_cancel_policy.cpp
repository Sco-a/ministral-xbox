// Copyright (c) 2024 Gianluca Mazza
// SPDX-License-Identifier: MIT

#include <doctest/doctest.h>

#include "xllama/cancel_policy.h"

using namespace xllama;

TEST_CASE("cancel: the running flag selects the text target") {
    // Text inference is the only job that can be running, so the generic
    // m_is_running flag is safe to pass as `text_running`.
    CHECK(cancel_target(false) == CancelTarget::None);
    CHECK(cancel_target(true) == CancelTarget::Text);
}

TEST_CASE("cancel: idle is a no-op, not a text cancel") {
    // A back request on an idle chat reaches the same policy. Answering it with
    // Text would set an abort flag with no job to abort.
    CHECK(cancel_target(false) == CancelTarget::None);
}
