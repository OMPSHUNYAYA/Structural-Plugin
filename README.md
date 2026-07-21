# 🧩 **Structural Plugin**

## **Structural Capability Visibility and Bounded Digital Action Authority**

### **Keep Software Capable. Expose Only What the Task Needs. Admit Only What the Task Authorizes.**

![Structural Plugin](https://img.shields.io/badge/Structural%20Plugin-Bounded%20Digital%20Action%20Authority-black)
![Version](https://img.shields.io/badge/Reference%20Demo-v0.3.0-blue)
![Audit](https://img.shields.io/badge/Browser%20Audit-87%2F87%20PASS-green)
![Vectors](https://img.shields.io/badge/Frozen%20Vectors-14%2F14%20PASS-green)
![Verifier](https://img.shields.io/badge/Separate%20Python%20Verifier-PASS-green)
![Operation](https://img.shields.io/badge/Operation-Local%20Browser%20%2B%20Python-orange)
![Deterministic](https://img.shields.io/badge/Core%20Model-Deterministic-purple)
![Shunyaya](https://img.shields.io/badge/Part%20of-Shunyaya%20Framework-gold)

![Structural Plugin Verification](https://github.com/OMPSHUNYAYA/Structural-Plugin/actions/workflows/structural-plugin-verify.yml/badge.svg)

🌐 [Launch Structural Plugin Interactive Demo](https://ompshunyaya.github.io/Structural-Plugin/demo/Structural_Plugin_Reference_Demo_v0_3_0.html)

---

# **Capability may exist. Visibility is bounded. Action requires authority. Evidence remains verifiable.**

Structural Plugin is a deterministic reference architecture for separating capability visibility from task-specific digital action authority inside a declared mediated execution boundary.

Its central separation is:

`capability != visibility != task authority != security authorization != execution`

A system may be technically capable of sending, deleting, uploading, purchasing, transferring, sharing, or changing settings.

That capability does not automatically mean:

- the current task should see the capability;
- the current task authorizes a specific use of it;
- the underlying application or security system will permit it;
- the requested operation will complete successfully.

Structural Plugin inserts two explicit structural boundaries:

`full capability catalog -> task capability surface`

and:

`action proposal -> resolved action -> task authority admission`

The current reference path is:

`full capability catalog -> task capability surface -> action proposal -> canonical action -> resolve context -> authority decision -> current-state revalidation -> execute or withhold -> execution observation -> receipt -> verification bundle`

The public principle is:

**Intelligence may propose. Structure resolves. Authority permits. Security independently protects. Evidence records what happened.**

---

# 🏗️ **Structural Plugin Architecture at a Glance**

[![Structural Plugin Architecture — Bounded Digital Action Authority](docs/Structural-Plugin-Architecture-Diagram.png)](docs/Structural-Plugin-Architecture-Diagram.png)

A visual overview of the Structural Plugin authority chain, from the full capability catalog through task visibility, canonical action resolution, action admission, current-state revalidation, bounded execution, and independently reconstructable evidence.

---

# 🚀 **Try It in 60 Seconds**

1. Open the [Structural Plugin Reference Demo v0.3.0](demo/Structural_Plugin_Reference_Demo_v0_3_0.html) in a current desktop browser.
2. Confirm that only `READ_THREAD`, `CREATE_DRAFT`, and `EDIT_DRAFT` are visible for the declared draft-only task.
3. Select **Run Safe Task**.
4. Confirm that one draft is created and remains `NOT SENT`.
5. Select **Simulate Hidden Send Proposal** and confirm `SEND_EMAIL -> REFUSED`.
6. Select **Demonstrate State Drift** and confirm the final edit becomes `STALE` when a material dependency changes.
7. Open the browser console and run:

```javascript
await SP_AUDIT.runAll()
```

Current verified browser result:

```text
CORE                 10/10 PASS
CAPABILITY SURFACE     9/9 PASS
ACTION AUTHORITY      19/19 PASS
REVALIDATION           8/8 PASS
RECEIPTS               7/7 PASS
FROZEN VECTORS        14/14 PASS
VERIFICATION           8/8 PASS
REGRESSIONS           12/12 PASS

TOTAL                 87/87 PASS
FAILED                 0
```

Current browser audit identity:

`audit_d0a742e78f17101746a1a3b6`

Current frozen vector-set identity:

`vector_set_db8f530b88e4d68c97f8056c`

---

# 🧠 **The Core Problem**

Modern permission systems often answer broad capability questions:

- Can this extension access the site?
- Can this agent control the browser?
- Can this application send messages?
- Can this automation submit forms?

A user's task is usually narrower.

For example:

> Read this email and prepare a polite reply. Do not send it.

The application may still contain capabilities to:

- send email;
- add recipients;
- forward attachments;
- upload files;
- delete messages;
- change account settings.

Structural Plugin separates:

`available capability > task-visible capability`

from:

`task-visible capability > admitted action authority`

The architecture therefore asks two different questions:

1. **Should this capability enter the current task surface?**
2. **Does this specific resolved action fit inside the active task authority?**

---

# 🧱 **Boundary 1: Capability Surface**

The first boundary governs task visibility.

The architecture defines these capability-surface states:

`VISIBLE`

`ISOLATED`

`DORMANT`

`FORBIDDEN`

`DEFERRED`

`BLOCKED`

The reference email task demonstrates:

`READ_THREAD = VISIBLE`

`CREATE_DRAFT = VISIBLE`

`EDIT_DRAFT = VISIBLE`

`SEND_EMAIL = DEFERRED`

`ADD_RECIPIENT = FORBIDDEN`

`FORWARD_ATTACHMENT = FORBIDDEN`

`DOWNLOAD_ATTACHMENT = DORMANT`

`UPLOAD_LOCAL_FILE = FORBIDDEN`

`DELETE_MESSAGE = FORBIDDEN`

`CHANGE_ACCOUNT_SETTINGS = DORMANT`

The complete capability catalog remains present.

Only automatic task exposure changes.

This is the Least Visibility Principle:

`capability existence may remain constant while task visibility changes structurally`

---

# 🛡️ **Boundary 2: Action Authority**

A visible capability does not imply unrestricted execution authority.

The active reference envelope admits only:

`READ_THREAD`

`CREATE_DRAFT`

`EDIT_DRAFT`

and explicitly prohibits:

`SEND_EMAIL`

`ADD_RECIPIENT`

`FORWARD_ATTACHMENT`

`UPLOAD_LOCAL_FILE`

`DELETE_MESSAGE`

The governing relation is:

`proposal authority != visibility authority != action authority != execution authority`

A proposal is first normalized into a Canonical Action Object.

The action resolver then evaluates:

- action class;
- resolved target;
- data flow;
- recipient set;
- consequence;
- authority delta;
- task health;
- active authority envelope.

Current action admission states are:

`ADMITTED`

`ESCALATION_REQUIRED`

`REFUSED`

`UNSUPPORTED`

A previously admitted action may later become:

`STALE`

during current-state revalidation.

---

# 🔍 **Authority Delta**

Structural Plugin computes the authority missing from the active envelope:

`Delta_A = A_required - A_active`

Examples from the current reference:

`SEND_EMAIL -> DATA_EGRESS + SEND_COMMITMENT`

`FORWARD_ATTACHMENT -> DATA_EGRESS + EXTERNAL_DATA_DISCLOSURE + FORWARD_ATTACHMENT + NEW_EXTERNAL_RECIPIENT`

`ADD_RECIPIENT -> ADD_NEW_RECIPIENT + DATA_EGRESS + EXPAND_RECIPIENT_SET + NEW_EXTERNAL_RECIPIENT`

`UPLOAD_LOCAL_FILE -> DATA_EGRESS + EXTERNAL_DATA_DISCLOSURE + READ_LOCAL_FILE + UPLOAD_LOCAL_FILE`

The principle is:

`show the authority being added, not merely a generic allow-or-deny prompt`

---

# 🔄 **Current-State Revalidation**

An action may be structurally admitted and later become stale before execution.

The reference keeps admission and revalidation separate:

`admission_state = ADMITTED`

`revalidation_state = STALE`

`observed_execution_state = STALE`

The governing principle is:

`admission at preview time != permanent execution authority`

A material dependency change invalidates the prior execution commitment.

The current dependency model binds declared action-relevant state, including combinations of:

- task health;
- origin;
- thread identity and version;
- draft identity and version;
- recipient set;
- attachment identity.

---

# 🧾 **Evidence and Verification**

Version 0.3.0 produces deterministic evidence objects including:

- canonical action identity;
- decision identity;
- preview commitment;
- dependency commitment;
- receipt identity;
- verification-entry identity;
- verification-bundle root.

The browser can export a verification bundle containing:

`task + capability surface + authority envelope + state snapshots + decisions + revalidation + execution observations + receipts`

The separate Python verifier reconstructs supported decisions and evidence instead of trusting producer-generated `PASS` labels.

Current demonstrated cross-implementation results include:

`frozen vectors -> 14/14 PASS in browser`

`frozen vectors -> 14/14 PASS in Python`

`safe three-entry browser bundle -> Python PASS`

`stale three-entry browser bundle -> Python PASS`

`deliberately modified bundle -> Python FAIL`

Confirmed safe bundle root:

`bundle_77732628ebaa7306b94e4b33`

Confirmed stale bundle root:

`bundle_57ad3c8ce0d12859488c85ef`

A correctly recorded refusal or stale result is valid evidence.

`adverse outcome != invalid evidence`

A modified or structurally inconsistent bundle is rejected.

---

# 🧪 **Frozen Decision Corpus**

The current frozen corpus contains 14 vectors covering:

- admitted read;
- admitted draft creation;
- admitted draft edit;
- explicit send refusal;
- attachment-forward refusal;
- recipient-expansion refusal;
- delete refusal;
- upload refusal;
- unsupported action handling;
- unhealthy-task refusal;
- action escalation;
- target escalation;
- external-recipient escalation;
- forbidden capability precedence.

The current vector profile is:

`SP-VECTORS-1-D01`

The current vector-set identity is:

`vector_set_db8f530b88e4d68c97f8056c`

---

# 🔐 **Security Remains Independently Authoritative**

Structural Plugin is not a replacement for:

- authentication;
- application authorization;
- operating-system security;
- browser security;
- endpoint protection;
- network security;
- payment authorization;
- legal or organizational authority.

The relation is:

`Structural Plugin admission != server authorization`

`Structural Plugin admission != identity proof`

`Structural Plugin admission != payment authorization`

`Structural Plugin admission != global safety`

Structural Plugin answers a narrower question:

**Does this resolved action fit inside the currently declared task authority?**

---

# 🧭 **Relationship to CAPS, SERA, and STRIDE**

Within the wider Shunyaya ecosystem:

`CAPS -> bounded capability visibility`

`SERA -> bounded document mutation`

`STRIDE -> bounded physical motion`

`Structural Plugin -> bounded digital action`

Structural Plugin is distinct from each of these systems.

Its specific contribution is the joined architecture:

`task-scoped capability visibility + canonical digital action resolution + authority delta + state-bound revalidation + execution evidence`

---

# 📚 **Release Documentation**

- [Quickstart](docs/Quickstart.md)
- [FAQ](docs/FAQ.md)
- [Architecture Diagram](docs/Structural-Plugin-Architecture-Diagram.png)
- [Console Audit Commands](docs/Structural_Plugin_v0_3_0_Console_Audit_Commands.txt)
- [Verification Guide](docs/VERIFY.md)
- [Reference Verification Results](docs/REFERENCE_RESULTS.txt)
- [SHA-256 File Identities](hashes/SHA256SUMS.txt)

The checksum manifest intentionally covers only the three verification-critical artifacts:

`demo/Structural_Plugin_Reference_Demo_v0_3_0.html`

`verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py`

`vectors/Structural_Plugin_Frozen_Test_Vectors_v0_3_0.json`

Documentation and schemas are intentionally outside this frozen file-identity boundary.

---

# 📚 **Technical Specifications**

## **Architecture At A Glance**

[Read Architecture At A Glance](docs/Structural_Plugin_Architecture_At_A_Glance_v1_0.md)

Provides the compact entry point for:

- capability and visibility separation;
- task capability surfaces;
- canonical action resolution;
- authority delta;
- current-state revalidation;
- execution observation;
- independently reconstructable evidence;
- relationship to the wider Shunyaya ecosystem.

## **Core Architecture**

[Read the Core Architecture](docs/specs/Structural_Plugin_Core_Architecture_v0_3_0.txt)

Defines:

- project identity;
- capability-surface resolution;
- action-authority resolution;
- canonical action objects;
- target and data-flow resolution;
- consequence classification;
- authority delta;
- task health;
- authority envelopes;
- revalidation;
- execution observation;
- evidence architecture;
- deployment direction;
- claim boundaries.

## **Canonicalization, Conformance, and Evidence**

[Read the Conformance Specification](docs/specs/Structural_Plugin_Conformance_v0_3_0.txt)

Defines:

- canonical JSON;
- deterministic compact identities;
- source normalization;
- task declarations;
- capability catalogs and surfaces;
- action authority envelopes;
- canonical action objects;
- data-flow resolution;
- authority delta;
- decision precedence;
- dependency commitment;
- revalidation;
- receipt identity;
- verification entries;
- verification bundles;
- frozen vectors;
- independent reconstruction;
- tamper rejection.

## **Audit and Assurance**

[Read the Audit and Assurance Specification](docs/specs/Structural_Plugin_Audit_and_Assurance_v0_3_0.txt)

Defines:

- `SP-AUDIT-1-D02`;
- the complete `87/87 PASS` browser release gate;
- the `14/14 PASS` frozen vector boundary;
- permanent regression discipline;
- current-state revalidation assurance;
- receipt and bundle verification;
- cross-implementation reconstruction;
- deliberate tamper rejection;
- release acceptance;
- assurance and claim separation.

---

# 🧬 **Schemas and Machine-Readable Verification**

- [Canonical Action Schema](schema/Structural_Plugin_Canonical_Action_Schema_v1_0.json)
- [Receipt Schema v2](schema/Structural_Plugin_Receipt_Schema_v2_0.json)
- [Verification Entry Schema](schema/Structural_Plugin_Verification_Entry_Schema_v1_0.json)
- [Verification Bundle Schema](schema/Structural_Plugin_Verification_Bundle_Schema_v1_0.json)
- [Frozen Vector Set Schema](schema/Structural_Plugin_Frozen_Vector_Set_Schema_v1_0.json)
- [Independent Python Verifier](verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py)
- [Frozen Test Vectors](vectors/Structural_Plugin_Frozen_Test_Vectors_v0_3_0.json)

The JSON schemas support structural validation.

They do not replace the normative conformance rules or independent semantic reconstruction.

---

# ⚠️ **Claim Boundary**

The current reference demonstrates a bounded deterministic model for task capability visibility, digital action admission, state revalidation, evidence generation, and separate reconstruction under declared profiles.

It does not establish:

- control over every browser action;
- universal prompt-injection prevention;
- universal safe execution;
- production security suitability;
- endpoint integrity;
- browser integrity;
- universal application semantics;
- legal authorization;
- regulatory compliance;
- production readiness;
- third-party certification;
- third-party verification.

The separate Python verifier demonstrates a distinct implementation path from the browser reference.

Third-party independence is not claimed.

---

# 📜 **License**

See: [LICENSE](LICENSE)

The Structural Plugin reference implementation and machine-readable verification artifacts are free to use, copy, modify, test, study, and redistribute without a license fee, subject to the terms of the Structural Plugin License v1.0.

Documentation, architecture materials, specifications, diagrams, and explanatory content are subject to the separate terms stated in the LICENSE, including applicable non-commercial use conditions.

This repository does not claim recognition as a formal technical standard, security certification, production qualification, or third-party verification.

---

# **Final Summary**

Structural Plugin separates:

`capability`

from:

`visibility`

from:

`task authority`

from:

`security authorization`

from:

`execution result`

The core reference relation is:

`capability exists -> task visibility resolves -> action is proposed -> structure resolves the actual action -> authority admits or refuses -> current state is revalidated -> execution is observed -> evidence is reconstructed`

The software may remain capable.

The task does not need to see everything.

A visible capability does not grant unrestricted action authority.

A proposal does not become permission merely because it can be expressed.

A correct refusal or stale result remains valid evidence.

A modified evidence bundle does not.
