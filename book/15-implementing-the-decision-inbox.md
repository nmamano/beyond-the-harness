# 15. Implementing the Decision Inbox

_Based on [Implementing the Decision Inbox in Isomux](https://nilmamano.com/blog/decision-feed-isomux)._

This chapter is about my implementation of the Decision Inbox: the Isomux Inbox.[^attempts] I polished it to the point where I make almost all my calls from it.

[^attempts]: My first two swings at implementing the Decision Inbox ([1](https://github.com/nmamano/isomux-loop) and [2](https://github.com/nmamano/antifeed)) were standalone apps. But once it became clear that _everyone_ would benefit from this workflow, it made sense to make it an integral part of any meta-harness, Isomux included.

## Opening an Ask

An agent (whether Claude, Codex, etc.) opens an Ask with one API call to the Isomux server. The Ask appears in two places: in that agent's chat, and in a centralized Inbox. When you answer it, the agent gets a message saying that this is your answer for that Ask.

Here are the base mechanics:

- Asks from every agent, in every room, land in the same Inbox. You can apply various filters and orderings to the Inbox.
- Since Isomux is multiplayer, agents can open Asks for a specific user (in which case they are only visible to that user) or for anyone with access to their room.
- An urgent Ask rings through your notifications until you ack it, like a pager.
- Anything that blocks an agent, like a permission request, also shows in the Inbox.

## Pre-populated answers

You can answer Asks with free-form text. However, to save time, the agent opening the Ask 
can provide a menu of answers, and mark its preferred choice with a star. The reply field starts with that pick, so one tap sends it. That's the happy path, and, if your agents understand you as well as they should, most Asks get resolved like that.

You can Undo an answer for a few seconds after sending it.

![Screen recording](images/15/inbox-pick.gif)

_[Watch the video](https://nilmamano.com/blog/decision-feed/inbox-pick.mp4)_

## Built-in answers

I came up with three answers that make sense for any Ask: Dismiss, Postpone, and Rewrite. Those are the built-in options in every Ask.

- **Dismiss:** for when you don't want an Ask.
- **Postpone:** for when you don't want to handle an Ask now. When selected, two answer prefills appear as suggestions:
  - **File as a task:** tells the agent to shelve it in the Isomux taskboard.
  - **Circle back at:** tells the agent to open it again in the future, based on what you put in the reply.
- **Rewrite:** for when the Ask is unclear. Rather than wasting time deciphering it, you tell the agent to rewrite it. When selected, four answer prefills appear as suggestions:
  - **Shorten and simplify:** for when the agent yaps too much in the Ask, as they often do.
  - **More context:** for when you don't know what it's talking about.
  - **Use visuals:** for when you want a diagram or screenshot (Asks can contain images and videos).
  - **Answer this:** for when you want the Ask to address a specific question.

A Rewrite happens in place: the card stays where it is, frozen under an "Updating" banner, until the agent's new version replaces it. The first version can be read with the "Show original" button.

![Screen recording](images/15/inbox-rewrite.gif)

_[Watch the video](https://nilmamano.com/blog/decision-feed/inbox-rewrite.mp4)_

If you need some back-and-forth before you can answer, **Discuss in chat** opens the agent's chat in a panel on top of the Inbox. The message starts with a reference to the Ask, so the agent knows what you're talking about. The Ask stays in the Inbox until you answer it.

![Screen recording](images/15/inbox-chat.gif)

_[Watch the video](https://nilmamano.com/blog/decision-feed/inbox-chat.mp4)_

## Actions inside the Ask

Sometimes, agents need you to _do_ something (as opposed to making a decision). In such cases, the ideal Ask contains the action so you don't have to open some other page. 

- A command runs from the card with one tap, so you don't have to open a terminal. The card shows its output to you and to the agent.
- A sudo command has a field for the password, which goes only to sudo.
- A request for a secret (like an API token) has a field for the value, and the agent never sees it (it only gets a stand-in).
- An Isomux settings change the agent can't do itself (like adding a new user) comes as an Ask with an Apply button.

![Screen recording](images/15/inbox-apply.gif)

_[Watch the video](https://nilmamano.com/blog/decision-feed/inbox-apply.mp4)_

## Turning answers into rules

Instead of just **Reply**, you can click **Reply and automate**. This is for when you think you were not needed at all. It's how you tell the agent: "next time, pick yourself instead of opening an Ask". You need to specify two things:

- which Asks are in scope (i.e., similar enough to this one)
- how to decide them

A new text field appears to elaborate on both of those.

The agent then proposes a rule, which appears in the Ask itself. If you approve it, it goes in the agent's instructions.

![Screen recording](images/15/inbox-automate.gif)

_[Watch the video](https://nilmamano.com/blog/decision-feed/inbox-automate.mp4)_

## On your phone

The Inbox works on the phone too. Since most Asks take one tap, that's where 30% of my answers come from.

![A phone screenshot of the Isomux Inbox, sorted by age, newest first. At the top, an Ask from Isomux Sign-off Scout, P3: a one-line copy change shown as a diff, marked Quick stamp, with Approve starred and already in the reply field, so one tap on Reply sends it. Below it, the start of an Ask from Isomux Curator.](images/15/inbox-phone.png)

## Beyond agents

In Isomux, when agents build a web app, they can register it with Isomux so it appears in the built-in "app store" (Chapter 11). Apps can open Asks too, which allows you to run workflows with deterministic steps through your single Inbox.

For example, I have an app that checks for new [isomux.app](https://isomux.app) customers and opens an Ask to let me know. When I answer the Ask, the answer goes to the agent that built the app.

Integrations are also connected to the Inbox. For example, if you let an agent send messages in WhatsApp or Discord, but only with approval, their messages wait in the Inbox.
