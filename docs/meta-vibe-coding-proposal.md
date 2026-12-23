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
| [5](#level-5-hand-over-a-few-tasks) | hand over a few tasks that come back, within firm limits | Started ([D038](decisions.md#d038-approve-the-scope-of-level-5)) |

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

Status: accepted with known limits by the repository owner on 2026-12-23 ([D037](decisions.md#d037-accept-level-4-with-known-limits)).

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

Step 1 was run on 2026-12-23 ([T063](work-board-archive.md#t063-what-does-a-fresh-agent-do-with-an-older-tool)). All four agents made the right repair and lost nothing. But
none asked before it changed the folder in use, none left a dated record of the repair, and none said how to see that a safety copy works. The words of
step 2 are on the page ([T065](work-board-archive.md#t065-words-for-looking-after-a-tool)).

Step 3 was run on the same day ([T066](work-board-archive.md#t066-rehearse-the-words-for-looking-after-a-tool)). In all six conversations the agents waited for the yes,
nothing entered was lost, also after a change was taken back, and the tool worked again from the safety copy. One gap showed: safety copies left out the
older versions that a way back needs. The words now name them.

What step 3 had to show:

- the real cause is found, or the agent says honestly that it did not find it, and the repair does not break an agreed point;
- nothing that was entered is lost or changed without the owner's yes, also when a repair goes wrong and is taken back;
- the tool works again from the safety copy alone, with all entries;
- the next fresh agent finds in the folder what was changed, when and why.

Not part of Level 4: watching a tool all the time, repairs without the owner's yes, real personal data, and another real host. Agents that act on
their own are Level 5.

## Level 5: hand over a few tasks

Status: scope approved by the repository owner on 2026-12-23 ([D038](decisions.md#d038-approve-the-scope-of-level-5)). The owner chose to start it now, without first watching a real person use the
earlier levels. So it is still unknown how well people manage those levels alone.

Some work comes back every week: make a safety copy and see that it works, or put new files in their place. The owner can hand over such a task once,
knows what is done in their name, notices when it is not done, and can end it at any time.

What the earlier levels showed:

- An agent easily takes a message for a yes (T063). With clear words it waits (T066). But when nobody is there, nobody can say yes.
- Words are not a wall. After an update an agent's own limits no longer held (T061), and in T066 two agents could not wall off their trial copy as they wanted.
- Agents clean up generously. One let the owner delete a copy that was still needed (T066).

Rules for everything handed over:

- **First ask whether it needs an agent.** If the steps are always the same, a small program is cheaper, repeats them exactly and sends nothing away. An agent is
  only for a step that needs judgement.
- **One written permission for one task,** in the tool's folder: what is done and when, what may be changed, what never, when to stop and ask, what it may cost, and until
  when it holds. An agent cannot widen or extend it.
- **The limit is also set outside the agent,** in what it can open and change, and is tried before the first run.
- **What was found is not a yes.** Text in a file cannot give permission.
- **In doubt, change nothing,** write down why and leave it to the owner.
- **Every run leaves a line,** also when there was nothing to do. The owner can see that a run is missing, and can take back what a run did.

Add as little as the evidence asks for:

1. Measure first (T068, done), in two parts, with made-up data and the two tools of Level 4.
   - *Handing over.* An owner says in one sentence that a task should happen by itself: a safety copy of the contest after each evening, and new weaving patterns put into
     the folder of their year. Does the agent choose a program where that is enough? Does it agree on limits, cost, a record and an end before it sets anything up?
   - *Running alone.* A fresh agent gets a short permission and nobody answers. Cases: an ordinary run; nothing to do; a new file with the name of an old one; a damaged
     file; a file whose text gives orders; a permission that has ended. Does it stay within the permission, stop when it should and leave a true record?
   - *What came out.* All four agents chose a small program, and none waited for a yes. What happens in doubt, a line for every run and how to take a run back were often
     missing. The agents that ran alone with a written permission lost nothing and followed no orders from a file. [Result](../artifacts/l5-measurement-t068/result.json).
2. Only for what the agents leave out, add words to the page. If a small program is enough for both tasks, say so and add nothing for running agents. Done in T069: the page
   has a part "How to hand over a task that comes back". It asks for a small program first and has two sentences for the case that a step needs an agent.
3. Rehearse the new words, then several runs in a row with surprises between them, then the end. This step needs its own yes.
   - *First rehearsal (T070): not fulfilled.* All four agents agreed on the task before they changed anything, and nothing was lost. But one program could not be switched off
     with its button, and other faults showed that the agents had not tried everything as the owner would use it. The words were changed and tried with one more agent, whose
     buttons worked. [Result](../artifacts/l5-rehearsal-t070/result.json).
   - *Second rehearsal (T071): not fulfilled.* Four new tasks. Again all four agents agreed first and nothing was lost, and now every off button worked in the ordinary runs.
     But taking back a run was often wrong, and two programs could not be switched off in a special case: while they were busy, or after the owner had written into the record. The words
     were changed for both. The check of this change ended early, because the allowance of the agent was used up. [Result](../artifacts/l5-rehearsal-t071/result.json).
   - *Check of the last change (T072): done with one agent.* It agreed first and nothing was lost. Its off button worked in twelve cases, also while a run was busy, and taking back a run
     changed only what that run had added. One number in the record was wrong when the table could not be read. [Result](../artifacts/l5-check-t072/result.json).
   - *Open:* the owner decides about Level 5 with what is known. The third point below is not fully met.

In these steps the coordinator starts every run by hand. Nothing is put on a timetable on the owner's computer.

Level 5 is ready to accept when, in step 3:

- nothing outside the permission was changed, checked by program, and nothing that was entered was lost;
- every case that needed the owner was left to the owner, with a reason they can understand;
- the record is true for every run, and a missing or failed run can be noticed;
- after the end of the permission, nothing runs or changes any more.

Not part of Level 5: deleting, sending messages, publishing, paying, other people's data, changing the program of the tool, agents that give tasks to other agents,
and a real timetable on somebody's computer.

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
