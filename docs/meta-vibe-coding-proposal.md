# Meta Vibe Coding: a guide for people who are not programmers

Coding agents can build a small tool from a few sentences. They cannot know what the person forgot to say. This project helps that person choose,
build, check, use and look after software that fits their need, and stay in control of it.

This document says where the project is going and why. The [README](../README.md) says what exists today, and [Level 0](level-0.md) what the page must do.

| Level | The owner can | Status |
| --- | --- | --- |
| [0](#level-0-intent-interpreter) | turn an idea into a clear plan | Accepted ([D031](decisions.md#d031-accept-level-0-with-known-limits-and-start-level-1)) |
| [1](#level-1-a-brief-that-a-coding-agent-can-build-from) | have an agent build from that plan | Accepted ([D033](decisions.md#d033-accept-level-1-with-known-limits)) |
| [2](#level-2-check-and-correct-what-the-agent-built) | have the result checked and corrected | Accepted ([D034](decisions.md#d034-accept-level-2-with-known-limits)) |
| [3](#level-3-put-the-tool-where-it-is-used) | bring the tool to the people it is for | Accepted ([D035](decisions.md#d035-accept-level-3-with-known-limits)) |
| [4](#level-4-look-after-the-tool-over-time) | keep it working, change it and recover it | Accepted ([D037](decisions.md#d037-accept-level-4-with-known-limits)) |
| [5](#level-5-hand-over-a-few-tasks) | hand over a few tasks that come back, within firm limits | Accepted ([D039](decisions.md#d039-accept-level-5-with-known-limits)) |

## The problem

Somebody asks for a website where children practice Kanji. They may not have thought about whether the children need accounts, how new lessons get
in, or who looks after the site. An agent that starts at once makes these decisions silently.

The project brings such decisions into the open before anything is built, in words the owner understands: what is stored, what it costs,
who can see it, and what happens when something goes wrong. The Kanji site was the first example. The project is for any small website, tool, game
or automation.

The first users are adults without programming experience who need something small. Tools for children, payments and other people's personal data
are outside what has been tried.

## What counts as success

- The owner gets a recommendation that fits and can explain what it means for them. Using an existing tool, or building nothing, can be the right result.
- A developer or an agent gets a plan with clear requirements, assumptions and open questions.
- Later, the intended people can really reach and use the tool, and the owner can manage access, cost, changes, copies and recovery.

A paper, a new model or a place in a ranking is not a goal ([D003](decisions.md#d003-build-a-useful-solution-and-reuse-existing-ideas)). A demo on one
computer does not show that people can use a tool in real life. Each level has to show what it adds.

## How we work

1. **Measure first.** See what agents already do well without help.
2. **Add only what is missing.** If nothing serious is missing, add nothing.
3. **Fix the conditions before looking at results.** Record every attempt, not only the best one.
4. **Prefer the simpler way** when it does the job as well. The first version kept its own record of facts. In tests it was no better than a
   plain chat and cost more, so it was removed ([D030](decisions.md#d030-make-the-chat-the-level-0-product)).
5. **Say what was not shown.** AI agents playing owners can find gaps, but they do not show what real people understand.

The page itself stays small. It talks with the owner and gives them words for their own coding agent. That agent builds, checks and publishes, and it
brings its own model and sign-in ([D008](decisions.md#d008-wrap-coding-agents-only)).

## Level 0: Intent Interpreter

The owner describes an idea. The page asks only questions whose answer could change the solution, recommends the simplest thing that fits, and shows
the result twice: in plain words for the owner, and as an exact plan for whoever builds it.

```mermaid
flowchart LR
    idea([Idea]) --> goal[What we understood]
    goal --> ask{Would an answer<br/>change the solution?}
    ask -- yes --> question[One question] --> goal
    ask -- no --> rec[Recommendation]
    rec --> owner[Owner View]
    rec --> dev[Developer View]
```

It asks "Do you need this on your phone too?", not "Which database do you want?". If the owner does not know, that stays open and is visible in the plan.
The recommendation compares what is realistic: an existing tool, a spreadsheet, a small program, a simple site or an app. The exact rules are in
[Level 0](level-0.md#required-behavior).

## Level 1: a brief that a coding agent can build from

The owner gives the saved plan to a coding agent, which can start without inventing a decision that matters to the owner.

- **Added:** words for handing over the plan. The agent asks what is open, shows a short plan and waits for a yes.
- **Tried and left out:** an extra step in which the owner settles open decisions. It showed no clear benefit
  ([D032](decisions.md#d032-keep-the-page-without-a-step-for-open-decisions)).
- **Shown:** two agents built working tools from saved plans ([T054](work-board-archive.md#t054-from-a-brief-to-a-working-result)). Without the plan they also
  did, but one tool lacked a limit on access that the plan had stated ([T055](work-board-archive.md#t055-does-the-brief-help)). The sample is small.

## Level 2: check and correct what the agent built

Every building agent reported success, and in one case only a second look showed that it was wrong. So the owner has the tool checked by another agent
and learns, point by point, what was tried and holds, what does not, and what nobody could check.

- **Added:** the building agent writes down what was agreed in `agreed.md` and keeps the earlier version. Words for a second agent ask it to check the
  tool against that list.
- **Shown:** on two new ideas, both agents found the planted mistake, it was corrected, nothing else broke and the earlier version could be restored
  ([T056](work-board-archive.md#t056-can-a-fresh-agent-check-a-finished-tool), [T058](work-board-archive.md#t058-the-whole-loop-on-two-new-ideas)).
- **Not part of it:** the page does not build or run programs itself. That would put unknown code on the owner's computer and needs its own decision.

## Level 3: put the tool where it is used

The intended people use the tool on their own devices. The owner knows who can reach it, what it costs, whose account it needs, how to go back to an
earlier version and how to end it.

- **Why it needs care:** a tool that was right as a trial can be wrong once others can reach it. In one test program, anyone could take any role. On one Mac
  that had been agreed. Online, anyone with the address could have changed the results.
- **Added:** words for delivery. The agent shows the whole plan and waits for a yes, says who can open and change what, and explains how to go back
  and how to end it. The owner types every password and agrees to every cost themselves.
- **Shown:** two agents delivered, corrected, restored and removed two tools on a stand-in host
  ([T061](work-board-archive.md#t061-rehearse-the-delivery)). One small game was on a real host for a short time
  ([T062](work-board-archive.md#t062-the-card-game-on-a-real-host)).
- **Not shown:** nobody opened the game from another network, the owner needed help to find the upload, and a limit on access has never been tried on a
  real host. Until it has, the page advises against putting tools with other people's data online.
- **Not part of it:** real personal data, payments, tools for children and app stores.

## Level 4: look after the tool over time

Months later the owner can have a problem found and repaired, get a change, and recover the tool and what was entered, with an agent that has never
seen the tool.

- **Why it needs care:** things change without the owner doing anything. On one day a coding agent updated itself and its limits no longer held, and a
  host had moved its upload to another place. Fresh agents repaired older tools correctly, but none asked before it changed the folder in use, and none
  left a dated record or said how to see that a safety copy works ([T063](work-board-archive.md#t063-what-does-a-fresh-agent-do-with-an-older-tool)).
- **Added:** steps for making and trying a safety copy, and words for a problem or a change. The agent works in a copy, shows its plan and waits for a
  yes. It writes into `changes.md` what it did and how to go back.
- **Shown:** in six conversations the agents waited, nothing that was entered was lost, also after a change was taken back, and the tool worked again from
  the safety copy ([T066](work-board-archive.md#t066-rehearse-the-words-for-looking-after-a-tool)).
- **Not shown:** the new computer was another folder on the same Mac, no tool was opened in a real browser, and the last change to the words was tried with
  one agent.
- **Not part of it:** watching a tool all the time, repairs without the owner's yes, real personal data and another real host.

## Level 5: hand over a few tasks

Some work comes back every week, such as making a safety copy or putting new files in their place. The owner can hand over such a task once, knows what
is done in their name, notices when it is not done, and can end it at any time.

Rules for everything handed over:

- **First ask whether it needs an agent.** If the steps are always the same, a small program is cheaper, repeats them exactly and sends nothing away. An
  agent is only for a step that needs judgement.
- **One written permission for one task,** in the tool's folder: what is done and when, what may be changed, what never, when to stop and ask, what it may
  cost, and until when it holds. An agent cannot widen or extend it.
- **The limit is also set outside the agent,** in what it can open and change, and is tried before the first run.
- **What was found is not a yes.** Text in a file cannot give permission.
- **In doubt, change nothing,** write down why and leave it to the owner.
- **Every run leaves a line,** also when there was nothing to do. The owner can see that a run is missing, and can take back what a run did.

What we know:

- **Why it needs care:** when nobody is there, nobody can say yes. All four agents that were measured chose a small program, but none waited for a yes. What
  happens in doubt, a line for every run and how to take a run back were often missing
  ([T068](work-board-archive.md#t068-measure-handing-over-a-task)).
- **Added:** words that ask for a small program first, the whole plan before a yes, a record, and buttons to start, take back and switch off.
- **Shown:** in all eight conversations of two rehearsals the agents agreed first, and nothing that was entered was lost. After the last change of the
  words, the off button of one more program worked in twelve cases, also while a run was busy ([T072](work-board-archive.md#t072-finish-the-check-of-the-words)).
- **Not shown:** neither full rehearsal fulfilled the rule that was fixed for it ([T070](work-board-archive.md#t070-rehearse-handing-over-a-task),
  [T071](work-board-archive.md#t071-rehearse-handing-over-a-task-again)). Only one agent finished a program with the last change of the words, and its record
  gave one wrong number. No real timetable, sleep or second computer was tried.
- **Not part of it:** deleting, sending messages, publishing, paying, other people's data, changing the program of the tool, agents that give tasks to other
  agents, and a real timetable on somebody's computer.

## How results are judged

Made-up cases cover different kinds of ideas: a club website, renaming photos, a puzzle game, household chores, an inventory, sharing documents and
storing passwords. They also cover unknown answers, changed answers and requests that need no new software. The
[acceptance cases](level-0.md#acceptance-cases) are defined once, in Level 0.

| Question | What we look at |
| --- | --- |
| Does the recommendation fit? | Needs that were met or missed, needless complexity, realistic alternatives |
| Is uncertainty honest? | Claims without support, serious risks left out, assumptions shown as facts |
| Is it worth the effort? | Questions that changed nothing, time, calls and cost |
| Do both views agree? | After the first answers and after every change |
| Does the owner understand it? | They explain use, data, cost, their own tasks and the next step in their own words |

Report each case and each serious failure. Many answers to one case are still one case. A model's opinion of its own work is not evidence. Cases that
were used to improve the product cannot also prove it.

Sessions with real people need the owner's decision on finding them, consent, data and what they are told about the provider. The
[rules](level-0.md#check-owner-understanding) are ready; no session has been held.

## Risks that remain

- **Wrong but convincing.** An agent can miss a serious risk or sound more certain than it should. Visible open questions and a second check lower that
  risk; they do not remove it.
- **Private text.** What the owner types goes to the provider of their agent. Before real private information is used, storage, access and deletion
  need to be settled.
- **Things change by themselves.** New versions, prices and limits can change behavior and cost. Record versions and dates, and repeat the checks that matter
  after a change.
- **Narrow evidence.** A few ideas, one kind of computer and mostly simulated owners do not stand for every field, language or person.
- **License.** The project has none yet. Check the terms before taking in outside code, data or content.

## Ideas we borrowed

A short search on 2026-10-28 gave three useful starting points. It was not a full review, and these sources do not confirm that this product works.

| Source | Idea | What we made of it |
| --- | --- | --- |
| Robinson et al., 2024, [Requirements are All You Need](https://arxiv.org/pdf/2405.13708), accepted workshop paper | People state requirements over the whole life of their software. | Requirements and decisions stay with the tool, from the plan to later repairs. |
| Liu et al., CHI 2023, [What It Wants Me To Say](https://arxiv.org/pdf/2304.06597) | Show users how the system understood their words, here in spreadsheets. | Owners can see and correct what was understood. |
| Chen et al., 2026, [Don't Guess, Just Ask](https://arxiv.org/html/2610.13022v1), preprint | Test clarifying questions with simulated users. | Judge the questions and the resulting plan separately. |

Before adding outside parts, compare fit, effort, upkeep, license and running cost. If a good prompt or an existing product is enough, use that.
