#include <doctest/doctest.h>

#include "xllama/api_pull_policy.h"

TEST_CASE("Ollama pull accepts trusted, pinned inference catalogue entries") {
    const xllama::PullModelDescriptor model{
        "ministral-3-3b-reasoning-2512-q4km", "gguf", "",
        "https://models.example/ministral",   true,   {std::string(64, 'a')}};

    CHECK(xllama::api_pull_model_allowed(model));
}

TEST_CASE("Ollama pull no longer rewrites embedding aliases") {
    // The embedding lane is gone: a name is never mapped to an embed-* id.
    CHECK(xllama::resolve_pull_model_name("bge-m3") == "bge-m3");
    CHECK(xllama::resolve_pull_model_name("bge-m3") != "embed-bge-m3");
    CHECK(xllama::resolve_pull_model_name("nomic-embed-text-v2-moe") == "nomic-embed-text-v2-moe");
    CHECK(xllama::resolve_pull_model_name("qwen3-embedding:4b") == "qwen3-embedding:4b");
    CHECK(xllama::resolve_pull_model_name("my-private-repo/model") == "my-private-repo/model");
}

TEST_CASE("Ollama pull rejects untrusted, unpinned, unsupported, or unsafe catalogue entries") {
    const std::vector<std::string> valid_pins{std::string(64, 'a')};
    // Untrusted catalogue.
    CHECK_FALSE(xllama::api_pull_model_allowed(
        {"m", "gguf", "", "https://models.example/m", false, valid_pins}));
    // No pin.
    CHECK_FALSE(
        xllama::api_pull_model_allowed({"m", "gguf", "", "https://models.example/m", true, {}}));
    // Not https.
    CHECK_FALSE(xllama::api_pull_model_allowed(
        {"m", "gguf", "", "http://models.example/m", true, valid_pins}));
    // Not a GGUF entry.
    CHECK_FALSE(xllama::api_pull_model_allowed(
        {"m", "diffusion", "", "https://models.example/m", true, valid_pins}));
    // Short pin.
    CHECK_FALSE(xllama::api_pull_model_allowed(
        {"m", "gguf", "", "https://models.example/m", true, {std::string(63, 'a')}}));
    // 64 characters, but not lowercase hex.
    CHECK_FALSE(xllama::api_pull_model_allowed(
        {"m", "gguf", "", "https://models.example/m", true, {std::string(63, 'a') + "Z"}}));
    // Embedding and ORT GenAI entries are not pullable any more.
    CHECK_FALSE(xllama::api_pull_model_allowed(
        {"m", "gguf", "embedding", "https://models.example/m", true, valid_pins}));
    CHECK_FALSE(xllama::api_pull_model_allowed(
        {"m", "ort-genai", "embedding", "https://models.example/m", true, valid_pins}));
    // Coding is allowed, but only from the trusted catalogue.
    CHECK_FALSE(xllama::api_pull_model_allowed(
        {"qwen25-coder-3b", "gguf", "coding", "https://models.example/c3", false, valid_pins}));
}

TEST_CASE("Ollama pull still admits the Apache-2.0 coding option") {
    const std::vector<std::string> valid_pins{std::string(64, 'a')};
    CHECK(xllama::api_pull_model_allowed(
        {"qwen25-coder-1.5b", "gguf", "coding", "https://models.example/c15", true, valid_pins}));
}

TEST_CASE("Ollama pull admission allows only one model download at a time") {
    xllama::ApiPullGate gate;
    auto active = gate.try_acquire();
    REQUIRE(active.owns_lock());
    CHECK_FALSE(gate.try_acquire().owns_lock());
    active.unlock();
    CHECK(gate.try_acquire().owns_lock());
}
