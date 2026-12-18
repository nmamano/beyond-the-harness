# 1. What Is a Meta-Harness?

_Based on [The Personal App Store](https://nilmamano.com/blog/personal-app-store), [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux), and [Isomux Backstory](https://nilmamano.com/blog/isomux-backstory)._

This book is about how to design a meta-harness. First, what is one?

- A **harness** wraps a model into an agent.
  - **Features:** tool calling, compaction, thinking effort, etc.
  - **Examples:** Claude Code and Codex.
- A **meta-harness** sits one layer above: it manages the runtime of multiple agents, often across providers.
  - **Features:** cloud hosting, multiuser conversations, cross-platform UI with real-time sync, cross-provider orchestration, persistent agent identity, dreaming (async memory and skill refinement), etc.
  - **Examples:** [Omnigent](https://github.com/omnigent-ai/omnigent) by Databricks, [qm](https://github.com/yc-software/qm) by YC, and my own [Isomux](https://isomux.com).

The boundary is blurry, but a useful framing is that the harness is model-centered while the meta-harness is human-centered:

![Three nested boxes. The innermost is the model. Around it is the harness, which asks how we make the most out of a model, with Claude Code and Codex as examples. Around that is the meta-harness, which asks how humans make the most out of agents, with Omnigent, qm, and Isomux as examples.](images/01/layers.svg)

## The reference implementation

I was managing a few Claude Code sessions at once with [tmux](https://github.com/tmux/tmux) (short for Terminal MUltipleXer). But I didn't want to spend all day every day looking at terminals. So I got a bit creative and made a wrapper that was cuter to look at, with isometric graphics. Hence, Isomux (ISOmetric MUltipleXer).

That started a pattern: evolving Isomux to solve pain points in my environment.

For example, another pain point was having to manage a mix of local and remote sessions.[^remote-only] For the former, I had to keep my laptop open; for the latter, I had to ssh all the time.

[^remote-only]: Tasks like [model training](https://nilmamano.com/blog/wall-game-ai) can only be done remotely.

So I moved Isomux to a server. This way:

- All my devices see the same agents and conversations.
- All my agents outlive my laptop and see the same environment.

Over time, I developed Isomux into a **meta-harness**: Claude Code and Codex are harnesses around models, while Isomux sits one level above them and runs them side by side.[^meta-harness]

[^meta-harness]: Databricks' [Omnigent post](https://www.databricks.com/blog/introducing-omnigent-meta-harness-combine-control-and-share-your-agents) (June 2026) names this layer a _meta-harness_: a system that sits above individual agent harnesses to combine, control, and share them. Isomux predates it by two months, but I've adopted the term.

## The thesis

My thesis of what a meta-harness should be:

> **Thesis:** every conversation should be multi-user, multi-agent, multi-provider, and multi-device.

The rest of the book goes through what it takes to build that. These are general ideas, Isomux is just the reference implementation.
