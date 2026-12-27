# 11. The Personal App Store

_Based on [The Personal App Store](https://nilmamano.com/blog/personal-app-store) and [Isomux for Enterprise: Agents for Normies](https://nilmamano.com/blog/isomux-enterprise)._

Isomux has an app store for vibe-coded software: you ask an agent to make a web app, and then other users in your office can see it on their browsers or install it on their phone's home screen in one click.

![The Apps page with six running apps in two columns: business-health, commit-plot, game-video, loop, policy-elo and todo. Each row has a thumbnail of the app with an open icon, the app's name, its short address under office.example.com, a one-line description, the agent that created it and the owner, and a menu button. Filters at the top read 'Only mine' and 'All rooms'](images/11/apps-page.png)

In this chapter, I explain how that works; and, more broadly, I make a case for **personal app stores as a meta-harness feature**.

## Personal software

The terms _software-for-one_, _personal software_, and _just-in-time software_ all represent the same concept: an app spun up by an agent on the spot, for a specific user and use case.

This category became possible when agents started one-shotting simple apps, and it supplements the LLM's default way of interacting with you. Chat is not always the best interface!

Say you are planning a trip. The agent can build a web app showing the itinerary, find an unused port, and point you at something like `localhost:5173` to see it.

Despite their simplicity, personal software has some cool features that normal software doesn't. Here's the core architecture:

![A four-node loop. The user sends natural language inputs to the agent and gets natural language outputs back; the user sends interactive inputs to the just-in-time app and gets interactive outputs back. The agent writes the app's implementation and the app sends the agent notifications. The agent maps natural language requests to structured state updates and reads back data to base answers on; the app writes state updates and reads back data to display.](images/11/agent-app-loop.svg)

The full graph is not needed for every app, but it can be convenient:

- You can engage with the app via **both natural language and an interactive UI**. Consider a to-do app. Sometimes, you want to look at a dashboard and tick items off. Sometimes, it's better to _ramble at_ the agent and let it figure out how to map that into to-do list updates.
- The arrow going from the app to the agent forms a **closed loop**: agents can build apps that message them back (we'll see how soon). For example, imagine a service monitoring app that messages the agent when a health metric crosses a threshold.

Personal software is typically _vibe coded_ (the user often doesn't even know the tech stack), and version control is optional.

My recipe: I set up a dedicated, always-on agent on my server for the new software. In my case, it's an Isomux agent, so it builds memory about the software across /clears.

I ask it to build v1: a minimal always-on web server, with state as raw files on the local file system, and a browser UI served on a port. The agent fully owns the tech stack and data format - I push back if it wants me to engage with that.

I keep refining the UI by talking to the agent, asking for features as I want them.

## Scaling Personal Software

As people reach for personal software more and more, we hit some scaling pains:

- A **port coordination problem**: ports are hard to remember, can collide, and are hostile to non-technical users.
- A **lifecycle problem**: depending on how agents spin up apps, the apps may go down when the user clears the session.

In fact, personal software benefits from many meta-harness features: 24/7 access independent of the agents, multi-device support, and human collaboration with authentication.

### The App Orchestrator

The clean solution is an **app orchestrator module in the meta-harness itself.** The meta-harness already solves the hard parts! That is:

- An always-on box
- accounts and permissions
- multi-device
- an API agents already call

The app orchestrator piggybacks on all of that and adds centralized port assignment. Ideally, it also hides ports from the end user and shows them a nice UI with all their apps: the **personal app store**.

![One box labelled meta-harness, noted as the always-on host. Inside it are two runtimes side by side: a group of agents on the left and a group of apps named todo, commit-plot, and business-health on the right. Between them run the two legs of a loop. On the outbound leg the agents register apps with the app orchestrator, which assigns ports and keeps apps alive, and the orchestrator runs them. On the return leg an app calls message queueing, which queues if the agent is busy and then delivers to the agents. Below, users reach both runtimes with one login from any device.](images/11/port-problem.svg)

How it works:[^details]

[^details]: Implementation details are at [agent-apps-design.md](https://github.com/nmamano/isomux/blob/main/internal-docs/agent-apps-design.md).

- The app orchestrator manages an app registry.
- The agents register apps _by name_ via the meta-harness API (which they know about via the meta-harness system prompt).[^no-lock-in]
- The orchestrator finds a free port for the app and gives it a name-based URL, like `metaharness-url/todo-list` (`metaharness-url` is where you manage your agents).
- Apps share the lifetime of the meta-harness, not the agents. They survive individual sessions.
- Apps ride the same authentication as the meta-harness, so privacy and multiplayer features come for free.[^room-visibility]
- The user can install an app on their phone's home screen, like a native app.[^home-screen]
- The meta-harness UI includes a page where the user can see and manage all their apps, like a personal app store.
- Each app has a chat widget, so the user can talk to the agent that built it without leaving the app. The user can paste screenshots of the app into it.

[^room-visibility]: The way it works in Isomux is that the office owner can see apps registered by every agent, whereas office members can see only apps registered by agents in rooms they have access to.

[^home-screen]: Isomux is a PWA (Progressive Web Application), so "Add to Home Screen" installs it as a native app. Each app inherits this behavior, so "Add to Home Screen" works on them too.

![The chat widget open on this blog's preview app. The panel is titled 'Chat with Personal Site Agent', with 'Open without chat' and 'Install as app' links, and notes that the chat is shared with members of the agent's room. It shows a screenshot the user pasted and the agent's last reply about the post in review. Below are a message box with a draft reply, a hint to paste a screenshot, and Attach image and Send buttons. A 'Chat' button with the agent's avatar sits in the bottom-right corner.](images/11/chat-widget.png)

Meta-harnesses often have API endpoints for messaging agents, which means that the infrastructure to implement the [closed-loop](#personal-software) is already there.

[^no-lock-in]: Note: there's no lock-in to Isomux for running the app. It remains a standalone app that can run outside Isomux.

## Demo

Here is the full workflow in Isomux (follow the captions):

![An Isomux conversation. The user asks for an app that plots their commits over time at weekly resolution, where clicking a week sends the agent a message; further down, a 'Register app' tool call carries the app's name, command, working directory, and description.](images/11/1-ask-and-register.png)

_I ask an agent for a personal-software app **(1)**, and the agent registers it with Isomux **(2)**._

![The Apps page with six running apps in two columns, each with a thumbnail, its name, its short address, a one-line description, the agent that created it and the owner. The commit-plot row is marked with a circled 3, and its creator and owner are underlined in red.](images/11/apps-page-annotated.png)

_The app appears in the Isomux Apps page **(3)**. It shows all the apps I have access to, including ones registered by other agents on behalf of other users._

![The commit plot app is open in a phone browser at its own address, showing weekly commit bars with a rolling average, a selected week's per-repository breakdown, and a button reading 'Ask the agent what happened'.](images/11/3-open-on-phone.png)

_I open the app from my phone. It works because it has access to my Isomux office. Notice the clean URL **(4)**. A button in the app messages the agent back **(5)**._

![The agent's conversation shows a message labeled 'COMMIT-PLOT and APP', which reports the week the user clicked and its commit counts per repository, followed by the agent's answer explaining what shipped that week.](images/11/4-app-messages-agent.png)

_The agent acts on the message, closing the loop **(6)**._

## Examples

This section is to give readers ideas for things they can use personal software for.

> Despite the feature being fairly new, as of 2026-10-28, my office is running **29 apps, built by 25 agents for 5 different users.**[^dunno]
>
> Four guests in my office, including family members, got apps built for them without ever seeing a port, a terminal, or a deploy. They asked an agent for something, and a URL appeared.

[^dunno]: I don't know their tech stacks, but I've seen at least JS and Python apps. I also don't know which ones are on GitHub, if any. As mentioned, these are non-concerns for just-in-time apps.

A cute detail is that the app orchestrator gives each one a different favicon:

![A browser tab bar with seven tabs open side by side, each showing a different favicon: the office itself, then Aurora, Business health, Commit Plot, Wall Game video, and two more.](images/11/app-tabs.png)

### Loop Engineering App

My biggest app runs the development loop (Chapter 14) of Isomux itself.

![The loop app open at its short address, with the chat widget open on the right. The app shows its task-state diagram on the left and a design packet card in the Triage queue in the middle. The widget panel, titled 'Chat with Isomux Curator' with an 'Open app directly' link, notes that the chat is shared with members of the agent's room, shows the curator's last reply summarizing triage decisions, and has a hint to paste a screenshot, a message box, and Attach image and Send buttons. A 'Chat' button with the curator's avatar sits in the bottom-right corner](images/11/widget.png)

The Isomux backlog had hundreds of tasks, so I made an app to help me clear them. It moves them through a pipeline of agents, and only stops for me at triage and sign-off. (The screenshot is from the first version. Since then, triage and sign-off moved from the loop app to the Decision Inbox, as Chapter 14 explains.)

It plugs into the office in many ways:

- **Task board:** the board is the loop's only state. Every 2 minutes, the app gives the next ready task to each free worker agent.
- **Agent messaging:** Agents send "design packets" for tasks to the app, where I triage them. Triage decisions go back to the agents to kick off implementation.
- **Chat widget:** I refine the app as I go by talking to the agent that built it.

### Other Examples

Five personal examples:

![The business-health dashboard, with customer-identifying fields blacked out. Six status cards read OK: Neon Allowance with its plan and byte usage, Customer Offices, Control Plane, Billing, Provisioner with one machine started, and Signup with HTTP status 200. Below them a Customer Offices table lists billing state and paid-through dates.](images/11/business-health.png)

_A monitoring dashboard for Hosted Isomux ([isomux.app](https://isomux.app)). It queries the DB, Stripe, etc. every 30 min, and automatically messages my Isomux Tech Lead agent if there are any issues._

![The policy-elo app: a dashboard titled 'Policy strength across generations' with counters for clean games, policy lines, loadable range and excluded games, a sidebar of toggleable board conditions, and a scatter plot of relative Elo rising across generations.](images/11/policy-elo.png)

_The Elo rating evolution of the transformer I was training for the [wallgame.io](https://wallgame.io) AI._

![A draft blog post on the dev preview of this site. Above a paragraph that starts with 'Principle:' and has a dashed amber outline sits an amber box headed 'Review note - not part of the post' that reads 'Mine (your point): the rewritten principle.'](images/11/review-notes.png)

_A dev preview of my blog, where an editor agent leaves review notes on my draft, and then I iterate with them through the chat widget._

![The Wall Game daily video page for 2026-10-27, marked posted, with a status badge per platform: X, TikTok, Instagram, Facebook, Bluesky and Threads live, YouTube dry-run. Below, four frames from the day's vertical video: a game board with red and blue walls, captioned 'bot thinks it's winning' and 'one wall. 2 to 12', with a red vs blue step counter.](images/11/game-video.png)

_A daily video pipeline for [wallgame.io](https://wallgame.io). An agent finds exciting moments in real games and edits them into short videos with captions, zooms and sound effects. I review videos in the app, approve/reject them with feedback that goes back to the agent, and the app publishes approved ones to various social medias._

![The merge viewer showing the Cube DAG: a cube at the top, with arrows labelled edge, opposite, 90 degrees and 180 degrees leading to the solids each merge makes (pointy cylinder, square torus, 90 degree twist, 180 degree twist), and further arrows down to a pointy torus and a torus with a torus hole. Each solid shows its face, edge and vertex counts. Dashed red arrows mark merges that are not possible.](images/11/merge-viewer.png)

_An interactive 3D viewer for my [merging geometry](https://nilmamano.com/blog/merging-geometry) research._

## Conclusions

The personal app store fits naturally in the meta-harness and doesn't really have any downside, which is rare.[^security] The main pieces were already there; the missing connection was the app orchestrator module.

[^security]: Another major upside is that, by controlling ports at the meta-harness level, you can lock down security a lot more tightly than if random agents are exposing ports willy-nilly.

I expect the idea to catch on or be re-invented by a bigger player soon. If you are building on top of harnesses, copy it!
