# Chat Prompt API

## System prompts

```cpp
inline constexpr const char kDefaultSystemPrompt[] =
    "You are Sarah, an AI assistant created by Alison. Answer in English.";

// The default prompt plus the Ministral 3 Reasoning model card's
// think/answer contract (SYSTEM_PROMPT.txt). Still one system message.
inline constexpr const char kMistralReasoningSystem[] = /* ... */;

std::string default_system_for(const std::string& model_id, bool coding, bool reasoning = true);
```

`default_system_for` is the one system text a request with no system message gets, for every
model and route. It returns `kMistralReasoningSystem` for a Mistral/Ministral model that reasons
(the Reasoning entry) and `kDefaultSystemPrompt` otherwise; `coding` and `reasoning` stay in the
signature for existing callers but do not change the choice.

## `xllama::ChatFormat`

Chat template format detection and rendering. One struct describes every supported template:
its delimiters, role labels, the stop sequences, the generation prefill and how the reply is
split into reasoning and content.

```cpp
enum class ChatFormatKind { ChatML, Gemma, Llama3, Phi3, Granite, Olmoe, SmolLM3, SmolVLM, Mistral };

enum class SystemStyle { DedicatedTurn, MergeIntoFirstUser };

struct ChatTurn {
    std::string user;
    std::string assistant;
};

struct ChatFormat { /* excerpt */
    ChatFormatKind kind = ChatFormatKind::ChatML;
    std::string turn_open;
    std::string turn_close;
    std::string assistant_turn_close; // empty: assistant turns use turn_close
    std::string role_sep;
    std::string user_tag;
    std::string assistant_tag;
    std::string system_tag;
    std::string system_sep;
    SystemStyle system_style = SystemStyle::DedicatedTurn;
    std::vector<std::string> stop_sequences;
    std::string gen_suffix;
    bool gen_suffix_in_history = false;
    std::string bos;
    bool strip_thinking_content = false;
    bool reasoning_opened = false;
    std::string reasoning_open_tag;
    std::string reasoning_close_tag;
    std::vector<std::string> preserved_tokens;

    const std::string& assistant_close() const;
    std::string_view reasoning_prefill() const;
    std::string_view reasoning_close() const;
    std::string render_prompt(const std::string& system, const std::vector<ChatTurn>& history,
                              const std::string& final_user) const;
    std::string render_delta(const std::string& user, bool prev_ended_with_stop) const;
    std::string render_system_prefix(const std::string& system) const;
    std::string postprocess_output(std::string text) const;
    ThinkingSplit split_output(std::string text) const;
};

ChatFormat chat_format_for(const std::string& model_id, bool thinking);
ChatFormat chat_format_for(const std::string& model_id); // thinking = model_is_thinking

// Append fmt.gen_suffix to a prompt rendered by the GGUF Jinja template
// (LAN tool/vision paths). Only Mistral/Ministral needs the caller-side
// prefill; the other templates render it in Jinja.
inline void append_jinja_gen_suffix(std::string& prompt, const ChatFormat& fmt);
```

- `render_prompt` returns the full multi-turn prompt ending with the assistant header and
  `gen_suffix`. `render_delta` is what a reused KV cache appends.
- `append_jinja_gen_suffix` appends the generation prefill to a Jinja-rendered tool or
  vision prompt only for `ChatFormatKind::Mistral`; Qwen3/Qwen3.5/MiniCPM5/SmolLM3
  already render their `gen_suffix` inside the template.
- `render_system_prefix` is the exact prefix before the first user turn, which a context shift
  pins (`GenerateParams::n_keep`). It is empty for `MergeIntoFirstUser` formats.
- `postprocess_output` strips empty think tags always and full think blocks when
  `strip_thinking_content` is set; `split_output` keeps the removed reasoning.
- `preserved_tokens` are special tokens the template emits as text (Mistral's `[THINK]` and
  `[/THINK]`); the decode loop passes them through instead of dropping them.

`thinking` selects the template's thinking or no-think path where it has both. Take it from
`decide_reasoning` (`xllama/reasoning_control.h`), which honours a request's switch only where
`model_supports_reasoning_control` is true and otherwise keeps `model_is_thinking`;
`chat_format_for_decision` renders an already-made decision.

## Model format detection

```cpp
bool model_is_qwen(const std::string& model_id);
bool model_is_qwen3(const std::string& model_id);
bool model_is_qwen35(const std::string& model_id);
bool model_is_gemma(const std::string& model_id);
bool model_is_gemma4(const std::string& model_id);
bool model_is_llama(const std::string& model_id);
bool model_is_phi(const std::string& model_id);
bool model_is_granite(const std::string& model_id);
bool model_is_olmoe(const std::string& model_id);
bool model_is_smollm3(const std::string& model_id);
bool model_is_smolvlm(const std::string& model_id);
bool model_is_mistral(const std::string& model_id);
bool model_is_thinking(const std::string& model_id);
bool model_is_minicpm5(const std::string& model_id);
```

`model_is_mistral` matches Mistral and Ministral GGUF ids and filenames and selects the Mistral-3
template (`[INST]`/`[SYSTEM_PROMPT]` turns, square THINK reasoning, EOS closer).
`model_is_thinking` is the one answer to "does this model reason by default"; plain chat, a tool
proposal and `/v1/models` `capabilities.reasoning` all read it.

## Output helpers

```cpp
std::string qwen_no_think_gen_suffix(const std::string& model_id);
std::string strip_empty_thinking_tags(std::string text);
std::string strip_thinking_blocks(std::string text);
bool apply_stop_sequences(std::string& output, const std::vector<std::string>& stops);
```

`apply_stop_sequences` is the streaming check: call it after each token is appended; when
`output` ends with a non-empty stop sequence it trims the match and returns true. Suffix match,
not substring, so a stop token split across pieces is handled.
