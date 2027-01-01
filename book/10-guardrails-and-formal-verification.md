# 10. Guardrails and Formal Verification

_Based on [Formal Verification in Isomux](https://nilmamano.com/blog/isomux-formal-verification), [TypeScript-Native Formal Verification](https://nilmamano.com/blog/typescript-native-formal-verification), [Isomux: Designing a Meta-Harness](https://nilmamano.com/blog/isomux), and [Making Agents User-Friendly](https://nilmamano.com/blog/agent-ui)._

## Deterministic denials for no-no actions

In January 2026, Codex decided to nuke a feature I hadn't committed yet (it was working on unrelated stuff, saw code changes it didn't make, and decided they weren't necessary, lol).

Before Anthropic added the `auto` permission mode, I ran all my agents in `bypassPermissions` mode. Isomux injects `PreToolUse` hooks into every Claude SDK session that block dangerous commands before they execute.

1. **Git safety**: blocks destructive git commands.
2. **Filesystem safety**: blocks `rm -rf`, except on a single entry directly inside `/tmp`.
3. **Isomux config protection**: blocks all writes to `~/.isomux/`, since that directory is managed by the server. Reads are allowed, except for the folders that hold secrets.
4. **Secrets protection**: blocks reads of `.env` files, private keys, and credential files (agents get a clear error and a hint to ask the user instead).
5. **Process safety**: blocks killing processes in a way that may also hit processes the agent doesn't own.

![A tool call in an Isomux conversation reading 'Bash git stash && git stash drop', with the output 'BLOCKED by Isomux safety hooks' and 'Reason: git stash drop permanently deletes stashed changes. List stashes first.'](images/10/blocked-command.png)

The hooks matter less now that `auto` mode exists, where a model classifier approves routine operations on its own. When something does get blocked, it surfaces in the agent's chat and I decide how to proceed. The hooks are still a nice safety net: a hook is a deterministic rule, so it holds even when the classifier gets something wrong.

Two ways of making false positives less annoying (which they are!):

- Exceptions, lots of them (e.g., `rm -rf` under `/tmp`)
- A button to run the command anyway when it gets blocked

The embedded terminal is handy when you need to run a blocked command.

![Embedded terminal in Isomux](images/10/embedded-terminal.jpeg)

Codex and OpenCode agents now run the same checks, through Codex's own hooks and an OpenCode plugin.

## Formal verification

Software formalization has become a hot topic. It started with math proofs, where Lean turned out to be so effective, we got a [proof of the Riemann Hypothesis](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/) itself.

Naturally, engineers started wondering if those capabilities would transfer to their domain. As we'll see, the answer is yes. Here are some tweets on that discourse: [1](https://x.com/poteto/status/2111926622278521253), [2](https://x.com/steida/status/2102510340311544275), [3](https://x.com/tunguz/status/2129308360109408310), [4](https://x.com/__gxyang__/status/2128696459893612611), [5](https://x.com/headinthebox/status/2123493461685047633).

Formalization is even coming for other domains - some people are formalizing [the entire law code of a country in Lean](https://x.com/lexifinadotcom/status/2129733723381706938) to search for contradictions.

![A post on X by paula: getting my prenup written in lean. 3K likes.](images/10/prenup-lean-tweet.png)

That progression matches my individual journey:

I dipped my toes with Lean in my knight's tours research ([1](https://nilmamano.com/blog/knights-tour-turns), [2](https://nilmamano.com/blog/knights-tour-crossings)) because my agents started producing more results than I could verify by hand.

Later, I built the Big O Speedrun project ([bigOspeedrun.com](https://bigospeedrun.com)), where Lean formalization plays a central role. There's probably a Lean proof being compiled on my desktop right now.

And finally, I brought software formalization to Isomux ([isomux.com](https://isomux.com)). Currently:

- 26 formal models verify aspects of it.
- Every server request gets routed through a [Cedar](https://www.cedarpolicy.com) module for an access check: "given who asks and what they want to do, may they do it?"

These models exposed 99 edge cases that were not handled properly. The worst one was that after an office owner revoked a member, there were still ways to get back in with the member's session.

This chapter covers what software formal verification is, the tools we used, what they exposed, their limitations, and practical tips, like: how do you get a formal model to stay in step with code that changes every day, if the two are written in different languages?

## Background

### What are formal models?

A formal model (not the machine-learning kind) is a small, precise description of a system, or part of it, and the properties that must always hold.

A tool or "compiler" then checks the properties against every possible sequence of events. Some tools check up to a limit, like an Isomux office with up to 2 members and 2 agents. When a property breaks, the tool shows the exact case that breaks it.

This exhaustive check is why formal models are better than tests at catching edge cases. A test only catches an edge case if someone thought to write a test for it.

### The tools we used

Lean is used pretty universally for math, but there isn't a single tool or language for software formalization. I used a few for Isomux:

- **[TLA+](https://lamport.azurewebsites.net/tla/tla.html) and TLC.** TLA+ is a **language** by [Leslie Lamport](https://en.wikipedia.org/wiki/Leslie_Lamport) for describing systems as state machines. TLC is the **model checker** for TLA+: it tries every order of steps, including a crash at any point, within the limits we set. It's our main tool: flexible enough for anything from access rules to an agent's message queue. AWS and Microsoft use it for their distributed systems.
- **[Tamarin](https://tamarin-prover.com).** A prover for security protocols. It models an attacker who controls the network: it reads, replays and forges any message it can. TLA+ has no attacker built in, so the formalization of the sign-in flow went to Tamarin. Unlike TLC, Tamarin proves its properties for any number of users.[^perfect]
- **[Cedar](https://www.cedarpolicy.com).** An open-source language for access rules, from AWS. Its rules have no loops and no calls to outside code, so they can be turned into logic formulas (with `cedar symcc`); the **cvc5** solver proves properties about the rules for every possible request. Cedar's authors also wrote its evaluator in Lean and proved properties of it. Unlike TLA+ and Tamarin, Cedar runs in production, in our TypeScript server through WebAssembly. The solver found a broken rule in 0.04 seconds that 20,000 random requests missed.
- **[Bend 2](https://github.com/bendlang/bend).** A programming language where a function's type can state a property, and the checker accepts the function only with a proof of it. As an experiment, we wrote the server's access check in it.[^bendtt]

[^bendtt]: Bend 2's compiler is 99% AI-written, so we didn't rely on its checker alone. We checked every proof again with BendTT, a small separate checker whose correctness is proved in Lean.

[^perfect]: Tamarin assumes perfect crypto, which means that the attacker cannot guess a token, forge a signature or break a hash: it can only use a secret it stole or saw.

### The tools we didn't use

Common tools we didn't use, and why:

- **[Alloy](https://alloytools.org).** It fits access rules well, since they are relations. We kept one tool, TLA+, instead.
- **[Apalache](https://apalache-mc.org).** A symbolic checker for TLA+, our fallback if TLC ran out of room. We never needed it.
- **[ProVerif](https://bblanche.gitlabpages.inria.fr/proverif/).** The other standard prover for security protocols, next to Tamarin.
- **For the access rules:**
  - **OPA (with its language, Rego) and Zanzibar-style engines like OpenFGA:** they are popular engines for access rules, but they can only be tested, not verified the way Cedar rules are.
  - **Lean:** it wouldn't run live the way Cedar does.
  - **AWS Verified Permissions:** it's Cedar as a cloud service. Every check would be a call to AWS and require an AWS account.

We didn't consider: P, Dafny, Coq/Rocq, Isabelle, Ivy, Quint, or code-level verifiers like Kani and Verus.

## The Isomux models

We have 26:[^agents]

- 24 in TLA+. They cover permissions, API tokens, Asks, apps, chat, terminals, schedules, webhooks, the secret proxy, sudo requests, OS-user isolation, backups, the self-hosted updater, Hosted provisioning, the usage report, and more.[^process]
- 1 in Tamarin, for sign-in against a network attacker.
- 1 in Bend 2, which proves the access check for every input.

[^process]: One of them checks our own process. Agents develop Isomux in a continuous loop (Chapter 14), where merges into main, my decisions and sign-offs, reverts, and pushes to GitHub can happen in many orders. The model checks that only work I signed off on reaches GitHub, and checks for a number of ways that this workflow broke in the past.

Together they're about 30,000 lines of TLA+, Bend and Tamarin, plus 17,000 lines of TypeScript checks that keep them in step with the code (more on this [below](#the-model-code-gap)). A team of agents wrote them in five days.

[^agents]: Agents in my Isomux office wrote the models and the fixes, as part of the loop engineering workflow (Chapter 14). Each model has a README with what it checks, its bounds and its findings. The list is in [formal/README.md](https://github.com/nmamano/isomux/blob/main/formal/README.md).

### Model example: API tokens

In Isomux, a member can mint an API token to act as themselves from outside the office.

Tokens can expire and can be revoked by the member or by an office owner. The **API tokens** model ([source](https://github.com/nmamano/isomux/tree/main/formal/api-tokens)) checks their security.

A request with a token goes through four steps in the server: resolve the token to an identity, read the request body, authorize, and act.

The model found a time-of-check/time-of-use gap: the server checked the token when a request arrived, but acted only after reading the body. Thus, a token could expire or be revoked in the middle of an upload, and the request still acted with it.

Worse, the sender controls how long an upload takes: the server waits up to 120 seconds for each next byte.

![Two lanes. Request: Resolve (token is live), Read the body (the sender sets the pace), Authorize, Act. Token: Live, then Expired or revoked, with a red arrow up into the body read: this can happen during the body read.](images/10/api-tokens-race.png)
 
#### TLA+ code

A TLA+ model's state is in a few variables. In this case, `req` holds the requests and how far along they are, and `tok` holds the tokens and whether they're live.

The model consists of a list of steps. Each step has conditions (when it can happen) and effects (how the state changes).

Here is the syntax used in the snippet below:

- `/\` means "and" and `~` means "not".
- A plain variable name, like `req`, means its contents *before* the step; the same name with a prime, like `req'`, means its contents *after* it. So a line with a prime is an effect, and a line without is a condition.
- `[req EXCEPT ![k].st = "body"]` means "`req`, with only request `k`'s status changed to `"body"`".

Here are the steps of a request, simplified from [ApiTokens.tla](https://github.com/nmamano/isomux/blob/main/formal/api-tokens/ApiTokens.tla):

```tla
\* Step 1: a request arrives with token t and starts reading its body.
Resolve(k, t, op) ==
  /\ req[k].st = "idle"  \* condition: request k has not started
  /\ Live(t)             \* condition: token t is live now
  /\ req' = [req EXCEPT ![k].st = "body", ![k].t = t, ![k].op = op]
                         \* effect: request k is now reading its body, with token t

\* At any moment, a live token can expire (a revoke works the same way).
Expire(t) ==
  /\ Live(t)                                  \* condition: token t is live
  /\ tok' = [tok EXCEPT ![t].st = "expired"]  \* effect: token t is now expired

\* Step 2: the body is in. Check the token again, then act or refuse.
Authorize(k) ==
  LET dead == ~Live(req[k].t)  \* dead: the request's token is no longer live
  IN /\ req[k].st = "body"     \* condition: request k has read its body
     /\ IF dead THEN Refuse(k) ELSE Act(k)
```

TLC tries these steps in every order. The problematic one is `Resolve`, then `Expire`, then `Authorize`: the token dies while the body is still arriving.

This property must hold in every state TLC reaches. It reads like a logic statement (`\A` means "for all", and `evs` is the list of every action the server took with a token):

```tla
\* An expired or revoked token makes no call.
NoDeadCall ==
  \A e \in evs : e.kind \in {"send", "owner", "drain"} => e.live
```

Before the fix, `Authorize` used the identity from `Resolve` and never looked at the token again. That old code stays in the model as a mutant. When we turn it on, TLC finds the bug in 3 seconds and prints this trace (trimmed to the variables that matter and simplified):

```tla
State 1: <Initial predicate>
/\ tok = [t |-> [st |-> "live"]]
State 2: <Resolve>
/\ req = << [t |-> "t", st |-> "body", op |-> "owner"], ... >>
State 3: <Expire>
/\ tok = [t |-> [st |-> "expired"]]
State 4: <Authorize>
/\ evs = { [kind |-> "owner", t |-> "t", live |-> FALSE, ...] }
```

In words: a request with token `t` for an owner-only action starts reading its body, the token expires, and the request acts anyway.

The full model is 1,372 lines, checked in 7 configurations. Each one sets which kinds of events can happen (like token deletes or failed writes) and the limits, and TLC tries every order of them. The largest explores 2.5 million states, and a full run takes about 8 minutes on 3 threads.

## What did verification expose in Isomux?

The 26 models found 99 edge cases like the one above.

83 got fixed; the rest turned out to be working as intended (for example where a doubled message would be worse than a lost one).

The server's access checks were fundamentally right. No model found a way for a single request to get more access than its member has.

What we had missed were things like:

- What survives when something ends: a revoked member, a deleted token, an unpaired device, etc.
- Two things that race, or a crash in the middle of a step.

Some concrete examples:

- **Sign-in after a revoke or delete.** An owner revokes or deletes a member, but the member still had three ways back in, all found by the sign-in model:
  1. The revoke ended sessions first and unused sign-in links second. A link accepted in between made a new session.
  2. Deleting a member removed their pairing codes first and their sessions second. In between, the session could mint a new pairing code that the delete missed.
  3. The revoke did not remove the member's paired devices (the browser extension and the computer companion), so agents could still be sent to work on them.
- **Unpair.** Unpairing the computer use companion should wipe which apps agents may use. But if the member answered a permission prompt while the companion was shutting down, the old list came back.
- **Lost and doubled messages.** Queued messages to an OpenCode agent could be lost or doubled if the OpenCode server died.
- **The updater.** A self-hosted update could end on a mix of the old and the new release, for example due to a stop signal at the wrong moment.

Each fixed bug stays in its model as a mutant. This shows the property is strong enough to catch the bug.

### The model-code gap

A TLA+ model mirrors the code, and TLC checks the mirror, not the code. If the code changes and the model doesn't, it's useless.

We added a few checks to keep them in step:

- **Conformance tests.** Whenever a model copies some value from the code (like a limit or a timeout), a test fails if the two differ.
- **Trace checks.** The TLA+ model of "who can access what" runs sequences of steps through both the model and the server's real checks and compares the answers. (This check found 8 places where the model had drifted from the code.)[^escalation]
- **A manifest.** Each model lists the code it mirrors, down to the function names. A test fails when one of them no longer resolves.
- **A nightly drift check.** Every night, a job checks whether any function a model mirrors has changed, and if so, it files a task for an agent to update and re-check the model.
- **New features.** When we merged Telegram support, we forgot to cover it with a model. An agent later extended the messaging model and found a bug.

[^escalation]: Doesn't Cedar already answer "who can access what"? The difference is that Cedar answers one request at a time. The TLA+ model checks chains of steps. For example, an API token messages an agent, the agent spawns another agent, and that one acts. Each step can be allowed on its own, and the chain can still end with more access than the member has. The model looks for such chains, up to 5 steps long.

## Cedar and live access checks

In parallel to the "static" TLA+ models, the access check for every server request moved from TypeScript to Cedar. The Cedar rules ran in shadow mode next to the TypeScript code before we deleted it.[^signin]

[^signin]: Sign-in stays in TypeScript. It decides who the visitor is; Cedar decides what that visitor may do.

Cedar's engine is written in Rust, and AWS publishes it compiled to WebAssembly as an **npm** package. Our TypeScript server loads that WASM at startup, checks the rules against a schema, and preparses them. If the rules don't load or don't match the schema, the office refuses to start. On each request, the server gathers the facts the rules need (who is asking, which rooms they can access, what the agent's access level is) and calls one function, `decide`, which hands them to Cedar and gets back allow or deny. A decision takes about 0.3 ms. Repeated questions come from a cache.

CI proves 121 properties of the rules with `cedar symcc` and the **cvc5** solver, such as:

- "a replies-only API token reaches an agent only as a reply".

It also proves that no rule can fail with an error.[^proofs] [^bend2]

[^proofs]: The properties are in [server/policy/proofs.ts](https://github.com/nmamano/isomux/blob/main/server/policy/proofs.ts).

[^bend2]: We also wrote the access check in Bend 2. Bend 2 proved it, but we picked Cedar because it integrates with the runtime.

## What formal verification misses

Some risks are outside what the models can check:

- **Bad models.** Models are still code, so they can have bugs. Two checks guard against that: (1) each fixed bug stays as a mutant, and (2) each model has witnesses (states it must reach) so it can't pass by doing nothing. Still, we rely on agent teams getting the models right.
- **Prompt injection.** Whether an agent obeys malicious text it reads, like a web page, is up to the agent's AI model, which nothing here can verify. The models only check that outside text, like text coming from a webhook, (1) arrives marked as data, and (2) can't trigger a sensitive action by itself.
- **The isolation-collaboration trade-off.** Each member can get their own OS user, and a model checks that their shells and files are kept apart. But if their agents can message each other, which is the point of Isomux, one agent can ask another to read or run something for it. Chapter 9 covers this trade-off.
- **The safety hooks.** Isomux checks every tool call for dangerous actions by pattern matching (see [here](https://github.com/nmamano/isomux/blob/main/docs/security-audit.md#63-safety-hooks)). But the hooks are only a guardrail against honest mistakes. A shell command can hide what it does, and proving that it doesn't do something is undecidable (by Rice's theorem).
- **The web app.** The models check the server, not the Isomux page in the member's browser. A bug in that page that lets someone else's code run in it (cross-site scripting) would act as the member, and every server check would pass.
- **The engines' own tool limits.** What Claude Code and Codex let tool calls do.

Other risks, like dependencies and the server itself, need the usual tools: pen tests, dependency scanning, etc. The [security audit](https://github.com/nmamano/isomux/blob/main/docs/security-audit.md) covers them. Section 9 there lists what each formal model proves.

## TypeScript-native formal verification

The gap between TLA+ models and the code they mirror is annoying. It erodes confidence in the verification. Cedar handles this well for access rules: the proved rules are the rules that run.

I think that's the point of Bend 2: a language with built-in verification capabilities. I will consider trying languages like that for my next project, but it's not feasible for Isomux.

While we are in TypeScript land, it would be interesting if someone built a TS library for specifying state machines in TS and a checker for them. Then, the server's core logic could be written as those state machines, and the checker would try every order of events on the code that actually runs, with no mirror to keep in step.

The day after I published that, Aiden Bai [launched](https://x.com/aidenybai/status/2133966772025901418) [TLA-ts](https://github.com/aidenybai/tla-ts), which can do exactly that.

Since then, my agents have translated the TLA+ models to TypeScript so that they run the actual code. This effort exposed 25 bugs the TLA+ models had missed, though 20 were found while writing the models, before even checking them.

We also created our own simplified checker, optimized for our needs. So, if you want to verify a TypeScript project, you have three options:

1. **TLA+:** write separate models that mirror your code.
2. **TLA-ts:** write TypeScript models that run your code.
3. **Your own checker:** run the same models as (2), but on a custom checker.

### What does it mean to check real code?

If a TypeScript checker runs the real server code, what exactly _is_ the model? It's a file next to the code, with:

- **The stand-ins:** fake versions of everything outside the code, like the disk, the network, and the clock. You have to write them as part of the model. They can also fail on purpose (e.g., a disk write).
- **The steps:** one function for each thing that can happen, like "a request arrives" or "the token expires". It makes it happen by calling the server's real code or by changing a stand-in (e.g., moving the fake clock).
- **The properties** that must always hold.

The checker then tries the steps in every possible order, within limits you set, and checks the properties.

#### Example: API tokens

Here's the API tokens example from earlier in this chapter. The server used to check the token when a request arrived, but act only after reading the request's body. So the token could expire in between, and the request still went through. This was found by the TLA+ model.

Here's the server code simplified from [executor.ts](https://github.com/nmamano/isomux/blob/main/server/routes/executor.ts) (it knows nothing about the model):

```ts
export async function executeRoute(request, act) {
  if (!isLive(request.token)) return refuse();
  const body = await request.text(); // pauses until the body arrives
  if (!isLive(request.token)) return refuse(); // the fix
  act(body);
}
```

Here's the model, simplified from [apitokens.ts](https://github.com/nmamano/isomux/blob/main/formal/server-code/models/apitokens.ts). It imports the server code and calls it:

```ts
import { executeRoute } from "server/routes/executor.ts";

// Stand-ins
const clock = { now: 0 }; // the server's Date.now() reads this
const token = { expiresAt: 100 };
const request = fakeRequest(token); // its body waits for finishBody()
let deadTokenActed = false;
const act = () => { // passed in instead of the server's own
  if (clock.now >= token.expiresAt) deadTokenActed = true;
};

// Steps
export const requestArrives = () => executeRoute(request, act);
export const bodyArrives = () => request.finishBody();
export const tokenExpires = () => (clock.now = token.expiresAt);

// Property: an expired token makes no call
export const noDeadCall = () => !deadTokenActed;
```

In TLA+, you write the state machine yourself: the variables, and what each step does to them. Here, it comes from running the code:

- **The state** is everything in the program's memory: the server's variables, the stand-ins, and how far each unfinished function has got (e.g., `executeRoute` is waiting for the body).
- **The transitions** are the steps. Calling one runs real code until it ends or reaches an `await` that only another step can finish, and that changes the memory.

So, whenever the real code waits for something outside it, like the request's body, anything else can happen in the meantime.

This is how the checker finds the bug if we take the fix out:

1. It calls `requestArrives`. The server checks the token and pauses at the `await`, because the stand-in body hasn't arrived.
2. Now, there are two possible next steps: `bodyArrives` and `tokenExpires`.
3. It tries each one, then every step that can follow it, and so on. After each step, it checks the property.

It breaks with the same trace that TLC found: the request arrives, the token expires, the body arrives.

#### How the stand-ins get in

Before a model runs, our build step rewrites the imports in the server code. `import ... from "node:fs"` then points to a small file where the "disk" is just an object in memory. The network, the AI engines, and the clock are swapped for stand-ins the same way.

This happens before the checker gets the code, so it's the same for TLA-ts and for our own checker.

#### Our models

We have now translated 21 of the 26 TLA+ models [to TypeScript](https://github.com/nmamano/isomux/tree/main/formal/server-code).[^count] [^rest] They check many of the same properties, and a few new ones (e.g., for a failed write). We kept the TLA+ originals.

[^count]: We have 32 TypeScript models because running real code is slower, so we split some big models into smaller ones.

[^rest]: We didn't translate the other 5. For example, one checks our updater, which is a shell script.

Writing and checking them exposed 25 bugs, all in areas that already had a TLA+ model. For example:

- **Cancelled messages.** If you cancelled a queued message but saving the cancellation to disk failed, the agent could still get the message after a restart.
- **Billing.** If a Hosted Isomux (Chapter 16) customer paid just before we turned off their unpaid server, the server would stay off.

### Why the TLA+ models missed bugs

- **Missing waits.** About half the time, the model had an operation as a single step, but the real code waits in the middle of it (e.g., for a file or the network), and something else can happen during the wait.
- **Missing failures.** In about 10 cases, the model had no failed read or write, or no lost answer.

TLA+ can express all of that, but someone has to think of it. In the real code, the `await` is already there.

20 of the 25 bugs came up while an agent was still writing the model, before any checker ran.

### Keeping them in step

The TypeScript models don't duplicate the server's logic,[^mirror] but they still depend on it: they call its functions by name, and the stand-ins must behave like the real thing. So, a server change can still break a model. When that happens, the model usually fails loudly, and an agent can repair it in minutes.

To ensure the models are still capable of catching bugs, we plant some: we have a list of small edits that break the server code (e.g., delete the line that marks a sign-in link as used). The build step applies one at a time, in memory, and the checker must find each one.

[^mirror]: Some mirroring is still left. For example, a model may call the real functions, but mirror by hand the order in which the server calls them.

### Why we wrote our own checker

Our TS models run on [a small checker](https://github.com/nmamano/isomux/tree/main/formal/server-code/search) (3500 LoC) that our agents wrote. It can check the same models as TLA-ts.

After experimenting with TLA-ts, they wrote their own for a few reasons:

- Speed. Back then, TLA-ts took minutes on models that should take seconds. We reported the performance issues we found, and they're now fixed.
- Avoid depending on external code, which we only run in a sandbox to protect against supply-chain attacks.
- Adapt it to our needs. For example, our access rules run in [Cedar](https://www.cedarpolicy.com), which our checker can call directly and TLA-ts can't.

Our checker does have more known blind spots than TLA-ts, so we rely on planted bugs to catch a check that wrongly passes.

### Which one should you choose?

The trade-off:

- **TLA+ checks anything you can describe,** not just TS. TLC has been around for decades and can do huge searches: our largest one covers 107 million states. But the model is a mirror, so it can miss what the code really does.
- **TLA-ts checks your real code.** There's (almost) no mirror to keep in step. But you have to write the stand-ins, and running real code is slow, so the checks are not as deep. It's also a new project, so it doesn't have the same credibility yet.
- **Your own checker has the same trade-off as TLA-ts,** plus a checker to maintain. It makes sense when TLA-ts can't handle your code.

In Isomux, TLA+ covers what isn't TypeScript (e.g., the updater is a shell script) and the big searches. The TypeScript models are for finding bugs in the server.[^small]

If I started today with a TypeScript server, I'd start with TLA-ts, and add TLA+ for the most critical parts.

[^small]: A small search already finds a lot: about 75% of bugs planted in our TLA+ models show up within the first 17,000 states.
