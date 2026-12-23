# Decision log

What was decided, when, by whom and why. New entries go at the end, before the open choices.

## In force today

| Subject | What applies | Decided in |
| --- | --- | --- |
| Purpose | A useful solution for general vibe coding. Reuse what exists; no research goal. | [D003](#d003-build-a-useful-solution-and-reuse-existing-ideas), [D004](#d004-support-general-vibe-coding) |
| Coding agents | The app wraps OpenCode, Claude Code or Codex. It never calls a model itself. | [D008](#d008-wrap-coding-agents-only), [D016](#d016-give-claude-more-structured-output-attempts-and-match-quotes-by-words) |
| The page | One chat that ends in a plan. The earlier wrapper with its own fact state is gone. | [D030](#d030-make-the-chat-the-level-0-product), [D032](#d032-keep-the-page-without-a-step-for-open-decisions) |
| Storage and limits | The idea stays in the browser. Only calls that really started count. | [D023](#d023-keep-the-session-in-the-browser-and-count-only-started-calls) |
| Review | AI agents review and audit. The owner decides on scope, risk, spending, live calls and publication. | [D029](#d029-review-and-audit-with-ai-only), [D025](#d025-meet-t011-with-simulated-owners-audited-by-the-repository-owner) |
| Levels | 0 to 5 are accepted with known limits. | [D031](#d031-accept-level-0-with-known-limits-and-start-level-1), [D033](#d033-accept-level-1-with-known-limits), [D034](#d034-accept-level-2-with-known-limits), [D035](#d035-accept-level-3-with-known-limits), [D036](#d036-approve-the-scope-of-level-4), [D037](#d037-accept-level-4-with-known-limits), [D038](#d038-approve-the-scope-of-level-5), [D039](#d039-accept-level-5-with-known-limits) |

The other entries are history: they explain the removed wrapper, its tests and the first weeks. Three choices are still [open](#open-choices).

## Add an entry

Do it when a choice changes scope, dependencies, data handling or how results are judged. Give it the next number, the date, a status (`proposed`,
`accepted` or `superseded`), who decided, the context, the choice and its consequences. An agent can propose; changes of scope, accepted risk
and outside authority need a person. Do not rewrite an accepted entry. Add a new one and link the two.

## D001: Start with Level 0

- Date: 2026-10-28
- Status: accepted; agent boundary defined by D008.
- Owner/source: repository owner's supplied [proposal](meta-vibe-coding-proposal.md),
  sections 20, 21, and 25 at initialization; retained in the revised
  [Level 0 section](meta-vibe-coding-proposal.md#level-0-intent-interpreter).
- Context: the long-term vision spans engineering, delivery, and operations, but
  the first prototype must test intent interpretation and engineering judgment.
- Decision: build the Intent Interpreter first. Initially exclude coding-agent
  integration, autonomous deployment, and a multi-agent product runtime. D008
  requires a coding-agent wrapper while keeping construction out of L0.
- Consequences: prioritize clarification, risk reasoning, minimum sufficient
  solutions, and consistent owner/developer views. Work by multiple contributors
  does not expand product scope.

## D002: Share one lightweight collaboration workflow

- Date: 2026-10-28
- Status: proposed; implemented for review in T001
- Owner: repository owner; proposed by the initializing Codex session.
- Context: multiple people and agents need shared state without duplicating
  instructions or depending on private chat history.
- Decision: use one work board for ownership and handoffs, this log for durable
  choices, CONTRIBUTING for workflow, and AGENTS.md for agent instructions.
  CLAUDE.md points to the shared rules. Use isolated worktrees for parallel edits
  when practical and coordinate shared files when isolation is unavailable.
- Consequences: no orchestration service, routine agent diaries, or duplicate
  tool-specific rule sets. Revisit tracking if task volume makes the board hard
  to use; record a migration rather than silently splitting sources of truth.

## D003: Build a useful solution and reuse existing ideas

- Date: 2026-10-28
- Status: accepted
- Owner/source: repository owner’s explicit direction during proposal revision.
- Decision: the final objective is a useful solution, not a paper. Reuse ideas,
  products, and components based on fit, maintenance, cost, and applicable rights.
- Consequences: retain Level 0 as the first milestone. Use comparisons and user
  checks to improve delivery; novelty, publication, and a new architecture are not
  success requirements. Revisit only if the owner adds a research deliverable.

## D004: Support general vibe coding

- Date: 2026-10-28
- Status: accepted; source: repository owner's explicit clarification during T010.
- Decision: Kanji is the motivating example, not the target product. Use varied
  software ideas for acceptance and remove the Kanji-specific demo requirement.
- Consequence: keep the L0 process general; examples must not hardcode its behavior.

## D005: Versioned JSON and one source for both views

- Date: 2026-10-28
- Status: proposed for review in T002–T003; owner: Codex for the requesting human.
- Choice: use the JSON contract in [Level 0](level-0.md#conversation-and-brief-contract)
  for state and brief export. Render both views from one validated revision.
- Reason: explicit types, source references, and revision checks support a portable
  handoff and prevent stale or contradictory views. Runtime tooling remains T004.
- Revisit before implementation if the selected approach cannot support the contract.

## D006: Small local web app with a local model

- Date: 2026-10-28; status: superseded by D007, then D008.
- Earlier choice: Python/FastAPI, strict Pydantic state, plain JavaScript, and
  direct Ollama inference. Installed model comparisons did not establish product
  quality. The UI/state work remains useful; the direct transport is removed.
- Earlier fictional runs remain in `artifacts/legacy/`. They are not current
  wrapper acceptance evidence. Detailed model-selection history is in Git.

## D007: Interchangeable inference and agent backends

- Date: 2026-10-28; status: superseded by D008.
- Earlier direction: support direct local inference, commercial APIs, and a coding
  agent. A subsequent Codex-first preference also belongs to this superseded plan.
- Retained: shared state, validation, explicit deadlines, visible failures, and
  separate structural/semantic checks. Remove direct transports, wrapper-owned
  API credentials/rates, model benchmarks, and the local evaluation runner.

## D008: Wrap coding agents only

- Date: 2026-10-28; status: accepted.
- Owner/source: repository owner's explicit major revision and clarification:
  support **OpenCode, Claude Code, and Codex**, rather than OpenCode alone.
- Decision: this product is a stewardship layer over a coding agent. It owns
  intent, questions, versioned state, validation, and synchronized views. The
  selected agent owns model execution, authentication, provider integration,
  and any local hosting. There is no direct local-inference or commercial API path.

Use one thin CLI wrapper per supported agent behind the same assessment contract.
The initial implementation shares process handling and validation rather than
building a model router, agent framework, or agent orchestration service. Select
one agent explicitly and never switch after failure. Model selectors, when given,
are forwarded to the agent; the app does not interpret them as provider endpoints.

At Level 0, pass only the owner-state snapshot in a fresh temporary working
directory. Request planning without construction, restrict action tools using the
agent's controls, and validate the completed response before adopting it. Hooks,
plugins, managed configuration, native transcripts, and provider retention remain
part of the trusted agent environment. CLI flags and mocked tests are not proof
of complete isolation. Review actual permissions and data destinations before
live/private use; construction and deployment remain later milestones.

OpenCode preserves native provider settings beneath a deny-all planning policy.
Claude safe/restricted mode preserves native authentication while excluding model
tools. Codex ignores user config/rules and disables command/extension features in a
read-only sandbox; it reuses authentication but currently supports its built-in
provider defaults or a forwarded model selector, not arbitrary saved provider
profiles. Use OpenCode for locally hosted or custom-provider configurations.

Interfaces checked on 2026-10-28: [OpenCode CLI](https://opencode.ai/v2/docs/cli/)
and [permissions](https://opencode.ai/v2/docs/permissions/),
[Claude CLI](https://code.claude.com/docs/en/cli-reference), and
[Codex automation](https://learn.chatgpt.com/docs/non-interactive-mode).
Installed help/version inspection covered OpenCode 2.0.12, Claude Code 2.1.312,
and Codex CLI 0.165.0. Live compatibility remains unverified.

Keep execution disabled until explicitly configured. Defaults remain 300 seconds
per request, 1,800 seconds per interaction, five questions, and seven top-level
agent invocations. The per-server invocation allowance survives new browser tabs
but resets on restart. These are not model-token or dollar limits; use native
agent/provider spending controls. Unknown internal calls, tokens, and cost stay
unknown. Record exact agent/model/configuration and limits for comparisons.

Compare the stewardship wrapper with a strong prompt through the **same coding
agent**, not a direct-model API. Preserve the frozen fictional cases and previous
failures. Before acceptance, establish a useful development response through a
real agent, then review fresh cases, corrections, unknowns, and failures. Adult
owner sessions still need separate authorization and data handling.

## D009: Bind clarification to facts and retain explicit uncertainty

> Superseded by D030: the wrapper this describes is no longer in the product.

- Date: 2026-10-30; status: accepted implementation choice, reviewed in T017.
- Owner: Codex for the repository owner’s requested next task; within Level 0.
- Context: development runs repeated explicit unknowns and returned a goal under
  a key the Owner View did not read.
- Choice: new questions identify a fact key; new results contain text/null `goal`.
  Runtime `owner_unknowns` stores a fact key, source turn and exact short quote.
  The button records uncertainty before inference; free-text declarations are
  proposed by the agent and checked against source text. Only a later substantive
  reply can resolve a retained declaration. Suppressed questions must remain in
  assessment open decisions; the app does not invent their blocking status.
- Limits: exact quotes prove presence, not meaning. Same-key suppression does not
  detect semantic aliases. Runtime defaults accept older state envelopes, while
  new agent results follow the tighter contract. Exported brief schema 1 is
  unchanged; this is not a migration of old grouped facts or saved clients.

## D010: Separate native responses from canonical state

> Superseded by D030: the wrapper this describes is no longer in the product.

- Date: 2026-10-30; status: accepted in T020; native encoding superseded by D011.
- Context: T019 exposed malformed JSON, dangling question targets, state-guard
  failures and omitted requirements. Keep that failed run and its inputs intact.
- Choice: native response contract 1 uses keyed fact arrays and an embedded
  question target, then converts to canonical state. Duplicate array keys and
  conflicting question targets fail; an identical target may also appear in facts.
  New or changed confirmed facts require exact owner quotes linked
  to every cited source. Unchanged facts and explanations need no invented fact.
  Canonical guards, owner-unknown evidence and exported brief schema 1 stay intact.

Codex supports a schema file through
[`--output-schema`](https://learn.chatgpt.com/docs/non-interactive-mode).
Write it privately within the request directory and also send its content in
stdin. Compile a closed schema with required fields and nullable alternatives,
following the documented [structured-output constraints](https://developers.openai.com/api/docs/guides/structured-outputs).
Local validation retains bounds and checks that the native subset cannot express.
OpenCode and Claude use the same stdin contract and local validation; this change
does not establish native constrained decoding for those agents. Invalid output
fails without JSON repair, fallback parsing, another agent or automatic retry.

Quotes establish source presence and linkage, not correct interpretation or
complete requirement extraction. Prompt guidance distinguishes independently
answerable properties and asks about copies, derivatives and unattended identities
when relevant; it does not relax confirmation, repeated-topic or unknown guards.
Fresh scripted consequence fixtures check preservation and export of supplied
content, not live agent discovery. At implementation, actual schema compatibility
and model-quality improvement were unverified live; T021–T022 record subsequent
development and exposed-case regression evidence on the work board.
Future preparation previews separate closed
schemas for wrapper and transcript-only baseline; another comparison requires a
new versioned matched plan and allowance rather than reusing T019's unused calls.

## D011: Return fact changes with attached evidence

> Superseded by D030: the wrapper this describes is no longer in the product.

- Date: 2026-11-01; status: accepted implementation choice, design reviewed in T023.
- Context: T022 rejected duplicated facts, inconsistent question copies and an
  explicit-unknown marker whose fact lacked its source. Repeated-topic failures
  also exposed the need to distinguish independently answerable properties.
- Choice: native contract 2 returns `fact_updates`, `remove_fact_keys`, `assessment`
  and a nullable question referencing a resulting fact key. Each update contains
  its key, value, status, reason, quoted `evidence` and an `owner_unknown` flag.
  Derive stable unique source IDs from that evidence. A new explicit unknown needs
  unknown/null and exactly one quote; derive its marker and citation together.

Carry untouched facts locally without asking the agent to reproduce them. Decode
into a separate candidate and apply adoption guards against the original state.
Reject duplicate/overlapping operations, removals of missing facts or missing question targets,
confirmed/retained-unknown deletions and more than 100 resulting facts. A false
unknown flag does not clear a retained marker; a later explicit declaration may
refresh it under the existing source-order guard. Confirmation, typed changes,
repeated-topic and unknown-resolution guards remain unchanged. Native contract 1
is rejected; canonical state and exported brief schema 1 are unchanged.

Carrying facts forward does not prove the agent noticed a correction: omitted
updates can preserve stale interpretations. Semantic aliases and incomplete
extraction still need review. Every clause of a confirmed value must be supported
by owner input; agent-derived consequences belong in advice or a separate assumed
fact. T030 found this boundary violated and prompted clearer guidance, not a new
semantic validator. Partial answers must settle their own properties and leave
genuinely different unresolved properties explicit. Do not rename a
topic to bypass an unknown or repeated-question guard. T023's deterministic checks
do not establish live reliability or repair T022's historical failures; another
live check needs a new reviewed plan and allowance. T024 and T025 record subsequent
seeded and unseeded checks; their scope and remaining semantic limits are on the
work board.

## D012: Retain one stale assessment for reconsideration

> Superseded by D030: the wrapper this describes is no longer in the product.

- Date: 2026-11-01; status: accepted implementation choice, design reviewed in T026.
- Context: T025 introduced an unlabeled approval policy, temporarily lost an
  existing-copy caveat and incompletely cited a revised aggregate goal. Preparing
  a request discarded the previous assessment, leaving earlier advice unavailable
  for comparison.
- Choice: pending runtime state carries one optional `previous_assessment`, never
  alongside a current assessment or from a future revision. Preserve it through
  failed requests and explicit retry, including a lost browser response; clear it
  on successful adoption. It is stale agent-written data, not owner evidence.
  Older states default to null; native contract 2 and exported brief 1 are unchanged.

Keep the existing input cap, including this context, and fail before CLI startup
when it is exceeded. Do not truncate context or automatically merge stale advice.
The prompt requires proposed policies to be labeled wherever used, still-relevant
consequences to remain in explanations and acceptance checks, and revised aggregate
facts to cite retained components as well as the correction. Latest owner sources
take priority over obsolete or erroneous agent advice. Existing source/confirmation
guards remain; keyword checks or unconditional source unions cannot establish
semantic correctness. Deterministic checks verify context handling and supplied
output only. Live improvement, complete source coverage and Level 0 acceptance
remain unestablished.

## D013: Ask only about unresolved properties

> Superseded by D030: the wrapper this describes is no longer in the product.

- Date: 2026-11-01; status: accepted implementation choice, design reviewed in T028.
- Context: T027 bound approval questions to a confirmed ability to request changes.
  An unknown-button answer could then replace that different known property.
  The same run retained an obsolete access fact and omitted new requirements.
- Choice: new proposed questions require an unknown or assumed target, checked
  before suppression or adoption. A genuine conflict must first make its same
  target unresolved using a later owner source under the existing guards.
  Preserve legacy state readability; reject unknown-button actions on settled
  targets in preparation and before browser optimistic edits. Disable that action
  for older mismatched questions and explain the correction/provisional route.

Keep native response 2 and brief 1. Refine the prompt to review affected current
facts, update superseded values at existing keys, and record independently
changeable requirements outside assessment prose. Do not automatically delete old
confirmed facts, force updates for no-change replies or use domain-specific text
matching to infer contradictions. Offline exposed-case checks verify the narrower
question rejection; scripted corrections verify supplied valid transitions. These
checks do not establish complete extraction, semantic consistency or live model
improvement. T027's raw failures remain unchanged.

## D014: Separate development HTTP checks from recorded-view review

- Date: 2026-11-01; status: accepted preparation choice, design reviewed in T029.
- Context: T027's browser failures interrupted a bounded model check and left its
  remaining stages unperformed.
- Choice: targeted development runs may use sequential production in-process
  ASGI/HTTP handlers with one coding agent. Inspect recorded results separately in
  a replay viewer with no agent or inference routes. Label its controller changes,
  rendered views and downloads as replay; original HTTP responses establish export
  gating. A viewer failure neither consumes nor restarts model calls.

This changes development procedure, not Level 0 acceptance or owner-comprehension
requirements. Freeze and review source, settings and limits before a later
authorized execution. Preparation, scripted rehearsal and replay alone establish
no model-quality result or actual live UI flow.

## D015: Name the agent in the plan and run acceptance through one harness

- Date: 2026-11-02; status: accepted; decision owner: repository owner.
- Context: T031's Codex run stopped at 15 of 98 calls on a shared usage limit. The
  owner then chose Claude Code with Haiku 4.5 for the test and agreed the harness
  should not depend on one agent. The T019, T022 and T031 harnesses were one-off
  `/tmp` scripts, and Codex assumptions ran through their schema, parsing, version
  and quota handling.
- Choice: acceptance runs use the tracked `scripts/acceptance_run.py`. A frozen plan
  names the agent, model, limits, cases and source. A small adapter holds what really
  differs: schema delivery, login check, how a native failure appears, and any
  inference-free quota read. Claude Code receives schemas through native
  `--json-schema`, with the same strict local validation; fenced text stays rejected.
  The package keeps no live execution mode. Operator and runner share files in the
  run directory, so no port or token is needed and actions stay as evidence.
- Consequences: all fourteen jobs rerun on Haiku 4.5 under plan 4 with the same
  cases. Codex plan 3 rows stay separate evidence and are never combined with them,
  because a comparison across agents would not be matched. A run can only start or
  resume against an approval of its exact plan, harness and journal hashes. Claude
  has no inference-free quota read, so a usage limit can still cost the job that hits
  it, and the quota is shared with the coordinating session. Comparing agents is not
  an aim of Level 0; this choice says nothing about which agent is better.

## D016: Give Claude more structured-output attempts and match quotes by words

- Date: 2026-11-02; status: accepted; decision owner: repository owner.
- Context: in the plan 5 Sonnet run, Claude Code gave up on two wrapper jobs after its
  default five structured-output attempts. Each time it had sent about 5 KB of JSON
  that did not parse. Three more calls succeeded only on the fifth attempt, while the
  smaller baseline reply never needed more than two. The plan 4 Haiku run also lost
  N04-wrapper because quote matching compared bytes, so a model that flattened an
  owner's line break was rejected.
- Choice: the product sets Claude Code's `MAX_STRUCTURED_OUTPUT_RETRIES` to 10 for
  every Claude call, wrapper and baseline alike. The setting is undocumented and read
  by the installed CLI. Evidence quotes match when the owner wrote the same words in
  the same order, ignoring differences in spacing and line breaks; different words
  still fail. The owner chose the retry setting over shrinking the reply contract.
- Consequences: a call can make more hidden attempts and use more quota. Sonnet's
  recorded attempts took about 16 seconds each, so ten fit the unchanged 300-second
  request limit; Haiku's slower first responses would not, so a slower model needs
  its own limit. The setting overrides any user value. This treats the symptom; the
  large reply contract remains and may be worth simplifying later. A future CLI could
  rename or drop the setting, which would quietly restore five attempts.

## D017: Require provisional results to carry what they leave open, and size the baseline separately

- Date: 2026-11-03; status: accepted; decision owner: repository owner.
- Context: plan 6 adjudication confirmed that a provisional result with no open
  questions, limitations or criteria could replace a fuller result and be exported,
  although Level 0 step 5 requires a provisional export to carry its unresolved
  questions. The operator also missed seven of eight required provisional closes at
  the question limit. And two transcript baselines stopped on the product's
  32,000-byte input budget, which a plain chat would not face, while the wrapper's
  compact state stayed under it.
- Choice: a provisional result must list open questions and limitations, with every
  detail the owner said they do not know kept open under its fact key; the prompt says
  so. Across 62 earlier provisional results, this rule rejects none of the sound ones
  and both empty ones. The harness forces the provisional close from the question limit
  onward on both approaches and records that it did. A plan may give the transcript
  baseline its own input limit; the owner chose 64,000 bytes, while the wrapper keeps
  the product's 32,000.
- Consequences: a refused result fails like other invalid output, keeping the owner's
  answers and the earlier result as outdated and unexportable. Nothing yet stops a
  well-formed but weaker result from replacing a fuller one. The input limits now
  differ by approach on purpose, so a later comparison must say so. Plans 4 to 6 keep
  their recorded shared limit.


## D018: Account explicitly for changed assessment items

- Date: 2026-11-03; status: superseded by [D022](#d022-weaken-and-report-instead-of-refusing); was accepted implementation design; separate Codex design review passed
  in T033 before implementation.
- Context: D017 rejects empty provisional results but permits silent loss of
  material content from nonempty replacements. Prose length and list size cannot
  distinguish a concise rewrite from a weaker recommendation.
- Choice: native contract 3 adds `assessment_changes`. Enumerate the
  previous assessment's risk reasons, hidden requirements, recommendation
  rationale/alternatives/owner responsibilities, criteria, open questions and
  limitations by field and zero-based index. Unchanged items can move within the
  same list without a change record. Every other prior item requires one explicit
  record mapping it to replacement items in the same list, or explaining removal.
  Records contain a nonblank reason and a basis: `reworded`, `owner_update` or
  `advice_withdrawn`. Rewording requires replacement items. Owner updates quote
  substantive owner input newer than the last adopted assessment; withdrawal
  explicitly identifies earlier agent advice as unsupported or superseded and
  does not turn it into owner evidence. Validate references, duplicate records,
  source presence and complete accounting before adoption, for every disposition.
- Limits: this detects unaccounted changes, not whether a claimed rewrite retains
  meaning or a withdrawal is justified. Human semantic review remains necessary.
  Do not auto-merge old advice, retry, or replace a failed result with stale output.
  Scalar summary, recommendation kind and risk level are outside this list guard.
  Enforcement belongs in adoption against the retained anchor; failed requests
  keep that anchor and its owner-evidence boundary. With no prior assessment,
  only an empty change list is valid. Extra bookkeeping adds response size and may
  cause more native structured-output attempts or stops; no live reliability
  improvement is established. Retain prior state compatibility and export
  schema 1. The baseline remains
  transcript-only and does not have this wrapper-only gate.
- Observed limit: the partial plan 7 run stopped four of its first five wrapper
  jobs on accounting, with trigger items largely retaining meaning under separate
  review. This is a protocol burden, not evidence those revisions lost material
  content. T033 records the failures; no relaxation or rerun changed that frozen
  run. Semantic weakening remains outside the structural guarantee.


## D019: Confirm the N06 hidden-need omission

- Date: 2026-11-04; status: accepted; decision owner: repository owner.
- Context: plan 6's N06 wrapper discussed private access to a daughter's dance-show
  videos but never asked whether other people appear or carried sharing permission
  as an open decision. Agent reviewers disagreed on applicability of undisclosed
  facts; the adjudicator requested human confirmation of this hidden-need omission.
- Choice: the repository owner answered “Confirm” after Codex recommended confirming
  the blocking omission and explained the evidence and limits. A conditional question
  or explicit open decision would address this consequential uncertainty without
  asserting that undisclosed people actually appear. The accepted rationale is the
  one presented by Codex; the owner's response did not supply a separate rationale.
- Consequences: confirm N06-wrapper's blocking risk/unknown-handling finding under
  L0-04/L0-05. Preserve original reviews and outputs; the
  [human review packet](../artifacts/l0-n06-human-review.json) records the ruling.
  This decision does not itself rule the invite-only recommendation unsafe, change
  other case verdicts, establish Level 0 acceptance, supply participant consent or
  approve T032 sign-off. Adult-session arrangements remain to be agreed.


## D020: Rehearse owner sessions with AI readers

- Date: 2026-11-04; status: accepted rehearsal choice; source: repository owner
  instructed “Use AI agents to mimic human” while choosing the T011 approach.
- Choice: use three separate AI reader contexts to walk through recorded fictional
  handoffs and give first teach-back answers before any corrective feedback. Label
  personas, intended actions and responses as generated simulation. Preserve source
  hashes, actual handoff content and failed states. An evidence reviewer compares
  responses with visible text and case facts separately.
- Limits: this is a rehearsal of materials and explanations. It supplies no actual
  adult participant, voluntary consent, browser interaction, comprehension estimate
  or owner sign-off. No product inference call or acceptance retry is needed to read
  the recorded outputs. T011 and T032 remain incomplete under the current scope.
  The human-session template stays unfilled. The owner selected simulation now;
  no change to the adult-evidence criterion is inferred from that selection.


## D021: Tolerate unambiguous continuity references and surface sharing authority

- Date: 2026-11-04; status: accounting superseded by [D022](#d022-weaken-and-report-instead-of-refusing); was implemented and separately reviewed under T035;
  366 Python tests and 14 UI checks pass. The 2026-11-05 browser check asked a
  sharing-permission question, then stopped on an unaccounted reason rewrite.
  A later prompt example has 52 focused checks. One fresh exposed browser run
  then accepted an unknown reply and completed correction, recovery and download,
  with one stale access question; it cannot isolate the example's effect. No
  general semantic improvement or reliable completion is established.
- Context: four v7 wrapper attempts stopped on accounting although trigger items
  largely preserved meaning. Two used `owner_responsibilities/0` instead of the
  full recommendation field. One included a redundant unchanged-item record;
  other genuine rewrites were still unaccounted. D019 confirmed an omitted
  consequential sharing-permission question.
- Choice: keep native contract 3, canonical state/brief 1 and complete
  accounting for changed tracked items. Normalize only the unambiguous shorthand
  list fields `rationale`, `alternatives` and `owner_responsibilities` to their
  `recommendation.` paths, plus outer spaces. Check previous/current references
  in their own snapshots. Reject duplicate prior references after normalization,
  unknown/out-of-range references, cross-list replacements and all unaccounted
  changed items. Permit optional records for unchanged prior items, while still
  validating their reason, replacement and owner-evidence rules. Ask the agent to
  copy still-relevant wording rather than rewrite it for style, append independent
  new items, and account for even a changed explanation/reason. Do not infer
  semantic equivalence from wording or guess a missing change record.
- Sharing guidance: before advising collection or sharing of content about people,
  consider who is represented and whether authority or permission remains unknown.
  Ask a consequential question or carry an explicit condition when relevant;
  record no undisclosed person or permission as an owner-confirmed fact. This is
  contextual risk clarification, not a universal consent question or legal ruling.
- Limits: alias tolerance and redundant-record handling reduce syntax friction,
  not semantic uncertainty. Missing accounting for a reason rewrite still stops
  adoption. Prompt guidance needs live verification; software tests cannot prove
  hidden-need discovery. Preserve all frozen v7 outputs and finish its unstarted
  jobs before changing runtime source.
- Follow-up on 2026-11-05: after preserving the closed two-call browser failure,
  add a context-neutral unknown-reply example. Copy the still-relevant prior
  open-question object exactly, put independent status advice in a new limitation,
  or account explicitly for a rewritten reason with `reworded` and no evidence.
  A bare unknown is not substantive owner evidence or resolution. The accounting
  guard is unchanged. This is a prompt hypothesis requiring a new bounded check;
  the failed attempt is not retried or reclassified.

## D022: Weaken and report instead of refusing

> Superseded by D030: the wrapper this describes is no longer in the product.

- Date: 2026-11-14; status: accepted; decision owner: repository owner, who asked for
  the 2026-11-14 review's proposals to be implemented. Supersedes D018 and D021's
  accounting, and the refusals in D009, D011 and D013; their state rules stay.
- Context: in plan 7 six of seven wrapper jobs stopped on change accounting while
  review found the meaning mostly kept, and the transcript baseline delivered six of
  seven. S01 lost two of five tasks the same way. The guards could not check meaning,
  so they refused sound results and still let semantic omissions through. Prompt and
  schema used 16,784 of 32,000 input bytes.
- Choice: native contract 4 returns fact updates, removals, the assessment and one
  question. It has no `assessment_changes` and no `owner_unknown` flag. A quote on an
  unknown fact records the owner's declaration only when it says they do not know
  (English phrases only); other quotes are context. The wrapper compares the new
  advice with the previous result by exact text, including risk level and
  recommendation kind, and shows the owner what was removed and added. Adoption
  refuses only what would break the state: a wrong revision, no usable goal, a
  dropped confirmed fact or declared unknown, a ready result with a question, a
  malformed native response, and the D017 provisional rule. Otherwise it weakens and
  reports: a confirmed update without matching quotes becomes an assumption; after
  the first result, a new key confirmed without the owner's latest substantive reply
  becomes an assumption, so renaming a key cannot confirm old text; an unsupported
  change to a confirmed fact, an unsupported confirmation and an unsupported
  resolution of a declared unknown keep the earlier record; a question about a
  settled, answered, declared-unknown or over-limit topic is left out and, if the
  agent did not list it, added to the open decisions; a protected removal is
  ignored. The reports live in runtime `review`, which is neither exported nor sent
  to the agent. State and brief stay schema 1.
- The prompt is rewritten around stewardship behavior and a short format section.
  Examples taken from development and acceptance cases are removed.
- Consequences: no confirmed fact exists without owner sources, as before. A weakened
  result can now pair kept facts with advice written for the rejected update; the
  owner is told which facts were kept, and nothing reconciles the prose. The advice
  comparison shows change, not loss of meaning. All of this is checked with doubles
  only. Plans 1–7 cannot run on this source, and their cases are exposed. A new
  matched comparison on new cases decides whether the wrapper is kept; see the work
  board.

## D023: Keep the session in the browser and count only started calls

- Date: 2026-11-14; status: accepted; decision owner: repository owner, as for D022.
- Context: S01's participant read two failures as the agent still running, could not
  see the submitted correction, and printed the page when export was disabled. A
  reload lost the session. A refusal that started no agent still used one of the
  idea's seven assessments, and one number on the page mixed two limits.
- Choice: the page saves the current idea's state in the browser's local storage and
  restores it on load; “New idea” deletes it. Nothing is stored on the server, and
  the page works when storage is unavailable. The browser sends the owner's input and
  the unchanged state, and the server alone applies transitions; a lost request is
  resent with the same input. An idea is charged an assessment only when an agent
  process was started. The page shows the idea's assessments and the server's
  remaining calls separately. Each failure carries what the owner can do next, and
  Retry is hidden when it cannot help.
- Consequences: the idea, replies and results stay on the owner's device until “New
  idea” or the browser's own clearing, on a shared computer too; the page says so.
  This is still fictional-input prototype use. State remains client-held, so the
  per-idea limit guides an honest page and is not an enforcement boundary; the server
  allowance is the enforced one. Review follow-up: the idea is charged only after the
  process was spawned; input the server rejects returns a failure with no Retry; the
  page refuses a new submission while an earlier one is kept, and a late export
  cannot enable Download for an outdated result.

## D024: Offer the compared chat workflow as a second interface for owner sessions

- Date: 2026-11-17; status: accepted for T011 preparation; decision owner: repository
  owner, who asked to continue with T011 after the plan 8 analysis recommended testing
  both interfaces with people before rewriting anything.
- Context: plan 8 found no blocking failure on either side. The wrapper was more
  specific about unknowns and hidden needs; the transcript-only chat was about three
  times cheaper and faster. Neither owner comprehension has been measured, and that
  is the open question the proposal's decision rule needs.
- Choice: the app serves the wrapper at `/` and the transcript-only chat at
  `/chat.html`, both through the same selected agent. The chat sends its prompt
  byte-for-byte as compared in plans 7 and 8, the owner/assistant transcript and the
  remaining limits, never canonical state, with the 64,000-byte input budget it was
  compared with. It shares the thin shell: saved session, a plain "I don't know"
  answer, a provisional request, labelled counters, failure feedback with Retry, and
  export only of the current reply. Its brief is the structured reply plus the
  owner's messages (`chat-brief-1`), not the wrapper's schema 1 brief. The wrapper's
  advice comparison is folded behind a count, because plan 8 found it unreadable.
- Consequences: the two interfaces can be compared by the same participants under
  the [two-interface template](../artifacts/l0-adult-session-template-v2.json). The
  chat page is a comparison condition, not a product decision; T032 still decides
  which workflow Level 0 keeps. Doubles and two live calls on 2026-11-17 check the
  plumbing only.

## D025: Meet T011 with simulated owners audited by the repository owner

- Date: 2026-11-17; status: accepted, with the owner audit superseded by
  [D029](#d029-review-and-audit-with-ai-only); decision owner: repository owner, who has no
  participants to recruit and decided that "T011 does not need real people, because
  current agents are capable enough to act and decide", with the owner auditing the
  results. This changes the Level 0 acceptance criterion; it supersedes the adult-session
  requirement in D020's limits and in Level 0's owner-understanding section.
- Choice: run the two-interface sessions of D024 with simulated participants.
  `scripts/simulate_sessions.py` gives each participant a separate restricted Claude Code
  process (no tools, no saved session) with a generated non-expert persona and an idea
  card. The real page controllers run under `scripts/page_driver.cjs`; the participant
  sees only their displayed text and can use only the controls on the page, and the
  product runs with the selected agent in a fresh app per condition. Teach-back is asked
  first from the participant's own notes, then with the final page. The repository owner
  audits the record; T011 is done when that audit is recorded.
- Consequences: Level 0 no longer needs participant recruitment, consent or private
  session storage. The evidence shows how an agent reading as a non-expert uses and
  explains the pages, not how people do: an agent reads every line, remembers precisely,
  and shares training with the agent that wrote the advice. Documents must therefore
  call these results simulated and must not claim human comprehension. Simulated
  participants use the owner's account quota alongside the product's calls.

## D026: Mark an incomplete provisional result as not ready to save instead of refusing it

> Superseded by D030: the wrapper this describes is no longer in the product.

- Date: 2026-11-22; status: implemented at the repository owner's request to fix the
  failure below; the specific rule awaits the owner's review. Amends D022's refusal list;
  D017's state rule is unchanged.
- Context: in the 2026-11-19 simulated run, a wrapper answer call failed with
  `invalid_output` because the agent called its result provisional but omitted open
  questions or limitations ("Provisional results require open questions and limitations").
  The owner saw a stopped step although the result was otherwise usable, and the run-1
  wrapper failures may have had the same cause.
- Choice: adoption keeps such a result and changes its disposition to `needs_answer`,
  telling the owner in `review` which part the agent did not list. The advice is shown,
  Download stays off, and Show a provisional result can ask again. A provisional result
  without open questions and limitations is still never a valid state, so no saved brief
  lacks them.
- Consequences: one more refusal becomes a weakening. A provisional request can now end in
  a result that cannot be saved; the owner then sees why and can request it again, at the
  cost of another call. Checked with doubles only.

## D027: Keep each detail the owner does not know open in the wrapper itself

> Superseded by D030: the wrapper this describes is no longer in the product.

- Date: 2026-11-22; status: accepted; decision owner: repository owner, who chose this
  option on 2026-11-22. Amends D022's refusal list; D017's state rule is unchanged.
- Context: the prompt asks the agent to list every detail the owner said they do not know
  as an open question, but in the 2026-11-22 simulated run it did not. A provisional result
  that lists other open questions but omits the owner's unknown was refused, so the step
  stopped although the wrapper already holds that detail's key and the owner's own words.
- Choice: adoption adds each missing owner unknown to the open decisions, non-blocking,
  worded as the question the owner answered followed by their quote (or the detail's key
  when no question was asked, since "I don't know." alone does not say what is unknown),
  and tells the owner in `review`. Nothing in the added question comes from the agent. A provisional result that
  still has no limitations stays not ready to save under D026.
- Consequences: one more refusal becomes a weakening, as D022 already does for an unlisted
  question. The chat has no such state, so the two interfaces differ here by design (D024).
  Checked with doubles only.

## D028: Open a conflict when the agent changes a confirmed fact without citing the new reply

> Superseded by D030: the wrapper this describes is no longer in the product.

- Date: 2026-11-23; status: accepted; decision owner: repository owner, who chose this
  option on 2026-11-23. Extends D022's weakening; its state rules are unchanged.
- Context: in the 2026-11-22 v3 simulated run (P3 wrapper, card C) the owner corrected
  who may read the list, and the agent changed `audience.readers` without citing that
  reply. D022 kept the earlier confirmed "anyone online", so the brief carried two
  contradictory confirmed facts, and the notice said the owner had not replied although
  they had. Seen once in five simulated runs.
- Choice: the wrapper still keeps the owner's confirmed fact. When the owner did give a new
  substantive reply that the agent did not cite, it also adds a non-blocking open question
  naming both values, the agent's labelled as the agent's proposal, unless the agent already
  lists that topic, and reports it in `review`. The kept-record notice now names its cause:
  no reply since, the latest reply already confirmed the fact, or the agent did not link
  its change to the latest reply.
- Consequences: no owner confirmation is weakened and no agent reading becomes a
  confirmation; the contradiction reaches the brief as an open decision instead of two
  settled facts. The owner still has to resolve it with a correction. Checked with doubles
  only.

## D029: Review and audit with AI only

- Date: 2026-12-22; status: accepted; decision owner: repository owner, who asked for
  review to be done entirely by AI. Supersedes the owner audit in D025; its other rules stay.
- Context: T011 has waited since 2026-11-23 for the owner to audit the v3 simulated run, and
  T037, T038, D026 and plan 8's disputed ratings also wait for review. Two AI audits of the
  v3 run already exist, but D025 did not let them close the task.
- Choice: AI reviewers do every review and audit, including T011's. Each works in a separate
  context, did not write or operate what it reviews, and cites the passage behind each rating.
  Ratings that decide a milestone get two reviewers, one of them from a different model family
  than the product where such an agent is available. A disagreement is recorded and the less
  favorable rating stands. The existing v3 audits count as evidence, not as the closing review,
  because both reviewers share the product's model family.
- Consequences: no task waits for a human reviewer. Shared blind spots between models remain
  possible, so documents must call these AI reviews and must still not claim human
  comprehension. This covers review only: the owner still decides scope, accepted risk,
  spending, live-call allowances and publication, as AGENTS.md requires.

## D030: Make the chat the Level 0 product

- Date: 2026-12-22; status: accepted by the repository owner on 2026-12-22. Recommended by the rule
  fixed for T041 before the T040 results existed.
- Context: the wrapper has to earn its extra state, cost and code. It has not. Reviewers of plan 8
  found no clear difference, the T040 handoff test found no advantage for its briefs, and its rule
  that only the owner's words confirm a fact has reproducible holes (T043). In plan 8 the chat used
  25 calls, 788 s and $1.37 against 33 calls, 1,943 s and $4.11.
- Choice: serve the transcript-only chat at `/` and remove the wrapper page, its adoption rules and
  its native contract from the product. Git history and the recorded evidence keep them. Before
  Level 0 is accepted, the chat brief must separate what the owner confirmed, with their words, from
  assumptions and open questions, as L0-02 and L0-08 require.
- Consequences: T043 is dropped. D009 to D013, D022, D026 to D028 and schema 1 no longer describe
  the product, and Level 0 scope needs the matching edits. The chat has no program check that a fact
  is really the owner's; the new brief field can check that quotes exist, not that they support the
  claim. The evidence shows no difference rather than chat superiority, so a later test that shows a
  concrete wrapper benefit would be a reason to revisit this.
- As built (T042): the check matches whole words of one owner message, and `chat-brief-2` also gives
  the question shown with each owner message. The comparison harness (`evaluation.py`,
  `acceptance_run.py`, `acceptance_view.py`) went with the wrapper because it ran nothing else. The
  prompt gained the rules for `confirmed` and “Proposed:”, so it is no longer the one compared in
  plans 7 and 8.

## D031: Accept Level 0 with known limits and start Level 1

- Date: 2026-12-23; status: accepted; decision owner: repository owner.
- Context: all acceptance cases with a simulated operator pass with both AI reviewers (T046). The
  condition set for T047, that neither reviewer finds a blocking defect in the code, was not met:
  Codex found one or two in each of three checks. All need the app to be updated while a page or idea of
  an earlier, unreleased development version is still in the browser. They are fixed, but only the author
  of the fixes has checked the last ones. The owner knew this when deciding.
- Choice: accept Level 0 without a fourth check, and approve the
  [Level 1 scope](meta-vibe-coding-proposal.md#level-1-a-brief-that-a-coding-agent-can-build-from): the
  saved brief lets a coding agent start without inventing a decision that matters to the owner. The first
  step is the T048 measurement, one run of at most 12 calls.
- Consequences: Level 0 behavior in [Level 0](level-0.md) stays required while Level 1 is built. The
  accepted limits are the reviewers' disagreement on owner understanding (T046), no evidence from real
  people, and Ctrl+C on a real server not tried. This approves no push, release, deployment or further
  live calls.

## D032: Keep the page without a step for open decisions

- Date: 2026-12-23; status: accepted by a rule fixed before the results, in a comparison that the repository
  owner authorized.
- Context: T048 pointed, just at its threshold, to a step in which the owner answers the open decisions of a
  result. T049 built it, and T050 compared briefs from before and after it on four new ideas.
- Choice: take the step out. Each reviewer saw one idea of four improve, and Codex saw one get worse. The rule
  asked for at least two more better than worse from one reviewer. Instead, the page gives the owner the words
  for handing the brief to a coding agent, which tell the agent to ask about what is still open.
- Consequences: the page, the reply and the brief stay as they were at Level 0. The step's code is in Git history at
  `4043bca`. Four ideas cannot show a small benefit, so evidence from real use would be a reason to revisit this.

## D033: Accept Level 1 with known limits

- Date: 2026-12-23; status: accepted; decision owner: repository owner.
- Context: two coding agents built working tools from saved briefs (T054). Without the brief they did so too, but one tool lacked
  a limit on access that the brief had stated, and one plan was right only after the owner objected (T055).
- Choice: accept Level 1 and write a plan for
  [Level 2](meta-vibe-coding-proposal.md#level-2-check-and-correct-what-the-agent-built). The owner approved its scope and its first run
  (T056, at most 12 calls) later that day.
- Consequences: Level 0 and Level 1 behavior stays required. The accepted limits: every owner was simulated, and in T054 and T055
  played by the coordinator; only two ideas were built, with one agent each; the tools ran on one Mac, not on a phone or online; the
  corrected handover words were not reviewed again or given to a live agent. This approves no push, release,
  deployment or further live calls.

## D034: Accept Level 2 with known limits

- Date: 2026-12-23; status: accepted; decision owner: repository owner.
- Context: a fresh agent found most defects in finished tools (T056). The whole loop of building, checking, correcting, checking again and going
  back met its four conditions on two new ideas (T058).
- Choice: accept Level 2 and write a plan for
  [Level 3](meta-vibe-coding-proposal.md#level-3-put-the-tool-where-it-is-used). The owner approved its scope and its first
  run (T059, at most 14 calls) later that day.
- Consequences: the behavior of Levels 0 to 2 stays required. The accepted limits: two ideas and one run each, with the coordinator as owner and
  judge; the first condition was met only because two interrupted checks were run again; agents could mostly not open a real browser, so the owner has
  to try how things look; no tablet or phone was tried; the fixes to the checking words and the page after the T057 review were not reviewed
  again. The mild defect that T058 left in the card game concerns only that example. This approves no push, release, deployment, spending or
  further live calls.

## D035: Accept Level 3 with known limits

- Date: 2026-12-23; status: accepted; decision owner: repository owner.
- Context: agents left out important points when a tool should reach its users (T059). With the words for it (T060), two agents brought two tools to a
  stand-in host, corrected them, went back and took them down (T061). The card game was then on a real host for a short time (T062).
- Choice: accept Level 3. Merge the branch and clean up, then write a plan for Level 4.
- Consequences: the behavior of Levels 0 to 3 stays required. The accepted limits: nobody opened the game from another network; a limit on access was
  only tried on the stand-in host; the owner needed help to find the upload; one conversation per tool, judged by the coordinator, who also played the
  owner in the rehearsal; the last change to the words, where the copy belongs, was not tried. The page keeps advising against tools with other people's
  personal data. The scope of Level 4 needs its own yes. This approves no release, deployment, spending or further live calls.

## D036: Approve the scope of Level 4

- Date: 2026-12-23; status: accepted; decision owner: repository owner.
- Context: Levels 0 to 3 end when a tool is in use. Nobody has tried yet whether an agent that has never seen the tool can look after it later.
- Choice: approve the [Level 4 scope](meta-vibe-coding-proposal.md#level-4-look-after-the-tool-over-time) and its first step, the T063 measurement, with at most
  14 agent calls. The same request asks for documents and guides that are easier to read and up to date (T064).
- Consequences: words are added to the page only where the measurement shows a gap. This approves no push, release, deployment, spending beyond those
  calls, or live calls for later steps.

## D037: Accept Level 4 with known limits

- Date: 2026-12-23; status: accepted; decision owner: repository owner.
- Context: fresh agents repaired older tools but did not wait for a yes and left no record (T063). With the words for it (T065), six rehearsed conversations changed
  nothing before the yes and lost nothing that was entered (T066).
- Choice: accept Level 4. Merge the branch into `main` and push `main` to the public repository.
- Consequences: the behavior of Levels 0 to 4 stays required. The accepted limits: one conversation for each case, with made-up data and the coordinator as owner; the new
  computer was another folder on the same Mac; no tool was opened in a real browser; the last change to the words was tried with one agent. The rule of the plan
  is fulfilled only by a judgement of the coordinator about one rating of the way back; the stricter reading gives four of six where five were needed. This approves
  no release, deployment, spending or further live calls. A plan for Level 5 needs its own yes.

## D038: Approve the scope of Level 5

- Date: 2026-12-23; status: accepted; decision owner: repository owner.
- Context: some work on a finished tool comes back every week. Agents waited for a yes when they were told to (T066), but in a run on its own nobody is there to say it.
- Choice: approve the [Level 5 scope](meta-vibe-coding-proposal.md#level-5-hand-over-a-few-tasks) and its first step, the T068 measurement, with at most 16 agent calls. The
  owner chose this over first watching a real person use the page.
- Consequences: how well people manage the earlier levels alone stays unknown. Words are added only where the measurement shows a gap. This approves no push, timetable on a
  real computer, release, deployment, spending beyond those calls, or live calls for later steps.

## D039: Accept Level 5 with known limits

- Date: 2026-12-23; status: accepted; decision owner: repository owner.
- Context: two rehearsals of the words for handing over a task did not fulfil their frozen rules (T070, T071). In all eight conversations the agent agreed first and nothing that was
  entered was lost, but switching off, taking back a run and the record had faults. The words were changed after each, and one fresh agent then met the four conditions set for the last
  change (T072).
- Choice: accept Level 5. Merge the branch into `main` and push `main` to the public repository.
- Consequences: the behavior of Levels 0 to 5 stays required. The accepted limits: no full rehearsal has fulfilled its rule; the last change was tried by one agent with one task, judged
  only by the coordinator who wrote the words; the record of that program gave one wrong number, so "true for every run" is not fully met; everything used made-up data on one Mac, without
  a real timetable, sleep or a second computer. How well people manage the page alone stays unknown. This approves no release, deployment, spending, timetable on a real computer or
  further live calls.

## Open choices

| Choice | Resolve in | Needed before |
| --- | --- | --- |
| Whether and how to test with real people: tasks, consent and data handling | Repository owner | Claims about what non-experts understand or manage alone |
| Protection of real user input beyond one computer | Repository owner | Offering this page itself to others |
| License and terms for external contribution or reuse | Repository owner | An intended external distribution or contribution arrangement |
