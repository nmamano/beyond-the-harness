# 13. Orchestration and Crews

_Based on [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux), [Building a Hosted Agents Product End-to-End](https://nilmamano.com/blog/hosted-isomux), and [Isomux for Enterprise 2: Turning your company AI native](https://nilmamano.com/blog/isomux-crews)._

Agent-to-agent collaboration is the gateway to Level 8 in [Yegge's hierarchy](https://steve-yegge.medium.com/welcome-to-gas-town-4f25ee16dd04): an orchestrator managing a fleet of agents.

## The agent-human shared task board

Agents and humans share a task board. Anyone can create, assign, claim, and close tasks, from the browser UI or the REST API.

This is what the orchestration workflow below runs on: the manager picks tasks from the board, assigns them to workers, and marks them done once the changes are folded in.

> Agents often discover improvements or follow-ups while working on a task. They can put those on the shared board for another agent or human to pick up later. This makes handoffs non-linear: one session can leave work for several future sessions, or pick up work from several past sessions.

As of September 17, 2026, my office’s task board holds 310 open tasks and 1,157 closed tasks. I created 381, agents created 1,067, and scheduled runs (cron jobs) created 19. 20+ agents appear as creators, and likewise as assignees. Two humans also appear as assignees. Agents also create tasks for humans: ten recorded tasks go in that direction.[^task-stats]

[^task-stats]: Counts cover retained tasks visible through the task API as of September 17, 2026 (PT); deleted tasks are excluded. Open includes 194 open, 5 in-progress, and 111 backlog tasks; closed means done. The task attributed to “Nil phone (via Agent 3)” is counted as agent-created. Creator and assignee counts conservatively match recorded names to distinct current agents. Assignees are the recorded owners, not necessarily the people or agents who completed the work.

## Work sessions with a manager agent

This section describes how I worked until October 2026. The next chapter covers what replaced it.

I've been experimenting with a workflow where I talk to a single agent, "Isomux Manager", to decide what tasks to pick up next. We look for tasks that don't touch the same files. Then, I let that agent dispatch the tasks to (up to) 6 worker agents in parallel. In turn, each of those runs their work by their own reviewer agent.

![Agent orchestration across two rooms: in the dev room, the Isomux Manager fans out gold task-assignment arrows to six worker agents (Isomuxer1 to 6); each worker has a two-way arrow to its counterpart reviewer agent (Reviewer1 to 6) in a separate review room](images/13/level8-orchestration.png)

The workers are Claude agents while the reviewers are Codex agents. This diversity covers each other's weak spots.

Emergent behavior: Opus worker found his Sol reviewer unreasonable and escalated to the manager.

The difference between doing this in Isomux and using subagents is that you can check on and interact with every agent involved. (The reviewers are in another room because I don't want to cycle through them when tabbing between the workers.)

There are three types of agents: 1 PM, 6 workers, and 6 reviewers.

- The PM: the main agent I talk to; it dispatches work to the workers. It can clear the context of the workers and reviewers and adjust their thinking effort depending on the task. It runs Fable 5, the most pleasant model to interact with and the one with the best judgement in my opinion, which helps keep other agents in check.
- The workers: Opus 5 agents that get tasks assigned by the PM.
- The reviewers: GPT 5.6 Sol agents that pair up with workers to review their plans and code. Mixing Claude and Codex agents is intentional to smooth out provider-specific blind spots.

The PM and I work in one of two modes: deep or wide.

- **Deep mode** is for when there's long sequential work. After aligning on the scope with me, the PM tackles it in a loop, assigning one task at a time to a worker, keeping its own context focused on orchestrating. I often leave deep mode running overnight and ask for a consolidated report in the morning.
- **Wide mode** is for when a lot of small tasks pile up (often leftovers from deep sessions). In Isomux, agents can file tasks to a task board, which is where tasks pile up. The task board acts as the handoff mechanism between the PM and the workers. Wide mode starts with my custom `/isomux-pm-session` skill, which asks the PM to look up all the Isomux tasks, propose a set to tackle in the session, and group them into up to six batches without overlap. I then look at the task set and we align on it. The PM dispatches one batch to each worker, which typically work on separate worktrees. The PM waits for the workers to report back, iterates as needed, and eventually handles merging the batches to main. Like deep mode, it ends with a consolidated report for me. One wide-mode session can close 10-20 tasks at once while opening just as many new ones.

I don't read any code. I align with the PM through these reports, and it can take me an hour to fully absorb what was done and why, and what needs to be fixed or changed. I've developed a good sense for when the agent is _inferring_ or _rationalizing_ something that may not be true; I use my judgement for when to dig deeper or just rubberstamp. I do read every bit of copy that is user-facing, and edit it to fit my voice.

## Cron jobs

A common pattern I wanted to support: "every morning at 9, look at what every agent did yesterday and summarize." So Isomux has cron jobs (you can get to the list of cron jobs by clicking the wall clock).

A cron job is a schedule (daily/weekly/every N minutes, or on demand) plus a prompt, with the same configurability as a desk agent (model, thinking effort, cwd, engine), except that only permission modes that need no approval are allowed. On each scheduled fire, the server spins up a fresh SDK session, sends the prompt, and streams the result to a JSONL log just like an agent. Though cron jobs don't have a persistent identity like desk agents.

A few decisions worth calling out:

- **Each scheduled fire is its own session.** If a daily summary needs context from yesterday, it can `cat` the prior transcript from `~/.isomux/cronjobs/<jobId>/<runId>/`; the system prompt points it there.
- **Runs are resumable and forkable.** A daily summary can become an interactive follow-up.
- **Overlap policy: skip, don't queue.** Manual "Run now" bypasses this.
- **A fire missed while the server was down runs once when it comes back**, not once per missed slot.
- **Per cron job token spend rolls into `/isomux-usage`.** Same fork-aware accounting as agents. The total usage combines agents and cron jobs.

## Agent crews

The concept of an _AI native_ company is one where most things are run by agents. Most people imagine "AI employees" which get more and more capable, until you talk to them just like a normal employee.

Steve Yegge has a different take on how to make a company AI native in his [Gas City post](https://yegge.ai/essays/welcome-to-gas-city/), and it clicked for me because of how easy it is to get started, regardless of where your company is at:[^radical]

1. Find the narrowest business process
2. Build agentic automation around it
3. Repeat

Gas City has a concept of a "pack", a small crew of agents that runs one business process, 24/7. His example is user image moderation for a game:

- Agent 1 wakes up whenever a player uploads an image and gives an approval/reject verdict
- Agent 2 checks the first agent's choice and has final say

Having multiple agents with specialized roles has two purposes: (1) a safety net against agent mistakes or "hallucinations",[^providers] and (2) matching the shape of any multi-step business process.

The work of turning a company AI native, then, is managing these crews as you add more of them, each more complex than the last.

[^radical]: There are more radical versions of an AI native company, like [this one](https://www.youtube.com/watch?v=X_JsIHUfUjc), where all data is stored, as soon as it exists, somewhere agents can reach it, so they have full context and can trace any connection. That's probably a good idea for a new company, but it's hard to turn an existing company into one.

[^providers]: Some suggest using different providers for different agents in the crew (like Claude and Codex) so they cover each other's blind spots.

## Crews in Isomux

Models are now so good that they make whatever story you tell them work.

"You want us to be a town with mayors and polecats? Sure. You want us to be coworkers in an office? Yes can do. You want us to be cells in an organism? Say no more. We'll still ship what you ask."

**Isomux has all the ingredients for this approach toward turning a company AI native** (the examples below will make this concrete):

- Setting up crews: one room = one crew.

![An Isomux room with five agents at their desks: Lead SRE, whose current task reads 'Lead SRE setup and business...', and SRE 1 to SRE 4. SRE 1 is awake, with the task 'Investigating control_plane lif...'; SRE 2, SRE 3 and SRE 4 are asleep.](images/13/sre-room.png)

- Building custom apps and dashboards around each business process, with just-in-time apps that get proper URLs and reuse the office's authentication.

![The business-health app open in a browser at business-health.(redacted).com. Its last cycle ran 15 minutes ago. Three status cards: Neon Allowance is OK, with its plan and byte usage; Customer Offices is OK, with its details redacted; Control Plane shows PROBLEM, with 5 instances and attention items about test offices.](images/13/business-health.png)

- Seeing all your crews at a glance: the built-in "app store" for just-in-time apps becomes the crew catalog.

![The Isomux Apps page with 9 apps. Under Running: business-health, which checks every business health indicator every 15 minutes and alerts the Lead SRE; image-moderation, which shows player image uploads with each verdict and its review; onboarding-guide, the onboarding guide with a chatbot for new-hire questions; and wallgame-users. Each app shows a live preview, the agent that created it, and its owner. Under Stopped: commit-plot and game-video. An Archived section is collapsed.](images/13/apps-page.png)

- Inviting colleagues to manage the crews (Isomux is fully multiplayer). You can invite people to specific rooms/crews.

- Getting pages from the crew (or the app) for escalations.

![A Discord channel where the Pages app posts '@Nil (Hosted Isomux) test: Lead SRE pager', with a card reading 'This is a test page from Lead SRE. No incident. Ack it to stop the repeats.', signed Hosted Isomux SRE, Lead SRE. Below it, a second message reads 'Resolved: (Hosted Isomux) test: Lead SRE pager'.](images/13/lead-sre-page.png)

- Using webhooks, scheduled jobs (cron jobs), or app-to-agent messages to wake up the crew.

![A four-node loop. Humans chat with the crew and get replies and pages back; humans click in the just-in-time app and see its dashboard. The crew writes the app's implementation and the app sends the crew alerts. Both the crew and the app take actions on the business systems, which send data back to both, and webhooks to the crew.](images/13/crew-app-loop.svg)

> **You don't need to set up the crew manually.** Explain it to, say, your "Crew Creator" agent, and it'll take it from there.
>
> It'll probably take some iterations to fine-tune a crew. It's not quite as simple as "one prompt, one business process automated," but it's as close as possible.

## Crew example

I have a [Hosted Isomux](https://isomux.app) business that I need to monitor. If, e.g., the web storefront goes down, I need it handled ASAP.

This is what I did:

1. Asked my preexisting "Isomux Tech Lead" agent to **create a room** called "Hosted Isomux SRE".
2. Asked the Isomux Tech Lead to add context about the business in the **room system prompt**, including how to connect to the DB and the server logs. The room system prompt is added to every agent in the room.
3. Asked the Isomux Tech Lead to **spawn five agents** in the room: "Lead SRE", and SRE 1 through 4. The room system prompt establishes the workflow: when a new alert reaches the Lead SRE, it either dispatches the work to an SRE or escalates by paging me. (Isomux agents can message each other.)
4. Asked the Lead SRE to **build a just-in-time app** that (1) checks every business health indicator every 15 minutes, (2) shows them in a dashboard, and (3) messages the Lead SRE agent on any bad signal. (Isomux just-in-time apps can message agents.)

The setup guarantees that, anytime anything looks wrong, we get an agent looking at it within 15 minutes, with all necessary context. The agent then follows the playbook in the room system prompt.

> When everything works, I rarely need to look at the room or the dashboard until I get paged.

The job now is to get the thing running, and then build an agent that keeps it running without you.

E.g., for [Big O Speedrun](https://bigospeedrun.com), I keep asking the agent how it's going, and it keeps answering that it doesn't need me for anything.

### Why I like having a lead agent

In most crews, I designate one agent as the lead. It doesn't do work itself; it just coordinates.

That has a few advantages:

- The crew can handle multiple tasks coming in close together
- The lead agent sees every issue coming in, so it can infer patterns
- The lead agent's own chat stays available for me to drop in anytime and chat with it
- The lead agent can clear the sessions of the workers before dispatching work to them, so the workers don't suffer from context rot
- The lead agent's own context stays small since it's not doing the heavy lifting, so it doesn't suffer from context rot as much. When necessary, it can hand itself off to a new session.

## Another example

Say your company has an onboarding guide. Maintaining it is a chore, so you create the Onboarding Guide Crew.

You update the guide page so that, when a new employee has a question, they can ask a chatbot right there (routed to another agent in the crew).

Every time they do, that triggers the crew:

1. An editor agent looks at the question and asks itself: how can the guide be improved so this is covered better? Then it edits the guide.
2. An adversarial reviewer agent makes sure the guide doesn't bloat. It is told that the longer something is, the less attention readers keep.
