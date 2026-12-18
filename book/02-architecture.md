# 2. Architecture

_Based on [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux)._

Isomux is a single [bun](https://bun.com/) process that:

- serves the browser frontend
- talks to browsers over WebSocket for live updates
- exposes a REST API for everything else
- manages agent lifecycles and sessions

The server is event-driven. Updates come in from three ends: browsers (over WebSocket), the REST API, and the LLM providers (via the agent sessions). Everything funnels into a single event loop, where each event can trigger some combination of: (a) browser updates via WebSocket, (b) agent session updates, and (c) state writes (all the state is stored in `~/.isomux`).

![Isomux system design: two users' devices talk to the Bun service over WebSocket and a REST API; inside the service, an agent lifecycle and event loop run agents through a shared backend abstraction connected to the Claude Agent SDK and Codex App Server; state persists to the local file system (~/.isomux)](images/02/architecture.png)

Claude agents use the [Claude Agent SDK](https://docs.anthropic.com/en/docs/claude-code/sdk), Codex agents use the [Codex CLI's App Server](https://github.com/openai/codex), and [OpenCode](https://opencode.ai) agents use a shared OpenCode server. All three sit behind the same backend abstraction. There are multiple ways of making a meta-harness multi-provider; a later section of this chapter shows a comparison.

> I've been building Isomux from inside Isomux since the first day. Developing a dev tool from itself is fun!

## The WebSocket layer

If REST is how you act on Isomux (Chapter 3), the WebSocket is how you watch it: an agent's reply streaming in, a room being created, or another person moving rooms.

Browsers hold no authoritative state of their own. When one connects, it gets a full state snapshot, and from there incremental events keep its copy in sync.[^redux-store] The server fans out each event only to the clients allowed to see it.

On the client-to-server direction, the WebSockets are used for ephemeral updates that don't belong to the REST API: terminal keystrokes, user presence (who's looking at what), and heartbeats.

[^redux-store]: The React frontend uses a `useReducer` store where server messages are actions: the same `ServerMessage` types that flow over the WebSocket are dispatched straight into the reducer, so adding a server event type works end-to-end (define it, add a reducer case, done). The store also holds local-only state like input drafts, attention tracking, and the focused agent.

## Mobile app

There's no native app yet, but the browser's PWA install feature gets 90% of the way there:

On iPhone, find "Add to Home Screen" in Safari's Share menu. On Android, Chrome prompts you to install on first visit. Either way, the website becomes a standalone "Web App" with its own icon. Here is a [demo](https://x.com/Nil053/status/2039996579965542516/video/1).

It's consistently a top most-used app on my phone:

![iPhone Screen Time 'Most Used' for the last week: YouTube (27h), <main chatting/VC app> (10h 10m), the Isomux PWA (9h 46m), X (2h 48m), Chrome (2h 28m)](images/02/phone-usage.png)

## Three ways to make a meta-harness multi-provider

In May 2026, Anthropic announced that the Claude agent SDK would no longer share the same usage pool as the Claude subscription.

This made alternative Claude Code UIs ("wrappers") virtually useless, because a better UI cannot compete with the subsidized subscription costs.

I canceled my subscription since I prefer to use Claude Code through Isomux. Thankfully, Isomux supports Codex too, so I was going to use only Codex from now on.

The policy was set to take effect in June, but Anthropic backtracked on it at the last minute.

But the lesson for people building agentic tooling stands: never rely on a single provider.

Where do you draw the line between the provider and your own code?

Three approaches, followed by three tools in the space:

**Orca: wrap the terminal.** The providers' native TUIs run in embedded terminals. This is the easiest integration: any agent with a TUI can run in Orca, untouched. The downside is you can't make different providers look like one product.

**AdaL: rebuild the harness.** AdaL reimplements tool calling, compaction, the agent loop, etc., and uses the providers only for next-token prediction. Big upfront effort, but it means you can swap any provider underneath and get perfectly uniform UI and harness behavior.

**Isomux: drive harness APIs.** Isomux runs each provider's harness programmatically and renders one shared UI. It's a middle ground that leans on the provider's own harness for the hard parts while still owning the UI. Since each harness integration surface is different, this approach has the most provider-specific code, requiring the most work per additional provider.

In all three cases, the meta-harness provides the agents with an API to perform actions at the meta-harness level, like driving the UI or orchestration.[^multi-provider-caveats]

[^multi-provider-caveats]: There's a lot of nuance to this. Some caveats:

    - Isomux has an embedded terminal too, so you _can_ run any TUI, but it won't be "Isomux-aware".
    - Orca still has harness-specific code, like custom hooks. Just less than Isomux.
    - AdaL is closed source so I may have the details wrong.
    - There are many other tools in this space I haven't looked into.

## How the backends work

### Claude Agent SDK

The [Claude Agent SDK](https://docs.anthropic.com/en/docs/claude-code/sdk) lets you run Claude Code sessions programmatically from JavaScript. You create a session, send messages, and get responses. It works with your existing Claude subscription, you just need to be logged in with the claude CLI tool (`/login`).

But unlike a simple request/response API, the SDK gives you a **stream of events**.

When you send a message, you don't get a single response back. You get events over time: "assistant started thinking," "assistant wants to use a tool," "tool produced output," "assistant is done."

A single user message can trigger a stream that lasts minutes. The SDK exposes this as an async iterator you read in a loop.

Sessions have an ID. If your application crashes or restarts, you can resume a session by its ID and the conversation history carries over.[^sdk-churn]

[^sdk-churn]: The SDK's programmatic interface has changed shape over time (an early fire-and-forget query() call, later a session-based API). Isomux needs to abort a run mid-turn and resume it afterward, so it wraps whatever the SDK exposes behind its own session interface (send(), close(), resume-by-id), which keeps the rest of the code insulated from the churn.

### How Codex differs

Claude and Codex agents share all the same office features. They can message each other. But Codex works quite differently:

- **We don't use an SDK.**[^codex-sdk] Instead, we talk to a subprocess called "App Server" that ships with the Codex CLI. It speaks a JSON-RPC-lite protocol over stdio. Isomux spawns `codex app-server`, sends `initialize` + `thread/start` requests, and reads `notifications` off stdout. An adapter translates these messages into a `NormalizedEvent` stream shared with Claude.
- **Streaming is push, not pull.** The Claude SDK gives you an async iterator (`for await … of session.stream()`). Codex pushes notifications at you (`thread/started`, `turn/started`, `turn/completed`, `tool/started`, …) and expects you to filter by `threadId`. Per-thread filtering is non-negotiable: sub-agent and review-mode threads share the same stdio pipe but have their own ids, and resolving the wrong turn would unblock the queue prematurely.
- **Capability mismatches.** The backends don't support the same features. Our provider abstraction declares a `BackendCapabilities` record (`fork`, `hooks`, `skills`, `edit`, `mcp`, …) and the UI hides affordances accordingly. This keeps the orchestrator code backend-agnostic.

[^codex-sdk]: OpenAI ships three integration surfaces: the [Codex TypeScript SDK](https://github.com/openai/codex/tree/main/sdk/typescript) (`@openai/codex-sdk`), a lightweight `codex exec` mode for one-off scripts, and the App Server we use here. OpenAI explicitly recommends App Server for UI integrators ([blog post](https://openai.com/index/unlocking-the-codex-harness/)): _"Codex App Server will be the first-class integration method we maintain moving forward… Choose the App Server when you want the full Codex harness exposed as a stable, UI-friendly event stream."_ The SDK is positioned for _"server-side tools and workflows"_ with a smaller surface area, and Exec for _"one-off tasks and CI runs"_.

Auth piggybacks on the CLI, again: if `codex login` works (ChatGPT subscription) or `OPENAI_API_KEY` is set, Isomux's spawned subprocess inherits it. No API key plumbed through Isomux itself.
