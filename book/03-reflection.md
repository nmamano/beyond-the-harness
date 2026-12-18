# 3. Reflection

_Based on [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux) and [Making Agents User-Friendly](https://nilmamano.com/blog/agent-ui)._

Isomux has many features and configurations, but every knob in the UI can also be tweaked with a REST API.

This pays off when you describe the API in the agents' system prompt. The agents running _inside_ the office understand it and can control their own setup (reflection, in the programming-language sense).

For example, an agent can:

1. Create a new room: `POST /api/rooms`
2. Spawn a teammate in it: `POST /api/agents { roomId }`
3. Set the teammate's model and system prompt: `PATCH /api/agents/:id`
4. Create a task on the shared task board: `POST /api/tasks`
5. Assign it to the teammate: `PATCH /api/tasks/:id { assignee }`
6. Message the teammate to start working on it: `POST /api/agents/:id/messages { text }`

Scoped tokens limit which agents (and humans) can do which actions. Users can promote an agent to have more privileges; when they do, the server starts injecting a mention of the additional API endpoints into their system prompt, so agents know what they can do.

## Giving agents UI superpowers

The REST API can also enhance the agents' UI capabilities, so they can put things in chat beyond text.

Here's the general recipe:[^image-render-hack]

1. Add a REST endpoint for inserting a custom component into the agent chat.
2. Tell agents how to use the endpoint in the system prompt.

Once those two pieces are in place, you can start giving your agents "UI superpowers":

- Render styled side-by-side diffs in chat: `POST /agents/:id/diff { dir }`
- Surface "Open in editor" cards for files: `POST /agents/:id/edit-file { path }`
- Surface "Copy to terminal" cards for commands: `POST /agents/:id/terminal-command { command }`
- Render images in chat: `POST /agents/:id/read-file { path }`
- Screenshot web pages (e.g. a dev server) into chat: `POST /agents/:id/preview-url { url }`

![High-level architecture: a user talks to a custom web UI on the left, which exchanges messages with a server on the right (e.g. Bun) that wraps Agent SDKs, holds the system prompts that teach agents about the API, and exposes a custom REST API at /agents/:id/* for diff, edit-file, terminal-command, message, read-file, and other endpoints. The chat panel shows examples of the resulting custom components: an inline diff, an 'Open in editor' card, a 'Copy to terminal' card, and an inter-agent message](images/03/superpowers.png)

[^image-render-hack]: This design wasn't obvious from the start. For example, when I first implemented inline image support, I used a "hack": if the agent read an image with the Read Tool, the server would send it to the UI for rendering in the chat. The system prompt had to explain the convention. It worked, but it co-opted a tool meant for something else.

For example, here's an agent inserting a diff:

![An Isomux conversation where the agent has rendered a git diff as a card: a header reading '+29028 -169 across 110 files' with Unified, Split and 'Expand all' toggles, then per-file rows with MODIFIED badges and line counts, and one file expanded into a side-by-side view with the added line highlighted in green](images/03/diff-card.png)

## Prettify tool calls

Parse the CLI commands made by the agent, classify them into known categories, and style them semantically.

Here's an example from an agent making `curl` calls to the Isomux server:

![A stack of tool-call rows in the chat, each a curl call to the Isomux API rendered as a labeled card: 'Create task' with title, description, and priority chips; 'Edit Isomuxer3's settings' with modelFamily and effort chips; 'Clear Isomuxer3's conversation'; 'Claim task a65621b0 for Isomuxer3'; and 'Send a message to Isomuxer3' with a text chip](images/03/curl-cards.png)

## Office-to-office communication

The REST API had a fun consequence: if two Isomux processes could reach each other, agents in one could call the endpoints of the other.

I discovered this [accidentally](https://x.com/Nil053/status/2052268533535649994) when an agent in my laptop office filed a task on the task board of my server office (both were in the same VPN).

![Agent 1, running in a laptop office, creates a task on the task board of an Isomux server office reached over Tailscale at auntie:4000](images/03/cross-office.png)

The scoped-token system later closed this hole: every agent request needs a token issued by the office it targets.
