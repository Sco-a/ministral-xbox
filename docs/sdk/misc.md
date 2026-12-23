# Miscellaneous APIs

## Tool budget error

Format the overflow error for a tool proposal. The baseline counts the same retained
transcript rendered without tools. The formatter sets `param` when either the baseline or the
added tool tokens independently exceed the input budget and the other fits. Pass `-1` for an
unavailable baseline.

```cpp
inline constexpr const char* kContextLengthExceeded = "context_length_exceeded";
inline constexpr const char* kToolBudgetParamTools = "tools";
inline constexpr const char* kToolBudgetParamMessages = "messages";

struct ToolBudgetError {
    std::string message;
    const char* param; // "tools", "messages", or empty
    const char* code;  // kContextLengthExceeded
};

ToolBudgetError tool_prompt_too_long(int n_tokens, int n_tokens_without_tools, int n_predict,
                                     int n_ctx);
```

## Cancel Policy

```cpp
enum class CancelTarget {
    None, // nothing is running
    Text, // the inference abort flag, polled per token
};

CancelTarget cancel_target(bool text_running);
```

Only text inference can be running, so `Text` is the only target a cancel can select. The
generic is-running flag is safe to pass as `text_running`.

## JSON Utilities

```cpp
std::string json_escape(const std::string& s);
bool json_read_string(const std::string& s, size_t& pos, std::string& out);
```

## Preference Capture

```cpp
bool preference_label_valid(const std::string& label);
std::string format_preference_sample_jsonl(
    const std::string& label,
    const std::vector<std::pair<std::string, std::string>>& messages,
    const std::string& preferred_assistant = {},
    const std::string& ts_iso = {});
bool append_preference_sample_file(const std::string& path, const std::string& jsonl_line);
inline const char* kPreferenceSamplesRelPath = "training/samples.jsonl";
```
