# Agentic engineering research notes

These design choices were informed by current official documentation and are not runtime dependencies.

## Anthropic / Claude engineering principles

- Anthropic distinguishes predefined **workflows** from **agents** that dynamically direct their own tool use.
- Their engineering guidance recommends starting simple, measuring performance, exposing planning/tool use transparently, and adding complexity only when it improves outcomes.
- Their 2025 advanced tool-use guidance emphasizes tool discovery, programmatic orchestration, and reducing unnecessary tool/context load.
- `CLAUDE.md` in this repository gives Claude Code a stable project contract: architecture boundaries, safety rules, tests, and code-style expectations.

References:
- https://www.anthropic.com/engineering/building-effective-agents
- https://www.anthropic.com/engineering/advanced-tool-use
- https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents

## DeepSeek runtime pattern

- DeepSeek Chat Completions supports function/tool calls.
- DeepSeek documentation warns that tool arguments must still be validated; ChangeGuard therefore ignores identity arguments from the model and pins tenant/part identity to the trusted EngineeringChange object.
- Dynamic mode uses an allow-list of read-only tools and no write actions.
- Offline mode remains available so judges can reproduce the benchmark with no API key.

References:
- https://api-docs.deepseek.com/guides/tool_calls/
- https://api-docs.deepseek.com/guides/json_mode/
- https://api-docs.deepseek.com/api/create-chat-completion/
