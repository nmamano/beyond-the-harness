# 8. Multiplayer

_Based on [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux), [Isomux for Enterprise: Agents for Normies](https://nilmamano.com/blog/isomux-enterprise), and [Making Agents User-Friendly](https://nilmamano.com/blog/agent-ui)._

Let users collaborate as if it was Google Docs.

Most agent tools are single-user-per-session. Isomux treats every agent chat as a shared room: multiple humans share the same conversation in real time, with the agent treating each as a distinct participant.

The message queue ends up with a mix of human and agent messages, labeled by sender so the agent knows who said what. It might look like:

- `[Nil]` from the laptop
- `[Nil (Phone)]` from the phone
- `[Other User]` from a different user
- `[Isomuxer3]` from another agent

> My bet is that human collaboration at the agent-chat level will be important to [onboard non-technical people into agentic work](https://x.com/Nil053/status/2047935826366267505).

## Agents for normies

Every company has software engineers/IT and non-technical employees ("normies" henceforth, with love).

Thanks to agents, engineers now iterate much faster,[^in-house] but we are not yet seeing the same gains for normies. That, I think, is the next big unlock in agentic productivity.

[^in-house]: One trend: building things in-house instead of paying for SaaS.

If normies can make their own dashboards, UI tweaks, or simple automations, the engineers are free to focus on architectural work.[^meat-proxy]

[^meat-proxy]: For simple asks, the engineer is likely just going to feed the feature request to an agent, making the engineer a _meat proxy_ between the end user (the normie) and their agents. The goal is to eliminate this middleman role.

![Two diagrams, Before and After. Before: med staff use a dashboard that reads from company systems, IT builds both the dashboard and the company systems, and every question and feature request from med staff goes to IT. After: the same setup, plus an agent. Med staff send questions and feature requests to the agent, the agent changes the dashboard and integrates with company systems, IT sets up the agent and intervenes as needed, and med staff escalate to IT only when the agent cannot help.](images/08/before-after.png)

### Obstacles

To get normies using agents at work, you need to (1) hide all technical details, and (2) address the "What am I supposed to do with this" question: if you're not a programmer, it's hard to grasp how an agent that can program for you is useful.

On the technical details, here's a non-exhaustive checklist. Does the system require a normie:

- To set up integrations?
- To open a terminal even once?
- To remember slash commands?
- To decide what model or provider to use?

Then, it's probably not accessible enough.

Here's another litmus test: can a normie ask an agent for a just-in-time app, say, a work-relevant dashboard, and get back a working link, without localhost or ports?

The viral insight of OpenClaw was to bring the agents where the normies already are. But even then:

- You still have the "What To Do" question
- A non-programmer eventually hits technical roadblocks

So you can't just get them credits for an OpenClaw or Claude Cowork.

### Solution: multiplayer agents

The key is for the system to be multiplayer, so engineers and normies access the same conversations in real time.[^distribution]

Then, it's a 3 step dance:

1. Engineers set up the agents and their environment
2. Normies play with them
3. Engineers step in whenever normies hit a technical roadblock[^tested]

[^tested]: I haven't tested this in an enterprise setting yet, but it's how I [unblocked a friend](https://nilmamano.com/posts/today-a-friend-pinged-me-one-of-6267505) and [helped my dad use agents](https://nilmamano.com/posts/multiplayer-agents-are-the-gateway-for-onboarding-9399018).

![Engineers and normies sit outside a box labelled Isomux, which runs in your infra with the harnesses you choose. Inside are two panels: Agents with shared conversations, such as Report Maker on Claude Code and Data Visualizer on Codex, and Apps reached by clean links on the office's own domain, such as churn-dashboard at exampleoffice.com/churn. Numbered arrows, ordered 1 to 3 from top to bottom, follow the 3-step dance: 1, engineers set up the agents; 2, normies chat with the agents; 3, engineers step in when normies get stuck. The agents register the apps they build, and normies open the app link with the same login.](images/08/overview-normies.svg)

In Step 1, the engineers do the technical lift: permissions, API keys, integrations (e.g., the company's MCPs), etc. They also set their system prompts so the agents are _normie-aligned_: the agents have the context of when they are talking to one and respond accordingly.

The agents should guide normies to use them effectively, for example, by suggesting to build a just-in-time app for them when appropriate.

The challenge is to serve both engineers and normies. Normie tools often come prepackaged, but engineers hate lock-in. Multiplayer fixes this: IT controls the hosting, models, and harnesses, and the normies never see any of it.

For example, I added my dad (not a coder, not an English speaker) to my Isomux office and helped set up an agent for him to help build his personal site:

![A desk in the Isomux office belonging to agent 1, whose name and conversation topic are blacked out. A ghost avatar labeled 'Dad' stands beside the desk, showing that a second person is currently viewing that agent's conversation](images/08/isomux-office-dad.png)

The agent lives in my Isomux office, and my dad - who would never touch something like Claude Code or Codex - can talk to it from his desktop or phone browser.

That's how he's been making improvements to his site; he's sent 50+ messages.

And if he has any issues, I can step in and steer the agent.

Another time, a friend pinged me: one of his agents was stuck. He's not a SWE, so the error was opaque to him.

We share an Isomux office, so I opened his agent's conversation and saw he tripped some Anthropic content filter. Likely a false positive.

Instead of context-switching into his problem myself, I went to one of my agents and typed:

`/isomux-peer-review Sports analytics`

(That's a skill that prompts an agent to review another agent's conversation and offer advice. "Sports analytics" is my friend's agent.)

My agent looked at the situation and produced this:

> How Nil can unblock:
>
> Tell Pau to run /clear (most likely fix - the flagged content is now in context, so every turn re-trips the filter), then ask again with simpler phrasing.

My agent modeled (1) me, (2) my friend, (3) my friend's agent, and (4) the dynamic between all of us.

### Accessible UX

Claude Code was made by engineers for engineers, and that set the tone for most agentic tools. We should rethink that (Chapters 4 and 7), starting with anthropomorphizing agents, because normies are used to working with people, not terminal sessions.[^named-agents]

[^named-agents]: In a platform that anthropomorphizes agents like Isomux, the engineers can set up an agent named Report Maker, one named Data Visualizer, etc. The goal is to make "what to do" as obvious as possible.

[^distribution]: Live collaboration has potential not only as a feature, but also as a distribution channel: if a tool is useful when you use it on your own, but gets more powerful when you bring in a friend or coworker, users help you bring new ones.

## How people join

There are two user roles: owner and regular member. The split controls who can issue invites, and who can see which rooms.

There are no passwords or accounts; every browser request is gated by a session cookie. When the owner wants to give access to a new member, they generate an invite link. In detail:

1. The office owner creates a sign-in link for the member. The server generates a 256-bit random invite token, hashes it (sha256) to disk, and the UI shows an invite URL with the token to the owner. It's shown only once, so the owner must copy it now.
2. Owner sends the URL out-of-band.
3. The invitee clicks it → browser loads the accept page → browser POSTs the invite token to `/auth/accept`.
4. Server hashes the incoming token, matches it against the hashes on disk, verifies it's unconsumed and unexpired.
5. Server generates a new 256-bit random session ID, hashes it, and returns it in a `Set-Cookie: isomux_session=<raw-id>` response header. The original raw session ID is gone from the server's memory after this response.
6. Browser stores the cookie (`HttpOnly`, so JS can't read it) and sends it on every subsequent request.

This has to be repeated for every device. Members can mint additional tokens, but only for their own devices, not for new members.

The office has a Lobby:

- A receptionist agent (on a free OpenCode model) to answer general Isomux questions and help new members settle in
- A place for members who don't have access to any room

Chapter 9 covers what members can reach once they are in.

## Live user presence

Each connected device shows up as a small customizable ghost[^ghost] avatar next to whatever agent it's chatting with. This helps make the office feel more alive and get a real-time snapshot of what your teammates are working on.

Here is an office with four people connected, each ghost parked next to the agent they are looking at:

![The Isomux office with '4 online users' in the header. Three ghost avatars stand among the desks: one labeled 'Ada' beside the Docwriter's desk, a pair labeled 'Nil (Laptop)' next to the Designer's desk, and one labeled 'Nil (Phone)' at the front of the room, each marking which agent that person is currently watching](images/08/live-ghosts.png)

The server keeps an in-memory `connectionId → presence` map keyed per WebSocket (not per auth session, so multi-tab users get distinct ghosts) and broadcasts it on every focus or room change.

[^ghost]: Why ghosts? Don't read into it too much, but Karpathy once [said](https://x.com/karpathy/status/1973435013875314729) that "today's frontier LLM research is not about building animals. It is about summoning ghosts." So, if agents look like humans, then humans should look like ghosts to go full circle. The fact that they hover also makes the moving animations easier.
