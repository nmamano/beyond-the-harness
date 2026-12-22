# 4. Persistent Agents

_Based on [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux), [Making Agents User-Friendly](https://nilmamano.com/blog/agent-ui), and [Isomux Backstory](https://nilmamano.com/blog/isomux-backstory)._

Non-technical folks are used to working with _people_, not terminals. So make agents more like people. A name, a look, memories built over time, its own conversation history, etc.

In Isomux, _ephemeral sessions_ are grouped into anthropomorphized, _persistent agents_.

When you click an empty desk to spawn an agent, you provide:

- a name and look
- a working directory
- the backend (Claude, Codex, or OpenCode), model, permission mode, thinking effort, etc.
- an agent-specific (user-provided) system prompt

Agents also have:

- Their own conversation history that can be resumed with `/resume` and inspected by other agents
- Their own memories
- Their own usage tracking
- Their own inbox other persistent agents can reach it at

Crucially, persistent agents enable agent-to-agent communication (Chapter 6). The agent exists even when there's no ongoing session, meaning that other agents have a target to message.

> **Why not just use a folder with AGENTS.md?**
>
> Something feels nice about going to different agents for different things.
>
> For example, my Tax Expert agent did my taxes. When I go back to her next year, I'll find all my past tax-related sessions and attachments there - and she will _just know_ to search them for relevant context. And she will have memories from last year. And if another agent, like my Home Assistant agent, has some question about taxes, they _just know_ they can direct the question to her.
>
> A folder gives you most of that; e.g., `AGENTS.md` can capture an agent's personality, `/resume` is already per folder, and so are Claude's built-in memory capabilities. But I think coupling folders and agent identities is wrong. (1) You may want multiple agents with distinct identities in the same folder (e.g., a frontend agent and a backend agent); (2) You may want to move an agent across folders without losing its identity. (3) You are also coupling the backend with the agent identity. A Codex or OpenCode agent in that folder won't see Claude's memories.[^claudemd]

[^claudemd]: There are other issues with AGENTS.md, like the fact that Claude agents don't follow the convention (they expect CLAUDE.md).

## The office metaphor

Non-technical people won't touch a terminal, so what will work for them?

[OpenClaw](https://openclaw.ai/)'s ingenious answer was to meet people where they already are, and go all-in on integrations.

But you give up the interface - Telegram was not designed for working with agents. So, my answer was to design a custom interface that's appealing to non-technical folks - by leaning into the "agents as coworkers in your office" concept.

In January 2026, I saw [Vibecraft](https://x.com/nearcyan/status/2012283577119940820), which shows Claude Code sessions as animated characters. That planted the idea of anthropomorphized agents.

The idea is that talking to an agent should feel like talking to a coworker - something relatable to everyone.

Each agent has a customizable name and look and sits at a desk. You see who is working, who's sleeping, and who needs you (hand raised) at a glance.

Anthropomorphized agents can have body language. You can even show it in the browser tab:

![Top: three browser tabs with truncated titles, each prefixed by a kaomoji face showing the agent's state. Bottom: the same three agents as isometric desks, each with a nametag, a conversation topic, the working directory on the monitor, an unread badge on one, sleeping z's on another, and a small ghost avatar labeled 'Nil (Windows)'](images/04/tabs-vs-office.png)

## Try something other than vertical tabs

Every agent management system seems to converge on vertical tabs, so literally anything else stands out...

For instance, this office view lets you see, at a glance, each agent's body language, conversation summaries, and other humans' presence:

![The Isomux office at night: an isometric room with eight desks. Each agent sits at a desk with a nametag and a short conversation topic. Some agents are working and some are asleep. A ghost avatar labeled 'Stephen (Phone)' stands next to one desk. On the walls are a corkboard, a framed sign, a clock, a window with the moon, a neon 'Isomux' sign, and a door to Room 2.](images/04/office.jpeg)

_Try the [live demo](https://isomux.com/demo)._

You can also zoom out and see every room at once, as one building:

![The Isomux office overview: an isometric building with the roof off. It has nine rooms: a lobby with a receptionist, five work rooms with agents at their desks, a Personal room with couches, a Family room with a kitchen, and a Side Projects room with armchairs around a fireplace. Each room's sign shows its name and how many of its agents are working](images/04/office-overview.png)

I've been having fun leaning into the office visuals:

- Click the corkboard to open the office's task board.
- Click the framed sign on the wall to see the "office rules" (the office-wide system prompt), among other settings.
- Click the doors to switch rooms.
- Click the clock (which shows the real time) to open cron jobs.
- The beverage tells you the backend. Coffee mug for Claude, teacup for Codex, rubber duck for OpenCode.
- The item on the table tells you the model tier. Book for Opus, crayons for Haiku.
- Click the moon through the window to toggle dark mode.
- Click the neon sign to visit [isomux.com](https://isomux.com).

The agent customization helps with anthropomorphizing; see, for example, the [demo](https://isomux.com/demo) based on the characters from The Office (in my actual setup, the agents have names more like Isomuxer1 and Isomuxer2).

## What each agent shows at a glance

Agents "needing attention" get a pulsing indicator. An agent needs attention when it finishes a turn that the user started while the user is looking at a different agent.

Each agent displays a short topic below its nametag, like "Fixing auth middleware tests" or "Refactoring WebSocket layer."

When the first user message comes in, the server fires off a background prompt: it builds a context snippet from that message (or from the first and last few, when you hit refresh) and asks for a topic in 8 words or fewer.

Orchestration tools should be mindful with server-initiated prompts like this. They spend user tokens doing something that's not directly answering the user.

In this case, it's a trivial amount, but I still use a cheaper model (Sonnet for Claude agents).

The topic is included in the agent manifest, helping agents know what others are up to. It is also persisted per-session in `sessions.json`, so it survives server restarts and shows up when browsing past sessions to resume.

## Offer predefined agent templates

When a user spawns an agent, offer a set of ready-made profiles next to the blank one.

![The Spawn New Agent dialog. An Engine row offers Claude or Codex, and a 'Start with a template' grid offers Blank plus twelve profiles, each with a one-line description: Side Project Builder, Personal Site Builder, Code Reviewer, Money Planner, Job Search Coach, Research Analyst, Health Navigator, Life Coach, Relationship Advisor, Todo List Assistant, City Guide, and Trip Planner. The right column holds the name, working directory, manager, permission mode, model, and thinking effort fields](images/04/agent-templates.png)

Each profile comes with a dedicated system prompt, and, as they accumulate memories and session history over time, they become the go-to agent for personalized expertise on a topic.

It helps users realize potential use cases for agents they may not have thought of.
