# Meta Vibe Coding: Technical stewardship for non-expert software creation

Meta Vibe Coding aims to help a non-expert choose, build, use, and maintain useful
software. The intended outcome is a working solution the owner can understand
and control. A paper, a new model, or a novel architecture is not a deliverable.
We can reuse good ideas, existing products, and open-source components wherever
that gives the owner a better result. The scope is general vibe coding across
websites, applications, games, utilities, and automations.

This is an internal product proposal, updated on 2026-12-23. Levels 0 and 1
are accepted with known limits; no real person has tested them. The
[README](../README.md) records current capabilities and the [Level 0 scope](level-0.md)
defines the first milestone's acceptance criteria. Later lifecycle capabilities
remain conditional on what we learn from real use.

## The problem to solve

A person may know what they want to accomplish without knowing what software it
requires. A parent asking for a Kanji learning website may not have considered
whether children need accounts, how lessons will be updated, or who will manage
hosting. That example motivated this project; the solution is not a Kanji learning
product. Turning any underspecified request directly into code can leave
consequential decisions hidden.

The proposed service makes consequential decisions visible before implementation
and carries them through delivery and maintenance. It should help the owner
understand what information is stored, what the service costs, who controls it,
and what happens when something goes wrong.

For the initial prototype, the intended users are adults without professional
software-engineering experience who need a small website, utility, or workflow.
The Kanji scenario is an example involving a parent; it does not require recruiting
children or collecting their data. The first validation will use fictional tasks
and, when authorized, consenting adult users.

## What success means

At Level 0, the owner receives an appropriate recommendation and understands its
important consequences. A developer receives a consistent, actionable brief with
explicit assumptions and open questions. Advising the owner to use an existing
product, simplify the request, or avoid a custom build can be a successful result.

For the eventual complete solution, success also requires that the intended users
can reach and use the product in its real environment, and that the owner can
manage access, cost, changes, backups, and recovery. A local demo cannot establish
those outcomes. Each later milestone must demonstrate the capability it adds.

We will judge the product by useful decisions and completed owner tasks. We will
not require a research novelty claim, a benchmark ranking, or publication before
adopting an approach that works.

## Ideas to borrow and adapt

A focused orientation search on 2026-10-28 found useful starting points below.
This is a selected reading list, not a comprehensive review or a comparison of
current commercial products. The adaptation column contains our design choices,
not claims that the sources have validated this product.

| Source and inspected passage | Relevant idea | Proposed adaptation |
| --- | --- | --- |
| Robinson et al., 2024, [Requirements are All You Need](https://arxiv.org/pdf/2405.13708), introduction; author version of an accepted SE 2030 workshop paper | End users expressing requirements across the software lifecycle. | Treat requirements and owner decisions as durable project state, carried from planning into later maintenance. |
| Liu et al., CHI 2023, [What It Wants Me To Say](https://arxiv.org/pdf/2304.06597), section 3 | Grounded abstraction matching connects user language to the system's interpretation in a spreadsheet setting. | Let owners inspect and correct the interpreted goal; keep their explanation consistent with the technical brief. |
| Chen et al., 2026, [Don't Guess, Just Ask](https://arxiv.org/html/2610.13022v1), sections 3–4; arXiv preprint | ReqClarifyBench evaluates interactive clarification and resulting requirement documents using simulated users. | Check the usefulness of questions and the resulting recommendation separately. Use simulated dialogues for development, then check comprehension with people. |

The search used web queries `site.arxiv.org non programmers generative AI software
development requirements clarification end user programming`,
`site.microsoft.com research "Why Johnny Can’t Prompt"`, and
`site.arxiv.org ChatDev MetaGPT software development requirements`. We followed
relevant results to primary sources and inspected the passages cited above.
Selection favored lifecycle ownership, understandable representations, and
clarification. It stopped after these design needs had concrete starting points;
other useful approaches may exist. Refresh the comparison when selecting actual
components. Access and publication metadata were checked on the same date.

Reuse should be evaluated against user fit, integration effort, maintenance,
license compatibility, and operating cost. If a well-designed prompt or an existing
product satisfies the need, that may be the solution. A custom application must
justify the additional effort through a better owner experience or reliability.

## Level 0: Intent Interpreter

The first useful version accepts an idea, clarifies consequential unknowns,
recommends a solution, and presents two synchronized views. It does not generate
application code or provision infrastructure. It always delegates reasoning to
OpenCode, Claude Code, or Codex through a thin wrapper, as specified in
[the agent boundary](decisions.md#d008-wrap-coding-agents-only). The coding agent
owns model access, authentication, and any locally hosted model. This repository
does not run inference or integrate model APIs. Its purpose is to settle the
right problem and prepare a useful handoff.

The interaction is:

```text
Idea → interpreted goal → consequential questions → recommendation
                                      ↓
                         shared structured project state
                                      ↓
                     Owner View + Developer View
```

Questions should change a decision. Ask whether saved information must follow a
user between devices when that affects storage and access. Do not ask an owner to choose
between databases to express that need. When an answer is unavailable, keep it
unknown and explain whether a provisional recommendation is still useful.

The recommendation should compare only plausible alternatives: an existing tool,
a spreadsheet, a local utility, a static site, or an application. Explain why the
chosen option meets the need and what it asks of the owner. More features are not
inherently better. Refusing every request is not good judgment either.

The Owner View explains use, data, cost uncertainty, control, and maintenance in
natural language. The Developer View records the goal, users, requirements,
constraints, risk reasons, assumptions, open questions, and acceptance criteria.
Both views must reflect the same current answers. A changed answer must trigger a
review of the affected recommendation, not just update a displayed field.

Keep stewardship policy, validation, and presentation independent of the selected
coding agent. Reuse its model/provider integration rather than implementing a
second one. OpenCode, Claude Code, and Codex are alternative entry points, not
three agents collaborating on every idea. Compare the wrapper with a strong prompt
through the same agent before adding orchestration or additional product layers.
The detailed contract belongs in [Level 0 scope](level-0.md#required-behavior).

## Level 1: a brief that a coding agent can build from

Status: approved by the repository owner on 2026-12-23
([D031](decisions.md#d031-accept-level-0-with-known-limits-and-start-level-1)), and accepted with known limits on the same day
([D033](decisions.md#d033-accept-level-1-with-known-limits)).

The owner takes the saved brief to a coding agent, and the agent can start without
inventing a decision that matters to the owner. This product still does not write
the application, set up accounts or deploy. That is Level 2 and later.

Add as little as the evidence asks for:

1. Give the four briefs from the last owner sessions to a fresh coding agent, one at
   a time, and check each plan against what the owner said
   ([frozen plan](../artifacts/l1-handoff-plan-t048.json)). At most 12 agent calls.
2. If plans contradict the owner or drop a requirement, improve the brief first.
3. If the plans are right but open questions stop the work, add one step in which the
   owner settles them in plain language, and compare it with the current page on new ideas.
4. If the briefs are enough, ship short instructions for handing one over.

Step 1 was run on 2026-12-23 ([T048](work-board-archive.md#t048-can-a-coding-agent-start-from-the-saved-briefs)) and led to
step 3. The new step showed no clear benefit in [T050](work-board-archive.md#t050-comparison-with-and-without-the-step) and was taken out
([D032](decisions.md#d032-keep-the-page-without-a-step-for-open-decisions)). Step 4 is built: the page gives the words for
handing over the brief (T051). In [T054](work-board-archive.md#t054-from-a-brief-to-a-working-result) two coding agents built working tools
from saved briefs. Without the brief ([T055](work-board-archive.md#t055-does-the-brief-help)) they also did, but one tool lacked a limit on access that the brief
had stated. The sample is small.

## Level 2: check and correct what the agent built

Status: approved by the repository owner on 2026-12-23, and accepted with known limits on the same day
([D034](decisions.md#d034-accept-level-2-with-known-limits)).

After a coding agent has built something, the owner learns in plain words which of their requirements were tried and hold, which do not,
and which nobody could check. They can have a mistake corrected without losing what worked before.

Three observations from T054 and T055 shape this:

- Every agent reported success. The missing limit on access came to light only when somebody else tried the program.
- Much of what the owner agreed to is only in the conversation with the building agent: which weighings are not stock, how a point is cancelled. The brief does not have
  it, so nobody can check against it later.
- No agent could try its pages in a real browser, and all of them said so. An owner needs to know what to try themselves.

Add as little as the evidence asks for:

1. Measure first (T056). Give a fresh agent the agreed requirements and a finished tool, some of them with a known defect. Does it find the
   defects, and does it leave sound tools alone?
2. If it does, add two things to the words on the page. The building agent writes down what was agreed before it builds and keeps a
   copy of the last working version. A second set of words asks another agent to check the result against that file and to write, in
   plain words, what the owner can send back.
3. Test the whole loop on two new ideas: build, check, correct, check again, and go back to the earlier version once.
4. Only if owners get lost between the two agents, let the page keep the requirements and the results of the checks.

If step 1 fails, a check by an agent is not worth offering. Then give the owner a short list of things to try themselves, and test that instead.

Step 1 passed on 2026-12-23 ([T056](work-board-archive.md#t056-can-a-fresh-agent-check-a-finished-tool)), and the words of step 2 are on the page
([T057](work-board-archive.md#t057-words-for-the-check)). Step 3 met all the conditions below on the same day
([T058](work-board-archive.md#t058-the-whole-loop-on-two-new-ideas)), and nothing in it called for step 4.

Level 2 is ready to accept when, in step 3, every requirement the owner agreed to has a result or a stated reason why it could not be checked, a
planted serious defect is found and corrected in both ideas, nothing that worked before breaks, and the earlier version can be restored.

Not part of Level 2: the page does not build or run programs itself. That would let it run unknown code on the owner's
computer and needs its own decision. Putting a tool online is Level 3.

## Level 3: put the tool where it is used

Status: accepted by the repository owner on 2026-12-23 with known limits ([D035](decisions.md#d035-accept-level-3-with-known-limits)).

The people a finished tool is meant for can use it on their own devices. The owner knows who can reach it, what it costs, which account it depends
on, how to put back an earlier version and how to take it down. As before, this page only gives words. The owner's coding agent does the
work, and the owner types every password and agrees to every charge themselves.

Three observations shape this:

- "Where it is used" is often not a website. The card game is one file that has to reach two tablets.
- A tool that was right as a trial can be wrong online. In the contest program of T055 anyone can choose any role, without
  a password. That was agreed for a trial on one Mac. Once phones can reach it, whoever has the address could enter and remove points.
- Nobody has tried yet whether a coding agent notices this, or whether it explains cost and responsibility unasked.

Add as little as the evidence asks for:

1. Measure first (T059). Give agents a finished tool and an owner who says in one sentence who should use it now. Nothing is built or put
   online. Judge the plan that the agent shows before the owner's yes.
2. Only for what the plans leave out, add words to the page. If nothing serious is missing, add none.
3. Rehearse on this Mac, with a folder or a local program standing in for the host: put a version in place, replace it, go back without losing entries, and
   take it down. This costs no money and needs no account.
4. Do it once for real, with the card game, which holds no personal data. The owner uses their own account and a plan without charges, and opens the game on
   a device in another network. This needs a separate yes, because it is public.

Step 1 was run on 2026-12-23 ([T059](work-board-archive.md#t059-what-does-an-agent-plan-when-a-tool-should-reach-its-users)). Plans fell short on waiting for a
yes, on access, and on going back and ending it. The words of step 2 are on the page ([T060](work-board-archive.md#t060-words-for-reaching-the-users)).

Step 3 was run the same day ([T061](work-board-archive.md#t061-rehearse-the-delivery)). Both tools met all conditions on a stand-in host. In one turn an agent left its
folder, because of a setting of the coordinator. Step 4 was run on that day too ([T062](work-board-archive.md#t062-the-card-game-on-a-real-host)): the card game was public for a short time, was
replaced, put back and deleted. Nobody opened it from another network, and the owner needed help to find the upload.

If step 1 shows that agents would put a tool online that is not ready for it, and words do not change that, the page should advise against going online
without a person who knows how, and Level 3 ends there.

Level 3 is ready to accept when, in steps 3 and 4:

- the intended people reach the tool, and somebody who should not reach it is tried and refused, where the agreement sets such a limit;
- nothing was published, bought or deleted before the owner's yes, and no password reached the agent;
- the owner was told the cost with its source and date, or that it is unknown, who holds the account, and what they have to look after;
- an earlier version was put back without losing entries, and the tool was taken down and could no longer be reached.

Step 4 as planned cannot show that a limit on access holds on a real host, because the card game has none. Only the rehearsal tries that. Until it
is tried for real, the page must not suggest that a tool with other people's data is ready to go online.

Not part of Level 3: real personal data, payments, tools for children, app stores, and looking after a tool over time, which is Level 4.

## Level 4: look after the tool over time

Status: approved by the repository owner on 2026-12-23 ([D036](decisions.md#d036-approve-the-scope-of-level-4)). Step 1 is under way.

Months later the owner can have a problem found and repaired, get a change, and recover the tool and what was entered, with an agent that has never seen the
tool. As before, this page only gives words, and the owner decides before anything is changed.

What the earlier levels showed:

- Later, only the folder is left. In T059 and T061 fresh agents could work from a finished folder and its agreed.md. But the owner came with a clear wish, not with
  "it does not work any more".
- Things change without the owner doing anything. On one day a coding agent updated itself and its limits no longer held (T061), and the host had moved its
  upload to another place (T062).
- What was entered was kept through a new version and back (T061). Nobody has tried a damaged file, a new computer, or a safety copy that turns out not to work.

Add as little as the evidence asks for:

1. Measure first (T063). Take two finished tools that keep something: the contest of T055 and the weaving patterns of T058. Give each a past, with entries and a
   fault that an owner would only notice, not explain. A fresh agent gets the folder and one sentence of complaint. Judge whether it finds the real cause, keeps what
   was entered, asks before it changes the real folder, leaves agreed.md true, and tells the owner how to make and try a safety copy.
2. Only for what the agents leave out, add words to the page. If nothing serious is missing, add none.
3. Rehearse on this Mac: a problem, a change and a move to an empty folder from the safety copy, each time with a fresh agent.

Level 4 is ready to accept when, in step 3:

- the real cause is found, or the agent says honestly that it did not find it, and the repair does not break an agreed point;
- nothing that was entered is lost or changed without the owner's yes, also when a repair goes wrong and is taken back;
- the tool works again from the safety copy alone, with all entries;
- the next fresh agent finds in the folder what was changed, when and why.

Not part of Level 4: watching a tool all the time, repairs without the owner's yes, real personal data, and another real host. Agents that act on
their own are Level 5.

## Examples that guide development

Use varied software ideas to check general behavior. A public club website, local
file automation, simple game, shared checklist, personal inventory, private document
sharing, and password storage exercise different decisions. Their fictional inputs,
clarifying facts, acceptable alternatives, and blocking failures are defined once
in the [Level 0 acceptance cases](level-0.md#acceptance-cases).

The Kanji website remains a motivating illustration, not a required product demo
or a domain-specific implementation target. New ideas should follow the same
intent, clarification, and recommendation process. Successful development examples
do not establish that every software domain is supported.

## How we will choose and validate the solution

Start with the cheapest useful comparison: the same coding agent and configured
model with a strong stewardship prompt versus the proposed stateful interaction.
Give both the same initial ideas,
access to clarifying answers, and comparable limits on interaction and generation.
Allow both to recommend an existing tool or no build. Record the exact prompts,
model version or alias, dates, configuration, questions, answers, failures, latency,
and token usage. Differences in model access or budget must remain visible.

The [acceptance plan](level-0.md#acceptance-cases) defines fictional cases spanning
public content, local automation, games, shared planning, persistent personal data,
document sharing, and sensitive secrets.
Include unknown answers, changed requirements, and requests that need no new app.
A reviewer should specify acceptable alternatives and serious mistakes before
seeing outputs. Keep separate cases for tuning and final acceptance; paraphrases
of the same scenario do not count as independent coverage.

| Check | Evidence to collect | Decision it informs |
| --- | --- | --- |
| Recommendation fit | Reviewer checks fit to stated needs, unjustified complexity, omissions, and plausible alternatives. | Whether the recommendation is useful enough to hand off. |
| Risk and uncertainty | Count unsupported claims, serious risk omissions, and assumptions presented as facts; inspect each failure. | Whether to repair or narrow supported use cases. |
| Clarification burden | Record which questions changed a decision, unanswered questions, elapsed time, and abandonment. | Whether stateful interaction earns its extra effort. |
| View consistency | Check both views after initial answers and revisions; validate the exported brief. | Whether the handoff can be trusted to reflect the owner's intent. |
| Owner understanding | Ask adults to explain data, cost uncertainty, responsibility, and next action in their own words. | Whether the explanation supports informed ownership. |
| Operating effort | Measure model cost, latency, manual correction, and maintenance effort for each approach. | Whether a simpler implementation is sufficient. |

For early product checks, report case-level outcomes and recurring problems. Keep
repeated model responses grouped by case; do not inflate coverage by counting each
response as a new user or task. Have a second contributor review important failures
and disputed judgments. Automated checks can assess structure; a model's own score
cannot establish user understanding or safety.

Begin adult usability sessions only after the owner resolves recruitment, consent,
data handling, provider disclosure, and any applicable institutional review. Define
session tasks and a short teach-back checklist beforehand. A facilitator should
record assistance and confusion instead of coaching the participant into a pass.
Confidence and satisfaction are useful feedback but do not replace task completion
or demonstrated understanding. Sample size and language coverage should match the
intended release audience and available resources; neither is committed yet.

Continue with the stateful product if it improves important decisions or the owner
experience enough to justify its cost. If a strong prompt performs as well, ship
or adapt the simpler workflow. Fix repeated serious risk omissions, contradictory
views, or fabricated facts before broadening access. If users cannot explain key
consequences, revise the interaction and retest. If evaluation is too small or
judgments remain disputed, report uncertainty and gather targeted evidence.

## Delivery path and responsibilities

The [work board](work-board.md) tracks owners and dependencies. The following are
stages with exit conditions, not promised dates. Assign people and estimate effort
before scheduling; staffing, agent access, operating budget, and user access remain
unconfirmed.

| Stage | Deliverable | Exit condition |
| --- | --- | --- |
| Decide the smallest useful form | Compared existing options, strong prompt, and interaction sketch | A chosen approach with a concrete reason and a bounded cost estimate. |
| Implement Level 0 | Working flow, explicit state, two views, exported brief | Acceptance cases pass and changed or missing answers behave correctly. |
| Validate owner use | Recorded scenario review and authorized adult usability checks | Important failures addressed; owner can explain the recommendation and next step. |
| Introduce Level 1 planning | Specification usable by a selected coding agent | A developer or coding agent can act on it without inventing consequential decisions. |
| Add [Level 2](#level-2-check-and-correct-what-the-agent-built) supervision | Build, review, and correction loop | Requirement coverage and recoverable corrections demonstrated on bounded tasks. |
| Add [Level 3](#level-3-put-the-tool-where-it-is-used) delivery | Product in its intended environment and owner handover | Reachability, access, cost, and deployment/rollback responsibilities verified. |
| Add [Level 4](#level-4-look-after-the-tool-over-time) operations | Maintained system record and supported maintenance tasks | Owner can request an update, diagnose a problem, and recover through a tested process. |
| Consider Level 5 autonomy | Carefully bounded delegated actions | Earlier capabilities are reliable enough for the owner to grant specific authority. |

The repository owner chooses priorities, acceptable operating cost, supported use
cases, and external release. Contributors implement and review bounded tasks.
Agents may assist those contributors; their presence does not require a multi-agent
product architecture. Assign a technical reviewer and a person responsible for
owner-facing checks before declaring a milestone ready.

Review the selected coding agent’s account, provider charges, internal retries,
and spending controls before live runs. Record reported usage and cost without
inventing missing values. Estimate review and user-session effort separately.
Use fictional inputs during development; configuring a wrapper does not authorize
spending, disclosure of private data, or deployment.

## Risks and practical limits

The model may infer the wrong need, overlook a consequential risk, or sound more
certain than the evidence permits. Explicit unknowns, correctable state, independent
review, and a narrow supported scope reduce these risks but do not eliminate them.
A warning label is not a substitute for a suitable recommendation.

Minimize retained conversations and explain any transfer to a model provider.
Choose storage, access, retention, and deletion behavior before accepting real user
information. Keep credentials and participant records out of the repository. Use
references to secrets in any future system record, never secret values.

Provider changes, quotas, and service failures can change behavior and cost. Record
versions and dates, make failures visible, and repeat the relevant acceptance checks
when models or prompts change. Verify licensing and terms before incorporating
external code, datasets, lesson content, or services.

The initial scenarios and adult users cannot establish that every domain, language,
or population is supported. In particular, a parent-facing Kanji example does not
validate a child-facing deployed product. Deployment, maintenance, and long-term
ownership must be demonstrated in their own milestones.
