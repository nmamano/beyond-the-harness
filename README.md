# Beyond the Harness

How to design a system where people work with many agents. By [Nil Mamano](https://nilmamano.com).

<img src="book/images/cover.png" alt="The cover of Beyond the Harness" width="320">

A **harness** wraps a model into an agent (Claude Code, Codex). A **meta-harness** sits one layer above: it manages the runtime of multiple agents, often across providers. This book goes through what it takes to build one, with [Isomux](https://isomux.com) as the reference implementation.

- **Read it here:** the chapters are the Markdown files in [`book/`](book/), listed below.
- **PDF:** [beyond-the-harness.pdf](https://github.com/nmamano/beyond-the-harness/releases/latest/download/beyond-the-harness.pdf) (144 pages).

## About this book

This book is a remix of my blog posts about Isomux, written between April 2026 and January 2027. I wrote the posts myself. Agents remixed them into book form: they moved, cut, and merged the text so that the book reads in order and says each thing once. So, if some text looks AI-written, it probably comes from the remix. The ideas, the source material, and most of the writing are mine. More in [About This Book](book/00-about-this-book.md).

## Contents

**Part I - The idea**

1. [What Is a Meta-Harness?](book/01-what-is-a-meta-harness.md)
2. [Architecture](book/02-architecture.md)
3. [Reflection](book/03-reflection.md)

**Part II - Agents**

4. [Persistent Agents](book/04-persistent-agents.md)
5. [Organizing Many Agents](book/05-organizing-many-agents.md)
6. [Agent-to-Agent Communication](book/06-agent-to-agent-communication.md)
7. [The Chat, Redesigned](book/07-the-chat-redesigned.md)

**Part III - People and trust**

8. [Multiplayer](book/08-multiplayer.md)
9. [The Collaboration-Isolation Tradeoff](book/09-the-collaboration-isolation-tradeoff.md)
10. [Guardrails and Formal Verification](book/10-guardrails-and-formal-verification.md)

**Part IV - What agents can do**

11. [The Personal App Store](book/11-the-personal-app-store.md)
12. [Browser and Computer Use](book/12-browser-and-computer-use.md)

**Part V - The workflow**

13. [Orchestration and Crews](book/13-orchestration-and-crews.md)
14. [The Decision Inbox](book/14-the-decision-inbox.md)
15. [Implementing the Decision Inbox](book/15-implementing-the-decision-inbox.md)

**Part VI - Shipping it**

16. [Hosting Agents for Customers](book/16-hosting-agents-for-customers.md)
17. [Final Thoughts](book/17-final-thoughts.md)

**Back matter**

- [Appendix A: Fork-Aware Usage Accounting](book/90-appendix-a-fork-aware-usage-accounting.md)
- [Appendix B: Source Posts](book/91-appendix-b-source-posts.md)
- [About Isomux](book/92-about-isomux.md)

## For agents

Each chapter is one self-contained Markdown file. Images have long alt texts that describe what they show. Footnotes use the GitHub format. Each chapter names the blog posts it is based on under its title.

## Build the PDF

```
python3 build/build.py
```

It needs Python 3 with `markdown-it-py` (and `pygments`, `Pillow` and `mutool` for code colors, smaller images and page numbers in the contents), and Google Chrome. The output is `dist/book.pdf`.

## License

(c) 2026 Nil Mamano. All rights reserved.
