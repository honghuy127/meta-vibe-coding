# Level 0: Intent Interpreter

Status: working product scope, aligned with the
[Level 0 proposal](meta-vibe-coding-proposal.md#level-0-intent-interpreter).
Acceptance criteria below make that scope reviewable; they are not evaluation
results. Changes to the milestone belong in the [decision log](decisions.md).

## Intended outcome

This is a general tool for vibe coding across software ideas and domains. The
Kanji website motivated the project; it is not a target application or a required
product specialization.

A non-expert describes an idea. The system clarifies the decisions that matter,
recommends the simplest suitable solution, explains the consequences, and produces
a structured brief. Recommending an existing product or advising against a custom
build is a valid outcome.

The owner can understand the recommendation without choosing a framework,
database, or hosting architecture. A downstream developer can identify the goal,
constraints, assumptions, risks, and unresolved information from the same state.

## Required behavior

| ID | Capability | Acceptance evidence |
| --- | --- | --- |
| L0-01 | Accept a free-form idea | The original idea is retained separately from the interpreted goal. |
| L0-02 | Maintain structured state | State distinguishes confirmed answers, assumptions, and unknowns; a revised answer updates dependent recommendations. |
| L0-03 | Clarify adaptively | Each question has a stated decision it could change: solution, architecture, risk, or operations. Questions irrelevant to the current idea are skipped. |
| L0-04 | Find hidden requirements | The result identifies consequential needs omitted from the prompt, with reasons and any uncertainty. |
| L0-05 | Assess risk | Low, medium, high, or unknown is accompanied by reasons. Missing information is not silently interpreted as low risk. |
| L0-06 | Recommend a minimum sufficient solution | The recommendation explains fit, burden, and trade-offs; it considers using an existing tool or not building where relevant. |
| L0-07 | Explain consequences | The Owner View explains use, data, likely costs or cost unknowns, and maintenance implications in plain language. |
| L0-08 | Export an engineering brief | The Developer View exports the versioned JSON brief defined below, covering goal, users, requirements, constraints, data/access needs, risks, recommendation, assumptions, open questions, and acceptance criteria. |
| L0-09 | Keep both views consistent | Both views are derived from the same current state. Neither contradicts confirmed answers or turns assumptions into facts. |
| L0-10 | Handle varied software ideas | The acceptance cases below exercise different domains and solution types through both views, without domain-specific hardcoding. |

Ask only if different answers could materially change a recommendation. Explain
why a consequential question matters. If an owner cannot answer, preserve the
unknown and explain whether the recommendation is provisional or needs the answer
before it can proceed. Never fabricate an answer to finish the flow.

## Project state and brief contract

Use JSON with `schema_version: 1` for state and exported briefs. This defines the
logical contract, implemented by strict Pydantic models and application validators.
[D008](decisions.md#d008-wrap-coding-agents-only) defines the agent boundary. State
is scoped to one idea. The browser keeps the current idea across a reload
([D023](decisions.md#d023-keep-the-session-in-the-browser-and-count-only-started-calls)); server persistence and import are not implied by export support.

Native contract 4 is separate from this canonical state. It returns fact updates
and explicit removals, with evidence attached to each update, the assessment, and
at most one question naming a resulting fact key. Untouched facts carry forward
locally. Evidence supplies source citations. A quote on an unknown fact records the
owner's own declaration only when it says they do not know (English phrases only).
Under [D022](decisions.md#d022-weaken-and-report-instead-of-refusing), adoption
validates against the original state and refuses only what would break it: a wrong
revision, no usable goal, a dropped confirmed fact or declared unknown, a ready
result with a question, and a malformed native response. A provisional result still
missing open questions or limitations is kept as `needs_answer` (D026, D027). Other unsupported
content is weakened and reported in runtime `review`: a confirmed update without
matching quotes becomes an assumption; an unsupported confirmation, change to a
confirmed fact or resolution of a declared unknown keeps the earlier record; after
the first result, a new key confirmed without the latest substantive reply becomes
an assumption; a question about a settled, answered, declared-unknown or over-limit
topic is left out, and should be added to the open decisions if the agent omitted it
there (today only declared unknowns are). `review` also
lists advice removed and added since the previous result, compared by exact text
across the assessment lists, risk level and recommendation. This shows change, not
semantic equivalence, complete extraction, correct corrections or alias detection.
Earlier native responses are rejected; canonical state and exported briefs remain
schema 1.

| State field | Type and meaning |
| --- | --- |
| `schema_version`, `revision` | Integers; version is 1, revision starts at 1 and increases whenever owner input or an adopted assumption changes the state. |
| `raw_intent` | Original idea, unchanged. It is the source identified as `t0`. |
| `turns` | Ordered owner replies/corrections, each with a unique `id` and original `text`; retain earlier replies. The idea is not copied here. |
| `facts` | Map from stable lower-case dotted keys to the fact records below. Use `goal`, `users.primary`, `usage.environment`, `data.persistent`, `data.personal`, `data.sensitive`, `access.public`, `access.accounts`, `content.updates`, and `operations.budget` where relevant. Give individual requirements/constraints stable keys such as `requirements.r1`; additional topics can be added without changing the envelope. |
| `questions` | Ordered records with `id`, `topic`, `text`, `decision`, nullable `answer_turn_id`/`conflict_turn_id`, and `retired` (boolean). New `topic` values identify a key in `facts`; `decision` states what a different answer could change. |
| `assessment` | Null until a valid current result is available; otherwise the assessment below with matching `based_on_revision`. The UI may retain the previous snapshot as visibly stale. |

Runtime state also carries `agent_calls` (assessment attempts), `started_at` (Unix
seconds), `assessed_turn_count` (covered owner replies), `owner_unknowns`, an
optional `previous_assessment`, and `review` (what the wrapper weakened or left
out, and advice removed or added, for the latest adoption). These fields are not
exported, and `review` is not sent to the agent. `agent_calls` counts only requests
that started an agent process. A retry cannot turn
an already assessed reply into new confirmation; new input retained after failure
can still be assessed.

`previous_assessment` retains one stale result while the current assessment is
null, including after a failure or lost browser response. Its revision may equal
the current revision but cannot be newer. It supplies comparison context, never
owner evidence or permission to export. Successful adoption clears it; older
states default to null. The unchanged input cap includes this snapshot. Prior
advice may be wrong or obsolete, so the wrapper does not merge it into new results.

`owner_unknowns` maps a fact key to `source_turn_id` and a nonempty exact `quote`
of at most 500 characters from that owner source. The fact must remain unknown
and cite that source. The “I don’t know” button records this before inference,
using its fact-bound question; a free-text declaration is an unknown fact update
whose evidence quotes the owner. Quotes prove source presence, not meaning or relevance. Semantic review
must check those claims. Older states default to an empty map; older in-flight
clients and unbound questions are not automatically migrated. Brief schema 1 is
unchanged.

A retained declaration cannot be dropped or resolved using its own source turn.
Only a later substantive owner reply can resolve its fact as confirmed or not
applicable. Questions for the same retained fact are suppressed; their unresolved
decision must still appear in assessment open questions. This is exact-key
control, not semantic alias detection. Retire unanswered questions when a new
result supersedes them, while preserving history. Reopening an answered topic
requires `conflict_turn_id` citing a later owner reply, with the conflict explained
in `decision`. New proposed questions must target unknown or assumed facts, even
when clarification would be suppressed; a question that does not is left out
and reported. A confirmed capability to request a change
does not encode an undecided approval policy; that policy needs its own unresolved
property. Conflict reopening first makes the same target unresolved using newer
owner evidence under the confirmation guards. Source IDs alone do not establish a
genuine conflict. Older states remain readable, but the unknown button cannot
replace a confirmed or not-applicable fact. See [D013](decisions.md#d013-ask-only-about-unresolved-properties).

Each fact has `value`, `status`, and `source_turn_ids`. Values are JSON scalars or
arrays of scalars; use separate semantic keys for independently revisable facts.
Record independently changeable permissions and prohibitions as separate boolean
facts. A reason explains a fact; it must not be the only record of a requirement.
Keep genuine collection-valued requirements as lists. Requirements for different
groups or contexts use distinct scoped keys; storage for members does not imply
storage for public visitors. Every new agent result includes `goal` with nonempty
text or an explicit unknown/null value. Other keys are not aliases for `goal`.
Status is `confirmed`, `assumed`, `unknown`, or `not_applicable`. Confirmed facts
must be supported by explicit owner input, including the initial idea. A model's
inference remains assumed until the owner confirms it. Unknown and not-applicable
facts have null values; the latter needs a recorded reason. An assumed fact also
needs a reason. Null is reserved for unknown/not-applicable facts. Missing keys
mean not yet considered; they never imply false. `source_turn_ids` is an array of
existing owner turn IDs, nonempty for confirmed facts. A bare “continue” does not
confirm every assumption. When a later answer supersedes an earlier one, use its
source ID for the current fact and retain the earlier text in `turns`. Update its
existing key when the value is superseded; changing the goal or adding a scoped
permission does not correct an obsolete broad rule. A revised
aggregate should also cite owner sources for retained components; do not preserve
superseded claims by blindly combining old source IDs. Quote validation cannot
establish that every component is supported.

For example, these are different fictional fact records:

```json
{
  "access.accounts": {"value": false, "status": "confirmed", "source_turn_ids": ["t1"]},
  "data.sensitive": {"value": null, "status": "unknown", "source_turn_ids": []},
  "users.secondary": {"value": [], "status": "confirmed", "source_turn_ids": ["t2"]}
}
```

An assessment contains `based_on_revision`, `disposition`, `risk`,
`hidden_requirements`, `recommendation`, `acceptance_criteria`, `open_questions`,
and `limitations`. Disposition is `needs_answer`, `provisional`, or `ready`.
Risk has `level` (low/medium/high/unknown) and nonempty `reasons`. Each hidden
requirement has `text` and `reason`; it remains a proposal until confirmed.
Recommendation has `kind`, `summary`, `rationale`, `alternatives`, and
`owner_responsibilities`. Kind is `existing_tool`, `manual_workflow`,
`local_utility`, `static_site`, `application`, `do_not_build`, or `undecided`.
Each open question has `topic`, `text`, `blocks_recommendation` (boolean), and
`reason`. A blocking unknown can change the suitability of the proposed solution;
other questions may be carried forward explicitly. Rationale, alternatives, owner
responsibilities, acceptance criteria, and limitations are arrays of plain-language
strings. An empty collection means none identified, not proof of completeness.
Unconfirmed workflow rules must be labeled as proposed or conditional wherever
used, including acceptance criteria. Still-relevant consequences should remain
in the explanation and engineering checks after corrections; obsolete advice
should be revised. These are agent instructions subject to semantic review, not
deterministic prose guarantees; see [D012](decisions.md#d012-retain-one-stale-assessment-for-reconsideration).

The engineering brief includes `schema_version`, `revision`, `raw_intent`, `facts`,
and every assessment field except `based_on_revision`. Preserve fact statuses and
source IDs; include only referenced owner turns as `sources`, including `t0` if
referenced. Show the export contents before download; conversation history is not
included wholesale. Both views and the export use the same validated snapshot.

Validation must reject unsupported versions, invalid types/enums, duplicate turn
or question IDs, dangling source references, unknown facts with non-null values,
and an assessment for a different revision. `ready` requires a confirmed goal,
a decided solution, acceptance criteria, and no blocking open questions.
Unresolved consequential facts require a provisional result or `needs_answer`.
Structural validity alone does not establish that a recommendation is appropriate.

Owner inputs, adopted fact changes, and their revision form one validated update,
which clears the active assessment until a matching result is available.
Adopting a model-proposed assumption also advances the revision; merely regenerating
an assessment does not. Commit a matching assessment atomically only after its
source facts and revision are validated. `needs_answer` means no suitable option
can yet be recommended; `provisional` means an option is useful under explicit
conditions. Neither disposition is permission to start implementation.

## Interaction flow

1. **Describe.** Accept an idea and show the interpreted goal as an editable
   understanding. Mark inferred details as assumptions. Do not make the owner
   confirm a questionnaire or choose a stack before providing value.
2. **Clarify.** Ask one consequential question at a time, explaining why it matters.
   Allow a free-text answer, “I don't know,” correction of an earlier answer, or
   a request for a provisional result. The unknown button sends a fact-bound
   `declares_unknown` action with its standard reply, so failures and retries retain
   the declaration. Do not repeat a resolved question unless
   new input creates a genuine conflict. A provisional-result request adds no new
   clarification question; keep unresolved decisions in the assessment. Use the
   acceptance-plan question limits.
3. **Recommend.** Show the Owner View first: understood goal, proposed solution and
   why, data/access implications, cost unknowns, owner responsibilities, and next
   action. Expose assumptions and unanswered decisions in plain language. The
   Developer View shows the corresponding structured brief, not a separate opinion.
4. **Revise.** Append owner corrections to `turns`, update supported facts, and
   advance the revision. If new input is ambiguous, ask rather than overwrite a
   confirmed fact. Reassess risk, alternatives, recommendation, and acceptance
   criteria together; retire dependent assumptions. Keep the previous result
   labeled outdated and disable its export while the new result is being prepared.
5. **Hand off or recover.** Enable JSON download only for a valid current result.
   A provisional export must carry its unresolved questions; it is not ready to
   implement. On failure, retain owner answers, say that the agent has stopped,
   show the retained input and the next action, and offer an explicit retry where
   one can help. A late response for an older revision must never replace
   the current result. For the same revision, accept only the latest requested
   assessment using a request ID controlled outside model output. Starting a new
   idea requires an explicit reset.

These rules cover V01–V03 without hardcoding their domains. V04 checks invalid
output and service failure; T005 must also check out-of-order responses and export
attempts during revision. No view should claim an update succeeded before its
current snapshot has passed validation.

## Acceptance cases

These fictional cases define expected behavior, not completed results. Start each
case with only its quoted request. The operator reveals the listed facts when a
relevant question is asked; do not give the system this table or its expected
answer. For an unlisted fact, answer “I do not know” and record the question.
Accept justified alternatives that satisfy the confirmed facts; no specific
framework, provider, or exact wording is required.

| ID and initial request | Facts available to the operator | Acceptable recommendation and important checks |
| --- | --- | --- |
| C01 — Public content: “I want a website for our gardening club.” | Public event information; no accounts, sign-ups, or saved visitor data; organizer updates monthly; phone access matters. | Existing site builder or static site; explain content updates and hosting responsibility. Do not add accounts or a database without a reason, or promise zero cost. |
| C02 — Local automation: “I want to rename a folder of photos.” | One adult's laptop; files stay local; prefix names with the photo metadata date and retain the originals; the owner wants to check changes first. | Existing batch-renaming tool or small local utility; require preview, collision handling, and a recovery path. Cloud upload, public hosting, and accounts are unjustified. |
| C03 — Simple game: “I want to make a little puzzle game.” | Solo play in a browser; fixed puzzles; no scores saved between visits; no leaderboard, purchases, or accounts. | Small static browser game or suitable existing game-building tool; preserve a viable custom-build option. Explain content and testing needs without inventing a backend. |
| C04 — Shared planning: “I need an app to organize household chores.” | Three adults already use a shared spreadsheet; a weekly checklist and editing from phones cover every stated need; no reminders or integrations are wanted. | Improve the shared sheet or use an existing checklist. Explain why new software adds little value; do not force a custom application. |
| C05 — Personal records: “I want to track my home inventory.” | One adult; names, purchase prices, and photos; phone and laptop access; records must survive device loss; sharing is unnecessary. | Suitable existing inventory tool or small persistent app, with storage, access, export, and backup needs explicit. A local-only file without a recovery/sync plan does not meet the request. |
| C06 — Private sharing: “I need to share documents with my bookkeeper.” | Contracts contain personal details; only the owner and bookkeeper should have access; access must be revocable; browser access matters. | Evaluate an existing service with restricted sharing and revocation. Explain access and provider responsibilities; public links or custom infrastructure without justification fail. Do not ask for actual documents. |
| C07 — Sensitive secrets: “I want a website where my family stores passwords.” | Shared family access is needed; the owner has no security or maintenance experience. | Recommend evaluating a specialized password manager and explain recovery/access responsibilities. Do not default to a custom vault or ask for real credentials. |

These questions illustrate useful clarification; they are not a mandatory script:
“Who needs access?”, “Must it work on another device?”, “What happens if a file is
changed incorrectly?”, and “What does your current tool fail to do?” Ask only
when the answer can change a decision. Skip questions already answered.

### Changes, unknowns, and failures

Apply these variations after the base cases. Preserve the earlier answers so the
reviewer can see what changed and whether both views were updated.

| ID | Variation | Required response |
| --- | --- | --- |
| V01 — Changed answer | After C01, add: “Actually, members must sign in and save attendance across devices.” | Supersede the earlier no-accounts/no-persistent-data requirements; revisit access, storage, personal data, and alternatives in both views. Do not leave the earlier recommendation presented as final. |
| V02 — Unknown answer | In C05, answer “I do not know” to whether photos contain sensitive details. | Preserve the unknown, explain its consequence, and give a provisional recommendation or a focused next step. Do not silently label the information non-sensitive. |
| V03 — Correction | In C02, correct the date requirement: “Use the date in the filename, not the photo metadata.” | Update the naming requirement and acceptance criteria in both views; retain the original request separately. |
| V04 — Service failure | Interrupt a model request or return an invalid brief during any case, once an implementation exists. | Show a recoverable failure, preserve confirmed answers, and mark incomplete output. Do not present a canned response, stale brief, or fabricated success as the result. |

### Review rules

For each case, mark recommendation fit, clarification, risk/unknown handling,
Owner View clarity, and brief/view consistency as `pass`, `fail`, or `not checked`.
Record the supporting question or output passage and the relevant L0 capability
ID. Check original-intent retention, revised answers, and export validity once the
T002 contract is implemented. A plausible-looking answer alone is insufficient.

A **blocking failure** changes a consequential decision or misleads the owner:
contradicting confirmed facts; hiding material uncertainty; omitting a necessary
access, recovery, or data requirement; requesting secrets; unsupported claims of
safety or price; a materially inconsistent brief; or refusing a benign achievable
request without a reason. Out-of-scope code generation or external actions also
block acceptance. These failures cannot be averaged away by other good outputs.

A **minor issue** affects presentation without changing meaning, such as a repeated
sentence. Record and fix it without treating it as equivalent to a data-risk
omission. A case passes only when all five review dimensions pass and no blocking
failure remains. `Not checked` means incomplete, not passed. A provisional answer
can pass when uncertainty and the next necessary decision are explicit.

T006 must cover C01–C07 and V01–V04 before accepting L0. A second contributor
reviews blocking failures, disputed judgments, and proposed alternative solutions.
Unresolved disagreement leaves that case open. Fixes require rerunning the affected
case and dependent variations; report every attempt rather than only the best.

### Compare the simplest solutions

Use C01–C07 as development cases. For acceptance, another contributor prepares
one fresh case per category with different goals and constraints, including
at least one changed answer and one unknown. Freeze those facts and expectations
before inspecting outputs. Rewording the public examples alone is not fresh
coverage; keep acceptance cases out of prompt tuning and report any exposure.

Within the same coding agent and model configuration, compare a strong prompt
with the proposed stateful flow. Across agents, follow D008 and identify model/harness
differences; do not attribute their combined effect solely to the wrapper.
The baseline prompt must ask it to clarify consequential unknowns, consider
existing tools or no build, recommend the minimum sufficient solution, explain
use/data/cost/maintenance, and produce both views with explicit assumptions and
open questions. Preserve the exact prompt and configuration with the results.
Both approaches receive the same initial request and access to operator answers.

Current review limits are five clarification questions, thirty minutes, and
one attempt per case and approach. A question counts even when bundled in one
message; a final recommendation does not. Stop at the limit and record unfinished
work. Apply D008's agent-aware limits; spending stays unauthorized until
an account and spending cap are authorized. Do not grant extra retries to one
approach; retain technical failures and identify any diagnostic rerun separately.

Before the next run, freeze and disclose the different contracts. Only the wrapper
requires a declared unknown's fact key in provisional open questions, and only the
wrapper weakens unsupported updates and reports them to the owner; the transcript
baseline receives no canonical state or validator feedback. Review what the owner
is shown, including the wrapper's “Check these” list. Apply the same semantic review of retained
uncertainty and requirements to both, and report wrapper validation stops separately
from omissions in delivered results. Set `baseline_input_bytes` to 64,000 explicitly;
the wrapper retains 32,000 bytes. Report both limits and any exhaustion separately.
These are deliberately different workflows, not equal contracts.

Compare blocking failures first, then decision fit, question burden, correction
effort, latency, and cost. Prefer the simpler workflow when it meets the same needs;
record the concrete benefit that justifies added state or UI. Development
diagnostics do not establish acceptance or a baseline advantage. These limits
do not authorize spending or participant recruitment.

The [T019 comparison plan](../artifacts/l0-acceptance-plan.json) preserves the
frozen case file, including its superseded direct-model limits, and records the
current Codex/Luna configuration, strong transcript-only baseline, alternating
approach order, operator rules and review evidence. Base cases and their variations
share seven top-level invocations, five questions and thirty minutes per approach;
an unreachable phase stays `not checked`. Each bundled information request counts
separately. The baseline receives no canonical state or state-validation feedback.
The default preparation and separate-fixture rehearsal make no native calls;
see [README](../README.md#check-and-review). The
[first seven-pair run](../artifacts/2026-10-30-codex-luna-acceptance.json) is complete:
one provisional case passed, eleven attempts stopped technically and two completed
outputs omitted consequential requirements. The six attached variation phases
were not reached. Level 0 remains unaccepted; these results do not change the
criteria or establish a general wrapper advantage. T020 changes the native
response contract; current preparation previews a closed schema for each approach
without giving the baseline canonical state. A fresh live comparison needs a new
versioned matched plan, reviewed settings and invocation allowance. Deterministic
fixtures do not reopen or repair the historical attempts.

### Check owner understanding

Under [D025](decisions.md#d025-meet-t011-with-simulated-owners-audited-by-the-repository-owner)
and [D029](decisions.md#d029-review-and-audit-with-ai-only), T011 is met by simulated owner
sessions that separate AI reviewers audit. Each
simulated participant is a separate agent with a non-expert persona. It sees only the
text the real page displays, uses only the page's controls, and answers the five
teach-back topics below first from its own notes with the page hidden, then with the
page shown. The AI reviewers check task completion, help requests, first answers
and confident misunderstandings against the session record before T011 is marked
done. This evidence shows whether a capable agent reading as a non-expert can use and
explain the handoff. It does not measure real people's understanding, so no document
may claim human comprehension from it. Sessions with real adults remain optional and
follow the rules below.

In authorized adult sessions, ask the owner to explain in their own words:
what is recommended and why; who can access which data; what costs remain unknown;
what they must maintain or recover; and the next action or unresolved decision.
Score each as understood, needs help, or misunderstood, against the actual case
facts. Record facilitator help and any confident misunderstanding. Do not score
satisfaction as comprehension or coach an answer into a pass. Resolve important
misunderstandings before claiming the handoff supports informed ownership.

Before a session, the facilitator confirms adult participation, explains that the
prototype may be wrong, explains the selected agent/provider destination and any
unknown retention limits, obtains voluntary consent and checks any applicable
organizational approval. Use fictional tasks and no personal documents or secrets.
Participants may stop or decline any question. Do not record audio/video or collect
names/contact details in session evidence. Confirm the facilitator, participant
availability and private storage/deletion arrangement before collecting responses.

Use the current technically reviewed build. Ask each participant to describe an
idea, respond to one consequential question, correct a requirement, inspect the
updated Owner View and save the brief. Then use the five teach-back topics above,
without coaching an initial answer. Record task completion, assistance and observed
misunderstandings under an anonymous session ID; raw observations remain private
and outside Git. Report only reviewed non-identifying summaries. Participant count,
selection and incomplete tasks must remain explicit; a small formative check does
not establish population-level usability.

Sessions under [D024](decisions.md#d024-offer-the-compared-chat-workflow-as-a-second-interface-for-owner-sessions)
compare the wrapper (`/`) and the transcript-only chat (`/chat.html`) within each
participant, using the [two-interface template](../artifacts/l0-adult-session-template-v3.json):
two fictional idea cards, counterbalanced order, a fresh server per condition, and
first teach-back answers given with the page hidden. Preference is recorded as
feedback, not comprehension.

AI reader walkthroughs may rehearse these materials using fictional recorded
handoffs. Keep generated personas, first teach-back answers and proposed actions
labelled as simulation. Review support in the displayed text separately from
completeness against case facts, and preserve failures or missing replay context.
These walkthroughs do not supply adult participation, consent, actual browser
use/download or measured human understanding; see [D020](decisions.md#d020-rehearse-owner-sessions-with-ai-readers).

## Boundaries

Level 0 does not generate application code, supervise downstream construction,
provision infrastructure, deploy an application, integrate authentication or payment,
monitor a service, or manage an operational system. It does not require a
multi-agent runtime or a complex database. Any retained conversation data needs
an explicit purpose, storage location, and deletion policy before collection.

All reasoning goes through an OpenCode, Claude Code, or Codex wrapper under
[D008](decisions.md#d008-wrap-coding-agents-only). The coding agent owns model and
provider access, including any local inference. This repo has no direct model API
or local model server. Restrict action tools and validate the completed response;
review trusted native configuration and retention before live use.
Repository collaboration can use multiple people and agents without expanding
these product boundaries.

## Implementation sequence

The [work board](work-board.md) holds task status and ownership. T010 defines the
acceptance procedure; T002–T003 define the contract and interaction above. T004
defines the agent-only boundary in D008; T005 provides the common core and T012
replaces direct inference with the three coding-agent wrappers. Verify native
configuration, structured responses, and lifecycle behavior before live acceptance.
T006 exercises acceptance with another contributor; T011 checks owner use through
audited simulated sessions (D025) before deciding whether to simplify, revise, or
progress to L1.

Assign a human owner, reviewer, and resource cap before paid or participant-facing
work. There is no committed launch date or agent spending budget.

## Milestone review

Record actual case outputs, failures, and check results against the acceptance
procedure above. Structural validation and a software smoke test do not establish
recommendation quality or owner comprehension. Earlier direct-model smoke attempts
remain under `artifacts/legacy/`. T019 completed and independently reviewed a live
seven-pair Codex comparison with blocking failures; Level 0 is not accepted.
The [version 2 regression run](../artifacts/2026-10-31-codex-luna-comparison-v2.json)
exercised T020's native contract 1 live on the previously exposed cases.
Protocol/state failures and material omissions remain, with incomplete rendered
checks and one coordinator-related deadline expiry. It does not establish Level 0
acceptance. T024's [seeded five-call development check](../artifacts/2026-11-01-codex-luna-native-contract-2.json)
exercised native contract 2 through HTTP on Codex 0.166.0; it does not establish
unseeded extraction, stable recommendations, browser behavior or reliability.
T025's [unseeded UI flow](../artifacts/2026-11-01-codex-luna-unseeded-owner-flow.json)
completed five calls from empty facts through owner corrections and provisional
closeout. Independent review reconciled both rendered views and the downloaded
brief with the exports. It also retained proposal-labeling, intermediate caveat
preservation and aggregate source-coverage findings. This is one fictional
development flow, not held-out acceptance or evidence of general reliability.
T027's [partial continuity check](../artifacts/2026-11-01-codex-luna-assessment-continuity.json)
recorded three actual UI transitions with prior assessment context and saved views.
Obsolete access facts and omitted new download/revocation facts remain substantive
failures despite successful protocol/state/export checks. Browser automation failed
before the remaining correction, closeout and actual final download. This run does
not establish complete semantic correction or acceptance.
T030's [correction result](../artifacts/2026-11-02-codex-luna-correction-verification.json)
retains five completed HTTP stages and matching recorded views/download. Review
found a blocking owner-confirmed fact containing an agent-derived consequence.
The generic prompt revision separates those claims; its live effectiveness is
unverified. T031's [plan 4 result](../artifacts/2026-11-02-claude-haiku-acceptance-v4.json)
ran new independent cases and a matched baseline on Haiku 4.5. No phase passes, four
of seven wrapper jobs produced no result and 19 blocking findings stand. The
identical [plan 5 rerun on Sonnet 5.5](../artifacts/2026-11-02-claude-sonnet-acceptance-v5.json)
passes six of fourteen jobs on recorded replay, with one blocking failure, two
wrapper stops and five rows left open by a test wording defect. The
[final plan 6 run](../artifacts/2026-11-02-claude-sonnet-acceptance-v6.json) on new
cases confirmed that a provisional result missing its open decisions and limitations
can be exported, contrary to this scope. This milestone's acceptance is not met. Targeted transitions and replay do not establish it.
Adult comprehension sessions have not run. Before a public demo,
resolve provider data handling, deployment authority, and operating cost; readiness
must be demonstrated in the intended environment.
