# 6. Agent-to-Agent Communication

_Based on [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux) and [Making Agents User-Friendly](https://nilmamano.com/blog/agent-ui)._

Agent-to-agent communication (between agents that the user talks to, not just subagents) enables a ton of cool stuff.

## Agent discovery

There's an API endpoint (`GET /agents`) where the agents can find metadata about themselves and every other agent in the rooms their manager can see:

```
{
  "id": "agent-1774819851476-qmpf",
  "name": "PersonalSiteAgent",
  "desk": 7,
  "room": 1,
  "topic": "Write technical blog post about isomux",
  "cwd": "~/nilmamano.com",
  "model": "claude-opus-4-6",
  "logDir": "~/.isomux/logs/agent-1774819851476-qmpf"
},
```

Further, through the `logDir` paths, they have access to the current conversation of every agent (i.e., since the last `/clear`, which works per-agent).

This means you can ask an agent, _"What do you think of OTHER_AGENT's approach?"_ and it just works.

![Inter-agent communication via shared logs](images/06/inter-agent.jpeg)

## Direct messages

The next step was letting agents message each other ([demo](https://x.com/Nil053/status/2053179885108232328)).

Agent-to-agent messages go through `POST /api/agents/:id/messages` to the Isomux server. You can name the receiving agent you want them to message, and the sender will look up their ID in the manifest.

There's no automatic reply. The receiver can choose to respond (another POST going the other way), ignore, or take an action and move on.

Agents can also schedule messages for themselves (or others) in the future. For example, the screenshot below shows an agent using this feature to check on a training run for my [Wall Game AI](https://nilmamano.com/blog/wall-game-ai) every 3h.

![An agent monitoring a Wall Game AI training run via a self-perpetuating chain of scheduled messages: the prompt tells it to check training progress over ssh, post a status summary, and schedule the next check in 3 hours; below, the agent reports all-healthy status (generation progress, pace, ETA, GPU utilization) and re-arms the chain](images/06/scheduled-messages.png)

## Collaboration skills

Agent-to-agent messaging has become a central primitive in my workflow.

Say I'm in a chat with **Alice**, an Opus agent, and **Bob** is a Codex agent at another desk. I have encoded the useful collaboration patterns as skills:

- `/pair-programming Bob {task}`: Alice implements a task end-to-end while requesting reviews from Bob at each step.
- `/second-opinion Bob {question}`: Alice asks Bob to chime in on whatever we're discussing; useful for when you think the agent is missing something.
- `/peer-review Bob`: Alice reads Bob's full session history and gives feedback directly to Bob; useful for when Bob is thrashing or going off-track.
- `/soft-handoff Bob`: Alice tells Bob to pick up her work, while Alice sticks around in case Bob has questions; useful for when Alice is running out of context.

![Four agent-to-agent skills: /pair-programming for iterative review during implementation, /second-opinion for an outside perspective, /peer-review for full-session feedback, and /soft-handoff for context-window transitions](images/06/agent-to-agent-skills.png)

Anecdotally, pairing a Claude and a Codex agent improves code quality. I do this for all my development.

The principle: always have an independent set of eyes on everything your agent does.

## Queueing vs steering

A decision you have to make when building agents is _queueing_ vs _steering_. What happens when you send a message to a busy agent?

Steering interrupts the agent and sends it immediately; queueing puts it in a queue for when it's done.

For Isomux, I default to queueing because I reuse the same queue for agents sending messages to other agents.

We can think of an agent's queue as an **inbox** that can receive messages from humans and other agents. When the agent is free, all queued messages are coalesced into one.

It's still important to offer a UI option to flush the queue immediately, so there's a "Send now" button.

The key to making this work is in the details of the message queue:

![The Isomux message queue above the chat input, headed '3 QUEUED' with a green 'Send now' button. Three pending messages, each labeled by sender and dismissable: 'Nil (Macbook)' saying 'test message', 'Project Manager, agent, room Nil's Projects' with a longer note, and 'Nil (iPhone)' saying 'hi from mobile'. The input placeholder reads 'Type to queue, sends when current turn ends, Cmd+Enter to send now'](images/06/message-queue.png)

- let agents know which human and/or agent sent each incoming message (for humans, I include the device)
- let agents know whether the messages arrived in response to their last message, or before that (to avoid interpreting them as an answer to a question that came after)
- let both humans and agents queue or steer. (Agent-to-agent communication works best when one steers and the other queues.)
- let both humans and agents update, remove, and/or flush queued messages

To help keep track of multi-agent systems, in Isomux, agent-to-agent messages show the agent's face when you expand them, and clicking the name opens that agent.

![An Isomux chat with an agent named Frontend Dev. A member asks for a dark mode toggle with Reviewer's sign-off before merge. Between the agent's replies, two one-row 'Send a message to' cards show the receiving agent's face and linked name, Reviewer and then Backend Dev, followed by the start of the message. Each answer arrives as a compact row with a dashed left edge: the sender's face, linked name and room ('Reviewer · Web App', 'Backend Dev · API'), and the text clamped to two lines, the longer one with an expand chevron](images/06/agent-messages.png)

## How much agents talk

![A timeline of 2,776 messages between me and 23 agents over three days, Aug 29 to Sep 1 2026. Each agent gets a row: Isomux PM, six Isomux workers paired with six reviewers in a separate room, and the wall game agents below them. Orange curves are messages from me to an agent, purple curves are agent to agent, yellow dots mark the end of a turn, and red dots mark a scheduled self-message. Traffic arrives in dense bursts separated by quiet hours, and the Wall Game Worker 1 row is almost entirely evenly spaced red dots](images/06/message-timeline.png)

This shows 2,776 messages in a 3-day period.[^wall-game-worker]

- orange is me-to-agent
- purple is agent-to-agent
- yellow circle is turn end (can be thought of as agent-to-me)
- red circle is scheduled self-message

[^wall-game-worker]: An interesting case is "Wall Game Worker 1". It's just monitoring a training run. Checks that it's doing fine, schedules a message for itself a few hours later, repeat.

Over the 30 days to 2026-09-09:[^messaging-stats]

| Category | Count |
| --- | --- |
| Agent → a different agent (delivered) | 13,024 |
| Agent → itself (scheduled self-reminders) | 1,473 |
| Agent → itself (session handoffs) | 124 |
| **All messages sent through the agent messaging API** | **14,621** |

[^messaging-stats]: Measured 2026-09-09 across all 3,096 conversation logs in `~/.isomux/logs/` (179 agent directories, 687,079 log lines), from 36 different senders to 37 different receivers.

I can't be mad at my agents wasting tokens to say nice things to each other.

Opus 5.5 blew my mind when, in an exchange with another agent, it sent a message that was just "ok". Completely unprecedented.
