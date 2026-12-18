# 5. Organizing Many Agents

_Based on [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux), [Making Agents User-Friendly](https://nilmamano.com/blog/agent-ui), [The Personal App Store](https://nilmamano.com/blog/personal-app-store), and [Isomux for Enterprise 2](https://nilmamano.com/blog/isomux-crews)._

When designing an agent management system, how should we _organize_ agents?

With a handful of agents, a flat list is fine. With dozens, you need to group them.

Isomux organizes everything as a hierarchy: an **office** holds **rooms**, each room holds anthropomorphized **persistent agents**, and each agent wraps a sequence of ephemeral **sessions**.

I don't mean top-level agents spawning subagents which in turn can spawn their own subagents - most harnesses already do that (including those in Isomux). I mean the top-level agents themselves are in a hierarchy.

This hierarchy affects:

- The UI (you only see agents in the same room at once)
- The user-defined system prompt(s)
- Agent memory
- The task board (tasks are scoped to a room, or shared office-wide)
- Access (owners pick which rooms each member sees)
- Usage tracking
- Notifications (can be turned on or off at the room level)

## What you see at once

The office groups agents into rooms with 8 desks.

When looking at a room, Tab and Shift+Tab cycle between rooms. When looking at an agent chat, Tab and Shift+Tab cycle between agents in the room (sleeping ones are skipped). The idea is that cycling through more than 8 conversations would be overwhelming.

Agents usually fall into two kinds: agents that you interact with (pets), and workers that just do the work assigned to them by other agents (cattle).

To reflect this, each Isomux room has a back room (behind a trap door). Unlike subagents, they are still first-class agents the user can check in on, just tucked away:

![The Isomux back room: an isometric brick-walled basement with 'BACK ROOM' painted on the wall, hanging lights, a ladder up to the main room, and a chalkboard reading 'Today 12 on shift'. Six agents labeled Isomux Worker and six labeled Isomux Reviewer sit asleep along long wooden benches](images/05/back-room.png)

I picked up a useful piece of terminology from the [Gas City post](https://yegge.ai/essays/welcome-to-gas-city/): light vs dark software factory. It's about how transparent it is what agents are doing.

It's a spectrum, and you usually want a mix. There are your go-to agents, agents you check in with occasionally, and workers other agents delegate to behind the scenes.

Claude Code popularized "subagents" for workers, which I dislike for being too "dark". With Isomux, I lean on the light side even for workers.[^subagents-too]

[^subagents-too]: Isomux agents still can and indeed do spawn subagents, but my typical workflows are based on first-class worker agents and inter-agent communication.

An [isomux.app](https://isomux.app) customer is using the office in a way I didn't foresee: like a terrarium.

He never talks to the agents in his office. He drives all of them from his own external agent, over an API token.

What he likes about Isomux is that the orchestration between agents is easy to inspect. The external agent kicks off work in the office, and then he looks at the office to see who is working and who is messaging who. Like a terrarium.

## Shared context

Rooms let you group agents that need a shared context. E.g., you could have a room for your day job and a room for your side projects; or each user in the same office could get their own room.

The system prompt for a given agent is assembled from a mix of hardcoded, user-defined, and agent-defined sections:[^agents-too]

1. **Introduction** (hardcoded): establishes the setting: "You are `NAME`, an agent in room `ROOM_NAME` of the Isomux office. ..."
2. **Meta-harness features** (hardcoded): a short description of each Isomux feature, like how to discover other office agents, how to use the task board, or how to show a styled code diff. To keep the prompt small, the agent fetches the full instructions for a feature from the API the first time it needs it.
3. **Manager prompt** (user-defined): information about the specific human user who spawned the agent (independent of which room the agent is in).
4. **Office prompt** (user-defined): instructions for every agent in the office. (This is the ChatGPT-equivalent of "custom instructions" that apply to every conversation.)
5. **Room prompt** (user-defined): instructions for every agent in a given room.
6. **Agent prompt** (user-defined): instructions for that agent.
7. **Office memories** (agent-defined): office-wide memories.
8. **Room memories** (agent-defined): room-wide memories.
9. **Manager memories** (agent-defined): memories about the specific human user who spawned the agent.
10. **Agent memories** (agent-defined): memories for that agent.

User- and agent-defined sections are optional.

![Isomux: 3 layers of user-defined system prompts (office-wide, per-room, per-agent) concatenated into a single system prompt and sent to the agent](images/05/prompt-layers.png)

You can see the full prompt for a given persistent agent with `/isomux-system-prompt`. [Here](https://gist.github.com/nmamano/9baa3fbcc7fb524400a83b8effdefa21) is the output for my "Isomuxer1" agent in my room "Isomux Dev".

[^agents-too]: Recall that, due to meta-harness reflection (Chapter 3), anything that is user-defined can also be agent-defined and vice versa.

## Shared memory

Isomux has hierarchical memory so agents can share facts about the office and keep facts relevant to just one agent in that agent's memory.

There are four kinds of memory scopes, mirroring the four kinds of user-defined system prompts:

- Manager memories (memories for a specific human user, independent of the agent's room)
- Office-wide memories
- Room-wide memories
- Agent-specific memories

Other than the hierarchy aspect, I went for simplicity because memory is finicky. A prior, more sophisticated attempt didn't work well.[^mem0]

That's why, within each scope, memory is just a plain text file persisted in `~/.isomux`, and why the system is driven by the agents themselves. They interact with memories via 3 API endpoints:

1. APPEND(memory, scope): appends a memory to the end of the file as a bullet point.
2. READ(scope): reads all the memories in a scope.
3. UPDATE(scope, new content): updates the entire file for that scope.

Instead of overarchitecting the system, we use the system prompt to drive the behaviors we want:

- Default to the append-only endpoint.
- Consult with the human before adding office-wide memories.
- If you need to modify or delete a memory, do it as a read-modify-write transaction.[^memorytransaction]

The full history of memory updates is saved in `~/.isomux`, out of reach of the agents, in case an agent does a destructive UPDATE.

All the memory scopes intentionally have a limited length cap, like 5000 characters for an agent's memory. When it's close to full, the agent is prompted at the beginning of a session to bring this up to the user and volunteer to make cuts. I generally accept their suggestions, but they are quite shy with cuts, so sometimes I dig in myself through Isomux's UI. This flow can seem intrusive, but unchecked memory tends to accumulate obsolete and incorrect facts, something that Steve Yegge calls [heresies](https://steve-yegge.medium.com/gas-town-emergency-user-manual-cf0e4556d74b).

[^mem0]: My first memory attempt used the [Mem0](https://mem0.ai) OSS library, which extracts facts after every turn and inserts relevant memories at the beginning of each turn. I implemented an [Isomux mem0 plugin](https://github.com/nmamano/isomux-mem0) for this. It's an automated memory system: the agent doesn't need to call any endpoints or take any actions. It's also backed by a vector DB instead of plain files. However, it had two issues. First, it doesn't support hierarchical scopes. Second, its default extraction over-captured, sweeping in things that didn't need to outlast the current session. I decided to start with the simpler, agent-driven approach.

[^memorytransaction]: The READ endpoint is not usually necessary, since relevant scopes are injected into the context with the system prompt. However, it's needed for a read-modify-write transaction. To avoid race conditions, the READ endpoint returns a revision number, which _must_ be passed in the UPDATE endpoint. If the scope has been modified since the READ, the UPDATE gets rejected.

## Who sees what

Rooms are also the unit of access: the office owner picks which rooms each member can see.

![The Rooms section of a member's settings in Isomux, titled 'Access: rooms this member can see and act in (office-owner managed).' Of five rooms (Isomux, Research Lab, Isomux Security Audit, Hosted Isomux SRE and Projects), only Hosted Isomux SRE is checked.](images/05/room-access.png)

Besides the assignee, tasks can be scoped to a room or the whole office. Members see the tasks of their rooms, plus the office-wide ones.

The same goes for the apps that agents build (Chapter 11). Room visibility decides which apps you see: share a room, share the apps.

Room access is a guardrail: it decides what the UI and the API show, but an agent with a shell can read the files of any room. Chapter 9 covers this tradeoff.

## Usage and notifications

The hierarchy even shows up in the books. The `/isomux-usage` command renders a table where token spend rolls up level by level: each agent's current **session**, summed into that **agent's** lifetime total, summed into **per-room** totals, and finally an **office-wide** grand total that folds in cron-job spend.

Getting these numbers right across session resumes and forks takes some care; those mechanics are in Appendix A.

You can set up sound and push notifications per room:

![The Rooms section of Isomux's profile settings, in dark mode. It lists five levels per room, from least to most: Hidden (not on the tab bar), Tucked (tucked at the end of the tab bar), Shown (on the tab bar), Sound (makes a sound when an agent in the room answers you while Isomux is in the background), and Push (also a notification on your devices; turn it on for each device in Integrations, Pager). Below, a table gives each room a five-step control of bars that grow from left to right: Conference Room is set to Sound and The Annex to Shown.](images/05/room-notifications.png)
