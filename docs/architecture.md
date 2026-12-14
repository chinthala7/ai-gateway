# Architecture

## Current system

The web dashboard sends JSON requests to a local Python HTTP service. The service chooses a mock provider based on a task category or a provider explicitly selected by the caller. A test flag can simulate an outage of the first provider, causing the service to fall back to the next provider. SQLite stores metadata and routing attempts, not prompt content.

## Design direction

The long-term control plane will separate model routing from agent identity and authorization. Agents will register, receive scoped permissions, and make tool calls through enforceable integration points. The platform will record authorization decisions and execution outcomes. External agents that bypass these integration points cannot be governed by this platform.

Planned boundaries:

- Provider adapters: normalized requests, responses, errors, timeouts and usage.
- Agent registry: identity, capabilities and lifecycle.
- Policy enforcement: allow, deny or approval-required decisions.
- Tool gateway: mediated access to external applications.
- Observability: request traces, errors, latency and budget accounting.

## Current limitations

Mock routing is deterministic, not a model-quality benchmark. There is no production authentication, real provider integration, tool proxy or agent orchestration. The initial no-dependency implementation prioritizes learning and reproducibility.
