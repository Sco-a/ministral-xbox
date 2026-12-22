// Copyright (c) 2024 Gianluca Mazza
// SPDX-License-Identifier: MIT
// Which job a cancel request targets.
//
// The UI has one Cancel affordance and one back-request handler. The only
// job that can be running is text inference, which stops via the abort flag.
// #pragma once

namespace xllama {

enum class CancelTarget {
    None,  // nothing is running — a cancel request must be a no-op
    Text,  // the inference abort flag, polled per token
};

// Only text inference can be running; the text target is the only
// valid one. The generic m_is_running flag is safe to pass as `text_running`.
inline constexpr CancelTarget cancel_target(bool text_running) {
    if (text_running)
        return CancelTarget::Text;
    return CancelTarget::None;
}

} // namespace xllama
