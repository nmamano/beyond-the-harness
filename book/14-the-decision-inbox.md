# 14. The Decision Inbox

_Based on [The Decision Inbox](https://nilmamano.com/blog/decision-feed) and [Loop Engineering](https://nilmamano.com/blog/loop-engineering)._

If you have a multi-agent setup, think about what you are really doing when you talk to your agents: digging through walls of text to fish out the **decisions** and **actions** that need you.

In this chapter, I propose a system that flips this dynamic and makes **Decisions** and **Actions** the first-class citizens, and agents the implementation detail.

I call it the **Decision Inbox**: an inbox of 'Asks' (Decision and Action Packets) aggregated across all your agent workflows.

The pattern is emerging fast (e.g., [1](https://plannotator.ai/inbox/), [2](https://x.com/geclos/status/2128429035038339506), [3](https://x.com/SavannahFeder/status/2127248015446638967)). This chapter covers the theory (developed independently by me). My implementation, the Isomux Inbox, is in the next chapter. In 30 days, I answered 1,882 Asks from 42 agents, and 66% of my answers were exactly the agent's pick.[^numbers]

[^numbers]: From Nov 5 to Dec 5: 63 Asks a day on average (30% answered from my phone), and 168 on the busiest day. Half got my answer within 24 minutes. 1,726 came with the agent's pick, and 1,240 got exactly that pick. 581 carried screenshots or files. Isomux logs every Ask, which is where these numbers come from.

## The workflow

Agents work up to the point where they need you, and then they send you an **Ask**: a decision or action that needs you.

Here's an example from Isomux:

![Two Isomux screenshots, one above the other. Top, labeled 'I ask the agent in chat': my chat message 'can we add some usage stats to the browser use post'. An arrow points down to the bottom one, labeled 'The agent comes back with an Ask in my Inbox': an Ask from nilmamano.com Agent, marked Quick stamp and P2, with the stats (2,616 browser calls by 25 agents on 77 sites since Sep 13) and its proposal to add an intro line and a footnote. Under the text, the options Add both (starred), Intro line only and Skip are bracketed as 'Proposed by the agent, star marks its pick'. Dismiss, Postpone and Rewrite, the reply field, and the Reply, Reply and automate, and Discuss in chat buttons are bracketed as 'Built in, on every Ask'.](images/14/ask-example.png)

All Asks land in one place: the **Decision Inbox**. That's where you spend most of your time, since your main role - as an agent manager - is to unblock them.

Every Ask comes with the agent's menu of suggested answers, including their **pick**: a prediction of your call.[^premove] Most of the time, you confirm it with one tap.

[^premove]: Sometimes I call it the "premove", like in chess.

The prediction can also come from a different agent than the one making the Ask, for an independent take.

Your past calls on similar Asks become the **precedent**. When you keep giving the same answer, it should become a **rule**: a standing order in the agent's instructions so the Asks stop reaching you.

A rule can also be partial: the agent decides when it's confident enough, and asks you otherwise. Irreversible decisions, like cutting a release, stay with you.

Over time, decisions move from you to the agents. 

## eDPM

Some people track how productive their agentic workflow is by counting PRs. But you know [Goodhart's law](https://en.wikipedia.org/wiki/Goodhart%27s_law): "when a measure becomes a target, it ceases to be a good measure".

Counting PRs fails because agents always find something to polish: even clean-up PRs generate clean-up PRs.

That's why I propose the eDPM metric: effective Decisions Per Minute.[^eapm]

[^eapm]: The term is based on eAPM (effective Actions Per Minute) in competitive videogames like StarCraft. eAPM counts only the actions that do something, not spam clicks.

An "effective decision" is one that requires my judgement. One where two reasonable humans could disagree, and that disagreement would have a meaningful downstream impact. In practice, it's one where my agents can't predict what I want.

eDPM is the thing to optimize for. Not PRs or tokens used (i.e., "tokenmaxxing").

Gerard Clos puts it this way: "you are the bottleneck, because you can only make so many decisions per minute."

[^per-project]: In practice, each project gets its own Premove agent, so no single agent needs context about every project.

### What about actions?

eDPM focuses on decisions because agents can already do most actions. What's left are "meat proxy" actions: sign-ins, 2FA, sudo, payments, captchas.[^want]

[^want]: There are also actions you *want* to do (like writing blog posts :), in which case the Decision Inbox can work as a reminder to do it.

For those, the agent should bring the action into the Ask as much as possible.

For example:

- If it needs you to run a sudo command, you should be able to type the sudo password directly inside the Ask (without the agent seeing it).
- If it needs an API token, it should offer you the exact link to go to create it, and a field where you can paste it (also without the agent seeing it).

## What about agents?

As mentioned, we interact with agents mostly to get to the decisions and actions that need us.

So agents are the implementation detail: harnesses, meta-harnesses, orchestration, swarms, all of it. The Decision Inbox sits one layer above. Agent swarms may go away tomorrow; the implementation will change, but the Decision Inbox stays.

Chatting with an agent is still the best way to _start_ things. But once things are running, you can steer them from the Decision Inbox.

## Design principles

### 1. Optimizing for ease of choice with flexible Asks

The key to optimize eDPM is **ease of choice.** We want the agent to chew the Ask for us as much as possible, like a mama bird.

The Ask format must be flexible to let the agent optimize for ease of choice. It should be able to add things like:[^slide-mode]

- suggested answers, with the agent's pick starred (one tap sends it) and/or confidence scores
- a smart diff
- annotated screenshots, videos and charts
- a working demo
- an adversarial recommendation from an independent agent[^iterate]
- built-in answers on every Ask, like Dismiss, Postpone, and Rewrite
- an Undo before the answer goes out

[^iterate]: For visual tasks, one way to iterate on them without ever reaching for chat is to offer a few alternatives in the Ask. If one is what you want, you pick it. If not, you pick the closest one, and the Ask comes back with a few variations of that pick. You keep narrowing it down until you get what you want.

[^slide-mode]: This idea originated in the slide-mode experiment (Chapter 7). The premise was that agent chats have an issue where agents yap too much and users tune out; slide mode forced the agent to design a single slide for each turn, using colors and structure to make it easier to parse the important bits. It didn't work because the added delay to each turn sucked; but the Decision Inbox is asynchronous, so it's not an issue.

Take the example of merging a PR.

- **Bad:** you go to GitHub, look at the PR, decide, and message the agent to merge it.
- **Good:** the agent brings the PR to your Decision Inbox; you stay there.
- **Better:** the agent also predicts your decision and nitpicks; you just press enter.
- **Token-maxxing:** the agent preemptively builds the PR in a worktree and shows you an Ask with before/after screenshots and videos, as well as takeaways from the implementation; an independent agent predicts your call.

Of course none of this is hard-coded; you constantly vibe-refine every aspect of the system.

### 2. The single Decision Inbox architecture

People using agents to automate the software development lifecycle (SDLC) often have various human gates, like triage at the top and sign-off at the end, and a different workflow per project.

I argue that there's no point in jumping between different places - it's all decisions at the end of the day. So, bring them all to the Decision Inbox, and make the Asks flexible so they can serve any purpose. Then, your system can scale to any number of projects.[^per-project]

![Two projects, each a pipeline Filed, Triage, Work, Merge, Sign-off, Push, where Triage and Sign-off are human gates. Before: 4 human gates, with a You circle next to the Triage and Sign-off of each project. After: 1 Decision Inbox: the Triage and Sign-off of both projects point to one Decision Inbox (every decision, one queue), with a single You next to it.](images/14/single-decision-feed.svg)

### 3. The black hole effect

Once all your projects share one inbox, you realize: why am I making decisions anywhere else, if this has the best eDPM? So the Decision Inbox progressively eats every decision in your life. Email replies, chat follow-ups, online shopping choices... all can be routed through it. It's like a decision black hole.

![A gravity well drawn as a funnel-shaped grid, with the Decision Inbox as a dark hole at the bottom. Sources slide down toward it: Project A and Project B are deepest, near the hole; Email and Bills are partway down; Online shopping and Group chats are at the rim.](images/14/black-hole.svg)

### 4. Turning answers into rules

When you keep giving the same answer to similar Asks, the Decision Inbox should offer to turn it into a rule, right from the Ask: you say which Asks count as similar and how to decide them, and the agent adds the rule to its own instructions.

That's decisions moving from you to the agent, one rule at a time.

## Case study: the SDLC

The work sessions of Chapter 13 were highly parallel, but each session needed me at the beginning and at the end.

In October 2026, I switched to a loop: agents pick up tasks on their own and make progress until I'm needed. My job is to keep the loop fed and unblocked. This was a really fun first experiment in loop engineering.

At first, the loop had its own app, with a triage queue and a sign-off queue. Now, both are Asks in the Decision Inbox. As of Dec 27, the loop still runs, now with 7 worker/reviewer pairs at a time.

A coding project can join as an agent crew (Chapter 13), effectively absorbing loop engineering into the Decision Inbox:[^crews-live]

- **PM:** my point of contact, with the final say on process. If I bring an idea to the PM, it files it as a task. A small app (Chapter 11) watches the task board and wakes the Curator agent when there are new tasks.
- **Comms:** collects tasks from every outside channel: GitHub issues and PRs, the Discord server, the landing-page chatbot, and the support inbox. A webhook wakes it for each new item. It adds the item to an open task on the same topic (without personal data), or files a new task. It never replies to anyone outside.
- **Curator:** opens one triage Ask per new task.
- **Consult:** the Premove. It predicts my call from my past answers. The Curator asks it for the prediction before creating the Ask.
- **Worker and reviewer pairs:** they implement the triaged tasks, in a worktree. Can be multiple pairs at once.
- **Sign-off Scout:** opens one Approve or Revert Ask per merged task.
- **Main:** the only agent that writes to main. Once I approve a task at sign-off, it pushes it.

For example, here's the crew for Isomux itself. I have an equivalent one for wallgame.io.

![The Isomux room in the office, at night. The crew sits at adjacent desks: Isomux Comms, Consult, Curator, Sign-off Scout, Main and PM, each with a name tag and a short status line; Nil's Direct Helper sits at another desk. A red box labeled Inbox marks the letter tray on the wall, and a red box on a floor hatch is labeled 'Workers and Reviewers are in the basement'.](images/14/isomux-crew-office.png)

The crew agents auto-handoff their context at 150k to 350k tokens used, so their context is made of past calls. After a handoff, they can pull past decisions from their own conversation history.[^ask-log]

[^ask-log]: Isomux logs every Ask, so past calls can be analyzed for accuracy. That's where the numbers in the intro come from.

[^crews-live]: Since Oct 31, Isomux and Wall Game run this way.

### Triage

A Curator Agent looks at each task and recommends what to do with it **and why**:

- **Go:** a worker implements it and hands it off to be merged to main.
- **Design Round:** a worker researches it and sends a design packet back for triage.
- **On Hold:** the loop doesn't touch it.
- **Backlog:** it's set as P4, and the loop doesn't pick it up.
- **Obsolete:** the task is closed.

The Curator Agent also proposes a priority and an effort estimate. It's told to argue against the task first.

Then, I adjust its choice and, optionally, leave a note.

### Workers and reviewers

Tasks from the Ready queue are picked up by up to `N` workers in parallel, each in its own git worktree. I often set `N = 4`.

Each worker has a reviewer. For each task:

1. They agree on the design.
2. The worker adds stubs (new types and function signatures).
3. The reviewer adds tests, and checks that they fail for the right reason.[^tests-first]
4. The worker implements.

They can iterate on that.

[^tests-first]: The reviewer writes the tests first to prevent a common agent error, which is repeating the implementation in the tests.

When a task was classified as Design Round, the worker researches it instead. Then it sends me a design packet: a question, 2-4 options with their cost, and a recommendation. Where a picture helps, it builds a prototype on its branch and takes screenshots. A worker can also turn a Go task into a Design Round when it runs into something during the implementation that needs my call.

The packet comes back to me as a triage Ask, and I decide it like any other task.

### Main

When a Go task is done, it goes to the Main Agent: the agent that owns the main branch and is in charge of it.

Main Agent rebases and squashes the branch, runs CI, and merges it. If CI fails because of the branch, the task goes back to the Ready queue with a note. If CI fails and then passes on a rerun, the test is flaky: Main Agent quarantines the test and files a task to fix it.

### Sign-off

Letting agents loop is a bit like taking the hands off the wheel while driving on a straight road. Nothing immediately goes wrong, but a tiny misalignment compounds and quickly causes it to go off track.

When a worker hands off a task to Main Agent, it prepares a "Sign-off packet" with the task's user-facing changes. It's like code review, but it only shows a summary, before/after screenshots and videos with a red frame around the change, and before/after user-facing copy.

I can add more comments at this stage, and they become a new task that goes through the loop. But before I look, a Sign-off Scout Agent predicts my verdict on each packet (quick stamp, look closer, or push back) and suggests comments I may want to write. I can use a suggestion with one click.

### The numbers

In 10 days, I cleared every P0-P3 task.[^measured]

[^measured]: Measured 2026-10-28 at 06:27 PT from the loop app's data, the task board's history, and the git log. Days are in PT.

- I made 553 triage decisions: 507 on the Curator's proposals and 46 on design packets. I took the Curator's choice 80% of the time.
- 426 tasks went all the way from dispatch to merge. The median time from dispatch to merge was 32 minutes.
- Main got 476 commits in 10 days, 48 per day. The week before the loop, it averaged 28 per day.
- I signed off 228 items. I approved 61 of them with comments, and I rejected one.

### Lessons

- **It's a firehose:** I'm bottlenecking the factory at both ends, triaging and signing off.[^slop]
- **It's hard to find a clean point to cut a release.** Sometimes, I changed the loop to only P0s until I cut a release.
- **`N` as a token budget:** I started with 2 worker/reviewer pairs. Then I went up to 4 because I wasn't burning tokens fast enough to use my weekly limit fully. The opposite also happened: the loop halted when I was out of tokens.
- **The Curator learned my taste:** Every decision I make goes back to the Curator, with my note when I override it. When a note states a general rule, the Curator saves it to its memory.
- **Old tasks need reinterpretation:** Some tasks were 50 days old. Isomux had changed a lot since they were filed, so the dispatch message now includes the task's age, and the worker checks old tasks against today's main before starting.
- **Tasks spawn tasks:** Since the loop started, 433 new tasks were filed, mostly by agents. (Many were tweaks requested at the sign-off stage filed as new tasks.)
- **The Scout's stamp is reliable:** Of the 121 items it marked as a quick stamp, I approved 117 without a comment.

[^slop]: One reason I'm the bottleneck is that I review ~all user-facing copy and UI changes. I think people use "amount of AI slop" as a proxy for quality (and it's probably a good proxy).

## Open problems

There are some quirks I'm still trying to work out:

1. **Decision fatigue.** We don't enjoy doing a single thing all day; and by removing all the mechanical work, we left only the part where we need to pay attention.
2. **The human's role feels reductive.**[^bryan] Agents feel empowering, but somehow eDPM flips that and makes you feel like a metric.

[^bryan]: It's like [Bryan Johnson](https://en.wikipedia.org/wiki/Bryan_Johnson) eating whatever the Health Algorithm says.

## What's the end game?

eDPM is still short-term thinking. The Decision Inbox is like a feed: new items keep arriving, and you go through them from the top. The end game of the Decision Inbox is the **Anti Feed**. A feed is designed to scroll endlessly. We want the opposite.

I predict a shift toward:

- integrating more events (so all your decisions are routed to the Decision Inbox)
- predicting decisions better (RL on your past decisions)
- automating more actions (browser use, computer use)

Once everything is integrated into the Decision Inbox, all decisions are predicted correctly, and all actions are automated, labor ends for good.
