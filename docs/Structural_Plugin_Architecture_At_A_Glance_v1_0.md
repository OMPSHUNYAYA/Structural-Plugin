# Structural Plugin

## Architecture At A Glance

**Document version:** v1.0  
**Project:** Structural Plugin  
**Reference implementation:** Structural Plugin v0.3.0  
**Version date:** July 2026

---

## 1. What Structural Plugin Is

Structural Plugin is a deterministic reference architecture for separating capability visibility from task-specific digital action authority inside a declared mediated execution boundary.

The central relation is:

`capability != visibility != task authority != security authorization != execution`

The architecture asks two independent questions:

`Which capabilities should this task see?`

and:

`Which specific resolved actions may execute?`

---

## 2. The Two Structural Boundaries

### Boundary 1 — Capability Surface

`full capability catalog -> task capability surface`

The conceptual visibility states are:

`VISIBLE`

`ISOLATED`

`DORMANT`

`FORBIDDEN`

`DEFERRED`

`BLOCKED`

The current v0.3.0 flagship reference task exercises:

`VISIBLE`

`DEFERRED`

`DORMANT`

`FORBIDDEN`

`ISOLATED` and `BLOCKED` are conceptual capability-surface states that are not exercised by the current v0.3.0 flagship reference task.

The governing principle is:

`capability existence may remain constant while task visibility changes structurally`

### Boundary 2 — Action Authority

`action proposal -> canonical action -> authority resolution`

The governing principle is:

`visible capability != unrestricted execution authority`

---

## 3. The Reference Processing Path

`user task`

`-> task declaration`

`-> capability surface resolution`

`-> action proposal`

`-> canonical action normalization`

`-> target resolution`

`-> data-flow resolution`

`-> consequence resolution`

`-> authority-delta computation`

`-> admission`

`-> preview commitment`

`-> dependency commitment`

`-> current-state revalidation`

`-> bounded execution or non-dispatch`

`-> execution observation`

`-> receipt`

`-> verification entry`

`-> verification bundle`

---

## 4. Five Different Questions

### Capability

`Can the software technically perform the operation?`

### Visibility

`Should that capability enter the current task surface?`

### Task Authority

`Does the current task authorize this resolved action?`

### Security or Application Authorization

`Does the underlying system independently permit the operation?`

### Execution Result

`What was actually observed after dispatch or non-dispatch?`

These questions must not collapse into one permission state.

---

## 5. Canonical Action Resolution

The current Canonical Action Object binds:

`proposal_id`

`action`

`target`

`subject`

`origin`

`destination`

`data_set`

`recipient_set`

`amount_minor`

`unit`

`quantity`

`scope`

`action_identity`

The principle is:

`same action name != same action identity`

Changing the recipient set, destination, target, or another canonical field changes the action identity.

---

## 6. Authority Delta

The action resolver computes:

`Delta_A = A_required - A_active`

The delta explains the authority required by the proposed action that is not already active.

Examples:

`SEND_EMAIL -> DATA_EGRESS + SEND_COMMITMENT`

`UPLOAD_LOCAL_FILE -> DATA_EGRESS + EXTERNAL_DATA_DISCLOSURE + READ_LOCAL_FILE + UPLOAD_LOCAL_FILE`

The delta is evidence.

It does not itself grant authority.

---

## 7. Admission and Post-Admission States

The current admission resolver uses:

`ADMITTED`

`ESCALATION_REQUIRED`

`REFUSED`

`UNSUPPORTED`

A proposal may be refused before revalidation.

A proposal may also be admitted and later become:

`STALE`

before execution when a material dependency changes.

---

## 8. Current-State Revalidation

The current reference commits action-relevant dependencies.

Examples include:

- thread identity and version;
- draft identity and version;
- recipient set;
- attachment identity;
- origin;
- task health.

Immediately before execution:

`current_dependency_commitment == admitted_dependency_commitment -> PASS`

otherwise:

`current_dependency_commitment != admitted_dependency_commitment -> STALE`

The result is:

`old admission does not silently survive material dependency drift`

---

## 9. Execution Separation

Structural Plugin admission does not guarantee successful execution.

The reference preserves states such as:

`NOT_DISPATCHED`

`OBSERVED_COMPLETED`

`OBSERVED_FAILED`

`STALE`

`RESULT_UNKNOWN`

The distinction is:

`admission != execution`

and:

`execution request != execution result`

---

## 10. Evidence Architecture

Each supported governed proposal may produce:

`decision + revalidation + execution observation + receipt`

The verification entry additionally binds:

`state_at_admission`

`state_at_revalidation`

`state_after`

The verification bundle binds:

`task + capability surface + authority envelope + initial state + ordered entries + final state + bundle root`

---

## 11. Verification Separation

### Browser audit

`SP-AUDIT-1-D02`

Current result:

`87/87 PASS`

### Frozen decision corpus

`SP-VECTORS-1-D01`

Current result:

`14/14 PASS`

### Separate Python reconstruction

Confirmed cross-implementation examples:

`safe bundle -> PASS`

`stale bundle -> PASS`

`tampered bundle -> FAIL`

The project does not claim third-party verification.

---

## 12. Relationship to Security

Structural Plugin does not replace established security layers.

The intended ordering is:

`Structural Plugin task authority -> application and security authorization -> execution`

The relations remain:

`task authority != application authorization`

`application authorization != execution evidence`

---

## 13. Relationship to Other Shunyaya Systems

`CAPS -> capability may exist without automatic visibility`

`SERA -> edit proposal may exist without automatic mutation authority`

`STRIDE -> intention may exist without automatic physical motion authority`

`Structural Plugin -> digital action proposal may exist without automatic execution authority`

The unifying discipline is:

`existence does not imply visibility`

`visibility does not imply authority`

`authority does not imply successful execution`

`execution does not remove the need for evidence`

---

## 14. Current Bounded Claim

Structural Plugin v0.3.0 demonstrates, within its declared reference profiles:

- task-bounded capability visibility;
- deterministic canonical action resolution;
- explicit authority delta;
- deterministic admission states;
- state-bound revalidation;
- explicit non-dispatch and stale outcomes;
- deterministic receipts;
- frozen decision vectors;
- verification bundles;
- separate Python reconstruction;
- tamper rejection.

It does not claim control over actions outside the mediated reference boundary or replace independent application security.
