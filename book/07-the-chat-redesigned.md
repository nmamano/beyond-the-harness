# 7. The Chat, Redesigned

_Based on [Making Agents User-Friendly](https://nilmamano.com/blog/agent-ui) and [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux)._

I'm obsessed with how to design systems for interacting with agents. In particular, how can we make agents more accessible to non-technical folks?

Here's a list of ideas for the chat itself, ending with two experiments.

## What the chat shows

### Hide the tool calls

Non-technical people never look at the steps. They want to skim the conversation.

So, Isomux collapses all the tool calls between two replies into one line:

![A conversation with a Family Calendar agent in the Isomux demo office. Lena asks for a birthday dinner at the usual place, a small line reads '4 steps' with an expand triangle, and the agent's reply follows in plain language. Victor writes that he will pick up Grandma, a line reads '1 step', and the agent confirms](images/07/steps-collapsed.png)

Messages with other agents go in the same line, with their faces:

![A single collapsed line in an Isomux conversation: the faces of two agents, then '2 agent messages · 2 steps' and an expand triangle](images/07/agent-messages-steps.png)

Technical users can expand the line.

### Context as battery metaphor

Non-technical people can think of "remaining context" as being like their phone's battery - when it starts to run low, they need to start looking for a good stopping point and recharge.

![The Isomux conversation header showing the model name 'Opus 4.8' next to a nearly empty battery icon and '24%', with a red arrow pointing at the meter](images/07/context-meter.png)

For models with 1M context windows, the Isomux server lets agents know when their remaining context drops below 50% and 25% so they can start steering the user toward a good stopping point.

**Bonus:** Also include a usage pill which defaults to whichever limit is most constrained (5h vs weekly). This is especially convenient when using agents from multiple providers.

![A pill in the Isomux header showing subscription usage, with a dropdown to pick which limit to display](images/07/usage-pill.jpg)

### Make vertical navigation less painful

When the agent produces a long answer, show the user's latest message anchored at the top for context on what the agent is responding to. Click to navigate there (a new button should appear to return to the bottom).

![The top of an Isomux conversation with Isomux Brainstormer. Below the header, a sticky bar pinned above the scrolling transcript reads 'you: Ok, now do a writeup of the cleanedup version of the idea', with a red arrow pointing at it. The transcript underneath scrolls past it, showing the agent's reply and its next tool calls](images/07/sticky-latest-message.png)

### Make the harness surface observable

Users should be able to observe:

1. How much storage the system is using on their behalf.
2. A breakdown of where their usage is going.
3. The exact system prompt it is passing to their agents.[^gemini]

[^gemini]: Gemini had a bug where only some models saw the custom instructions, so I added a line in my custom instructions saying "My name is Bongo, I like being addressed by my name". I knew if the custom instructions made it in based on whether the chatbot called me Bongo.

Isomux has commands `/isomux-storage`, `/isomux-usage`, and `/isomux-system-prompt`, but a proper page is better than a markdown table in chat.

Here's the storage interface for Isomux:

![An Isomux 'Office Storage' page. A 'What is on disk' section reads '8.0 GB total, 2.1 GB of office state, plus 5.8 GB outside it', then a table: conversation transcripts 435.4 MB, chat attachments 854.6 MB, session metadata 7.0 MB, Codex home 726.0 MB, cron job history 22.2 MB, memory 1.9 MB, everything else 121.4 MB, total office state 2.1 GB. Below that an 'Outside office state' section lists backups at 5.8 GB, and a 'Delete old files' section warns in red that deletion is permanent](images/07/office-storage.png)

Observability is also why Isomux memories are easy to find and edit in the UI (as opposed to, e.g., stored in a vector database).

**Bonus** (while we are talking about storage): if the system stores important state, think about handling backups.

## What the user no longer has to do

### Don't make users memorize skills

Give them a UI to find their skills, sorted by what they use most.

![A popover above the chat input with a filter box at the top and a 'Most used' section listing slash commands with usage counts and one-line descriptions: /clear at 817 uses, /context at 144, /pair-programming at 92, /diff at 82, /grill-me at 33, /subagent-review at 22, then a 'Commands' section below](images/07/skills-button.png)

Skills only apply at the beginning of a chat message, so the "Skill" button near the input area disappears once the user starts typing.

Showing usage counts is oddly satisfying. I'm almost at 1000 /clear's :)

The most common skill is /clear, so I actually made it into an "End" button in the UI.

For browsing, editing, and creating skills, there's a full skills page:

![The Isomux Skills page. Tabs at the top read 'All agents 5', 'Commands 20', 'Claude 1', 'Codex 0' and 'OpenCode 0', next to a search box and a green 'New skill' button. The left column lists user skills (/release-notes used 12 times, /standup used 4 times) and skills built into Isomux (/grill-me, /handoff, /wrap-session), each with a one-line description. The right pane shows /release-notes with its SKILL.md path, Preview, SKILL.md, Edit and Delete buttons, and the rendered skill: four numbered steps for drafting release notes](images/07/skills-page.png)

**Bonus:** it's especially important not to make users memorize skill parameters, such as how to specify a cron job interval. Cron jobs should have a proper UI.

![The Isomux Cron Jobs tab, with columns for name, schedule, last run, next run, run count and owner, plus Run and Edit buttons per row. Three jobs: 'Subscription Ping' every 5h with 503 runs and the next one in 3h 26m, 'Daily Office Summary' daily at 06:00 with 103 runs, and 'Weekly PR triage' weekly Mon at 09:00 with 13 runs](images/07/cron-jobs.png)

#### Where skills come from

In Claude code, skills can come from a few places, some hardcoded and some discovered dynamically.

There is a hierarchy that determines which one you see if there's a name clash. From highest to lowest priority:[^1]

[^1]: MCP skills and commands live in their own namespace so they never collide with skills (e.g. `/mcp__github__list_prs`).

1. **Hardcoded commands**: `/clear`, `/resume`, etc. These are not actually skills because they are not a prompt - the logic is hardcoded in the CLI tool.
2. **Enterprise skills**.
3. **User skills** (`~/.claude/skills/`).
4. **Project skills** (`.claude/skills/`). They are based on Claude Code's cwd.
5. **Claude code bundled skills**: `/review`, `/simplify`, `/loop`, etc.

In addition to dynamically fetching all these skills (except Enterprise), I have added my own tier of **Isomux-bundled skills**, which have priority 4.5. See the collaboration skills in Chapter 6 for examples.

### Stop making users copy-paste

- Selecting text in the conversation (or the terminal) should offer a "Cite" tooltip to drop it in the chat.
- When an agent wants you to run a command, it should offer you a button to run it (or at least to copy it to the terminal).

![An Isomux conversation showing a 'Copy to terminal' card: a row with the command 'git log --oneline -5' at a shell prompt, a copy button, and a green 'Copy to terminal' button. Below it, a sentence in the agent's reply is selected and a 'Cite' popover has appeared over it, and the selected text is shown quoted in the composer at the bottom](images/07/copy-to-terminal.png)

Agent-to-agent communication (Chapter 6) eliminates most copy-pasting _across_ agents.

**Bonus:** Make it easy to copy content to the clipboard anyway. There should be a copy button on each message, each markdown block, and for the whole conversation.

### File attachments

This feature goes two ways: (1) the agent shows us images or lets us download files, and (2) the user uploads files to the agent.[^scp-substitute]

[^scp-substitute]: Useful in the remote-server setup, for transferring files to the server without needing `scp` or similar.

For (1), imagine that we ask the model to make a plot and show it to us. The model can write a Python script with matplotlib and generate a .png. But then, how does it show it to us? It uses the REST-API-for-UI pattern from Chapter 3: a dedicated endpoint the agent calls on a file path, and the file renders inline in the conversation if it's an image. Otherwise, it shows as a "download" chip.

For (2), any file type works.

The upload path itself is what you'd see in typical chatting apps: files never travel over the WebSocket - only metadata does. The browser sends files via multipart HTTP POST to `/api/upload/{agentId}`, and then the server saves them to a per-agent `files/` directory (identical re-uploads are deduped) and returns attachment metadata. On the frontend, the "send" button is blocked while uploads are in progress.

When it's time to send the message, each attachment becomes one line with its name, type, size, and saved path. The agent opens a file with its own tools only if it needs it, so unused files cost no context.

### Built-in editor

A built-in editor is especially convenient with a remote server. The editor side panel opens files in CodeMirror, an open-source web editor component. Humans can open files via `/isomux-edit <path>`, while agents can `POST /api/agents/:id/edit-file` to offer an "[Open in editor]" card.

![Built-in editor side panel in Isomux](images/07/built-in-editor.jpeg)

### Voice both ways, on every device

Rambling at agents is now a legit way of working, so voice input is a must.

One advantage of a browser-based frontend is that you can lean on the browser's speech-recognition and speech-synthesis APIs. They are not great, but they are free and built-in.

Users can also switch to more accurate speech recognition and better voices with integrations.

### Put every integration on one page

Non-technical users won't edit a config file to connect their agents to things.

The Isomux Integrations page covers the following:

- Model providers (Claude, Codex, OpenCode)
- MCP servers
- Secrets and environment variables
- Voice (the browser's speech APIs or OpenAI)
- Browser use: agents work in a tab of your own Chrome
- Computer use: agents use apps on your Windows computer or Mac
- Chat apps: WhatsApp, Discord and Telegram
- GitHub issues, the pager and API tokens

You can test each one from the page.

![The Isomux Integrations page in the demo office. A left column lists Model providers, MCP servers, Secrets, Variables, Voice, Browser Use, Computer Use, GitHub issues, Pager, API tokens and Messaging. The Model providers tab is open: 'Set up what agents can use, for the office and for each member', and a Usage card with a bar per account showing weekly and 5-hour use, for two office-wide accounts and the members Marco, Lena and Omar](images/07/integrations-page.png)

### Resume after usage limits

When an agent hits a usage limit, it should continue by itself after the limit resets.

**Bonus:** You know when you hit the 5-hour limit one hour in, and wonder what to do for four hours? This is a bit cheeky, but a cron job that pings each provider every 5 hours is a slight improvement: this way, the 5h window resets on average 2.5h after you start working.[^interview]

[^interview]: One time, I had a vibe coding interview and timed my 5-hour reset to fall in the middle of it.

## Sessions

### Session hygiene

After a session, there are often loose ends:

- Follow-up tasks
- Lessons learned that must be remembered
- Committing, pushing, and/or deploying changes
- Cleanup of files or processes created during the session
- Notes the user must see and might have missed
- Creating a handoff prompt for the next session

Use a `/wrap-session` skill to tie loose ends. In particular:

- Tasks need a place to go, like a built-in task board where they are easy to pick up in the future
- Durable lessons go to memory

This is what Isomux's human-agent shared task board (Chapter 13) looks like. Every work session starts and ends here:

![The Isomux task board, headed 'Tasks, 33 shown', with a quick-add input scoped to the room 'Nil's Projects' and filters for room, status, assignee, and search. Below, a table of tasks with status dot, priority, title, assignee, author and age. Most rows read 'WallGamer · for Nil', showing agent-filed tasks alongside ones Nil filed himself](images/07/task-board.png)

#### Compact vs Handoff

After a compact, the agent sees a summary while the user still sees the whole conversation. A handoff to a fresh session is more honest: the user and the agent see the same context.

In Isomux, a handoff can happen in three ways:

- Humans can trigger it with `/handoff`.
- Agents can trigger it themselves.
- Isomux can trigger it if auto-handoff is enabled (it is by default): when an agent's context fills up, the agent writes a brief and continues in a fresh session that starts from it.

### Conversation branching

Sometimes you send a message and wish you'd phrased it differently. In Isomux, you can click edit on any past user message to fork the conversation from that point.

The SDK has a `forkSession` function that copies a session transcript up to a given message. For the edge case of editing the very first message, there's no predecessor, so we just start a fresh session.

A key decision was how to handle logs. Since we want to preserve the existing conversation, we can't just delete all posterior messages. Instead, we create a new session. The naive approach is to copy all the parent entries into the fork's JSONL file. But that duplicates data, which inflates disk usage and pollutes search results. Instead, each session's JSONL only stores its own entries. When displaying a forked session, we walk the `forkedFrom` chain in `sessions.json` and assemble the full history from ancestors at display time. Chain depth is typically 1-2 levels, so the overhead is negligible.

When looking at the list of past conversations to resume, forked sessions get a `↳` prefix, and sessions that have been branched from are dimmed with a "(branched)" label.

## Experiments

### Experiment: slide mode

Agents yap too much; users tune out. _Slide mode_ forces the agent to design a single slide for each turn. E.g.:

![An Isomux conversation in slide mode. The agent's turn is rendered as a full slide titled 'Three missing pieces explain two of the three warnings', with a 'Confirmed flags' column of three findings on the left, a comparison table of wallgame.io against isomux.com on the right, and a green 'Recommended action' panel listing three numbered steps. A '2 / 2' pager sits underneath, and the composer placeholder reads 'Message, appears as the next slide'](images/07/slide-mode.png)

I don't use slide mode much because generation is too slow. Attempts to speed it up degraded slide quality too much.

### Experiment: continuation variants

The model produces probabilities for every token. How can we use that?

I tried coloring the lowest-probability words and letting the user swap in the alternatives the model almost picked.

![A chatbot answer about Nietzsche where one word, 'concept', is highlighted in red; a popover shows it was picked at 0.8% probability and lists the alternatives the model almost picked instead, each with its probability and a preview of how the answer would continue: 'importance' at 88%, 'idea' at 6.4%, 'role' at 2.7%, 'need' at 1.3%, 'will' at 0.6%](images/07/2-alternatives.png)

The problem is that low probability doesn't correlate with "likely mistake or hallucination." It's more often a signal of stylistic freedom, like "vibrant" vs "beautiful."
