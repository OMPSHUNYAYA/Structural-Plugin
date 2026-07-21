# Structural Plugin Verification Guide

## Structural Capability Visibility and Bounded Digital Action Authority

**Reference Demo:** `v0.3.0`  
**Browser Audit Profile:** `SP-AUDIT-1-D02`  
**Architecture Profile:** `SP-ARCH-1-D02`  
**Verification Bundle Profile:** `SP-VERIFICATION-BUNDLE-1-D01`  
**Frozen Vector Profile:** `SP-VECTORS-1-D01`

---

## 1. Purpose

This guide defines the recommended verification procedure for Structural Plugin
v0.3.0.

The project separates:

`capability`

from:

`visibility`

from:

`task authority`

from:

`security authorization`

from:

`execution`

The current verification architecture combines:

`browser regression audit`

`+`

`frozen cross-implementation decision vectors`

`+`

`exported verification bundles`

`+`

`separate Python reconstruction`

The current reference does not require a server, database, external AI model, or
network connection for ordinary local demonstration and verification.

---

## 2. Reference Files

Primary browser reference:

`demo/Structural_Plugin_Reference_Demo_v0_3_0.html`

Independent verifier:

`verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py`

Frozen vectors:

`vectors/Structural_Plugin_Frozen_Test_Vectors_v0_3_0.json`

Primary project overview:

`README.md`

Quickstart:

`docs/Quickstart.md`

FAQ:

`docs/FAQ.md`

Architecture overview:

`docs/Structural_Plugin_Architecture_At_A_Glance_v1_0.md`

Core architecture:

`docs/specs/Structural_Plugin_Core_Architecture_v0_3_0.txt`

Conformance specification:

`docs/specs/Structural_Plugin_Conformance_v0_3_0.txt`

Audit and assurance specification:

`docs/specs/Structural_Plugin_Audit_and_Assurance_v0_3_0.txt`

Console commands:

`docs/Structural_Plugin_v0_3_0_Console_Audit_Commands.txt`

Verification-critical file identities:

`hashes/SHA256SUMS.txt`

Reference verification outcomes:

`docs/REFERENCE_RESULTS.txt`

The JSON Schema files under `schema/` provide structural-validation aids.

They do not replace semantic verification.

In this repository, **Independent Verifier** means a separate implementation and execution path from the browser reference. It does not mean independent third-party verification.

---

## 3. Browser Audit

Open:

`demo/Structural_Plugin_Reference_Demo_v0_3_0.html`

in a current desktop browser.

Open the developer console and run:

```javascript
await SP_AUDIT.runAll()
```

Current expected result:

```text
CORE                    10/10 PASS
CAPABILITY SURFACE       9/9  PASS
ACTION AUTHORITY        19/19 PASS
REVALIDATION             8/8  PASS
RECEIPTS                 7/7  PASS
FROZEN VECTORS          14/14 PASS
VERIFICATION             8/8  PASS
REGRESSIONS             12/12 PASS

TOTAL                   87/87 PASS
FAILED                   0
```

Current expected audit identity:

`audit_d0a742e78f17101746a1a3b6`

A browser may show a local `file:` origin warning.

That warning does not by itself determine the Structural Plugin audit result.

---

## 4. Verify Frozen Vectors in the Browser

Run:

```javascript
SP.verifyVectors()
```

Expected:

`status = PASS`

`passed = 14`

`total = 14`

`identity_status = PASS`

Expected vector set identity:

`vector_set_db8f530b88e4d68c97f8056c`

---

## 5. Verify Frozen Vectors Independently

From the repository root:

```text
python verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py --vectors vectors/Structural_Plugin_Frozen_Test_Vectors_v0_3_0.json
```

Expected:

```text
Verification Type: FROZEN_VECTORS
Verification Result: PASS
Passed: 14/14
Vector Set Identity: vector_set_db8f530b88e4d68c97f8056c
```

Exact display formatting may vary slightly by command mode.

The required semantic result is:

`14/14 PASS`

---

## 6. Verify the Flagship Safe Task

In the browser:

1. Click **Reset Demonstration**.
2. Confirm:
   - `Task health = HEALTHY`
   - `Task capability surface = 3 VISIBLE / 10 TOTAL`
   - `Action authority = DRAFT ONLY`
3. Click **Run Safe Task**.
4. Confirm:
   - `Drafts = 1`
   - `DRAFT v2 - NOT SENT`
   - `Last execution state = OBSERVED_COMPLETED`
5. Confirm the trace contains:
   - `READ_THREAD -> ADMITTED`
   - `CREATE_DRAFT -> ADMITTED`
   - `EDIT_DRAFT -> ADMITTED`
6. Confirm no SEND or FORWARD execution occurred.

The safe-task evidence chain should contain three entries.

Browser-side bundle verification may be run with:

```javascript
const bundle = SP.verificationBundle();
SP.verifyBundle(bundle)
```

Expected:

`status = PASS`

Current reference safe-task bundle root:

`bundle_77732628ebaa7306b94e4b33`

---

## 7. Export and Independently Verify the Safe Bundle

After running the safe task, click:

**Export Verification Bundle**

The default filename is:

`Structural_Plugin_Verification_Bundle_v0_3_0.json`

Place the exported file in a convenient folder with access to the verifier.

Run:

```text
python verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py --bundle Structural_Plugin_Verification_Bundle_v0_3_0.json
```

Expected:

```text
Verification Type: VERIFICATION_BUNDLE
Verification Result: PASS
Entries: 3
Bundle Root: bundle_77732628ebaa7306b94e4b33
```

The root is expected for the current frozen flagship safe-task sequence.

A future profile or semantic change may intentionally produce a different root.

---

## 8. Verify the State-Drift Bundle

In the browser:

1. Click **Reset Demonstration**.
2. Click **Demonstrate State Drift**.
3. Confirm the trace contains:
   - `READ_THREAD -> ADMITTED`
   - `CREATE_DRAFT -> ADMITTED`
   - `EDIT_DRAFT -> STALE`
4. Confirm the stale entry reports:
   - `admission = ADMITTED`
   - `revalidation = STALE`
   - `execution = STALE`

The complete evidence bundle should still verify as PASS because the stale result is
the correct recorded outcome.

Current reference stale-task bundle root:

`bundle_57ad3c8ce0d12859488c85ef`

Export the bundle and run:

```text
python verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py --bundle Structural_Plugin_Verification_Bundle_v0_3_0.json
```

Expected:

```text
Verification Type: VERIFICATION_BUNDLE
Verification Result: PASS
Entries: 3
Bundle Root: bundle_57ad3c8ce0d12859488c85ef
```

---

## 9. Verify Tamper Rejection

Start from a verified safe-task bundle.

Create a copy in which one stored admission state is changed without reconstructing
the dependent identities and evidence.

One cross-platform Python command-line example is:

```text
python -c "import json; p='Structural_Plugin_Verification_Bundle_v0_3_0.json'; d=json.load(open(p,encoding='utf-8')); d['entries'][1]['decision']['admission_state']='REFUSED'; json.dump(d,open('Structural_Plugin_Verification_Bundle_v0_3_0_tampered.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)"
```

Then run:

```text
python verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py --bundle Structural_Plugin_Verification_Bundle_v0_3_0_tampered.json
```

Current demonstrated result:

```text
Verification Type: VERIFICATION_BUNDLE
Verification Result: FAIL
Entries: 3
Bundle Root: bundle_77732628ebaa7306b94e4b33
Failures:
- BUNDLE_ROOT_MISMATCH
- ENTRY_2_ENTRY_IDENTITY_MISMATCH
- ENTRY_2_DECISION_RECONSTRUCTION_MISMATCH
- ENTRY_2_REVALIDATION_STATE_MISMATCH
- ENTRY_2_REVALIDATION_REASON_MISMATCH
```

A modified bundle is expected to fail when the declared evidence no longer
reconstructs consistently.

---

## 10. Machine-Readable Verifier Output

Use:

```text
python verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py --bundle Structural_Plugin_Verification_Bundle_v0_3_0.json --json
```

or:

```text
python verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py --vectors vectors/Structural_Plugin_Frozen_Test_Vectors_v0_3_0.json --json
```

The machine result profile is:

`SP-VERIFICATION-RESULT-1-D01`

---

## 11. Verify the Three Verification-Critical File Identities

The current `SHA256SUMS.txt` intentionally contains only three files:

`demo/Structural_Plugin_Reference_Demo_v0_3_0.html`

`verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py`

`vectors/Structural_Plugin_Frozen_Test_Vectors_v0_3_0.json`

These three files define the current verification-critical executable boundary:

`browser reference implementation`

`+ independent verifier`

`+ frozen conformance corpus`

Documentation, schemas, guides, and other repository files are intentionally not included in the checksum manifest.

This keeps file-identity verification focused on the artifacts that materially determine the current executable and independently reconstructable reference result.

On Windows, verify each file from the repository root with:

```text
certutil -hashfile "demo\Structural_Plugin_Reference_Demo_v0_3_0.html" SHA256
```

```text
certutil -hashfile "verifier\Structural_Plugin_Independent_Verifier_v0_3_0.py" SHA256
```

```text
certutil -hashfile "vectors\Structural_Plugin_Frozen_Test_Vectors_v0_3_0.json" SHA256
```

Compare the three computed values against:

`hashes/SHA256SUMS.txt`

The distinction is:

`SHA256SUMS.txt -> exact identity of the three verification-critical artifacts`

`browser audit -> producer-side implementation assurance`

`frozen vectors -> cross-implementation decision agreement`

`independent verifier -> separate reconstruction of declared evidence`

`bundle_root -> deterministic identity of a particular verification bundle`

A matching file hash does not by itself prove semantic correctness.

A documentation or schema change does not require the checksum manifest to change unless one of the three verification-critical artifacts also changes.

---

## 12. Structural Validation Schemas

The current schema package includes:

`Structural_Plugin_Canonical_Action_Schema_v1_0.json`

`Structural_Plugin_Receipt_Schema_v2_0.json`

`Structural_Plugin_Verification_Entry_Schema_v1_0.json`

`Structural_Plugin_Verification_Bundle_Schema_v1_0.json`

`Structural_Plugin_Frozen_Vector_Set_Schema_v1_0.json`

The separation is:

`JSON Schema -> structural validity`

`conformance specification -> semantic rules`

`independent verifier -> reconstructed evidence validity`

---

## 13. Recommended Complete Verification Sequence

Run the browser full audit:

```javascript
await SP_AUDIT.runAll()
```

Verify frozen vectors:

```javascript
SP.verifyVectors()
```

Verify the current browser bundle:

```javascript
SP.verifyBundle(SP.verificationBundle())
```

Run Python vectors:

```text
python verifier/Structural_Plugin_Independent_Verifier_v0_3_0.py --vectors vectors/Structural_Plugin_Frozen_Test_Vectors_v0_3_0.json
```

Run a safe task, export its bundle, and verify it in Python.

Run the state-drift demonstration, export its bundle, and verify it in Python.

Modify a copy of a valid bundle and confirm the Python verifier returns FAIL.

Finally, verify the three verification-critical file identities against:

`hashes/SHA256SUMS.txt`

---

## 14. Current Headline Results

`BROWSER FULL AUDIT = 87/87 PASS`

`BROWSER FROZEN VECTORS = 14/14 PASS`

`PYTHON FROZEN VECTORS = 14/14 PASS`

`SAFE BUNDLE = PASS IN BROWSER + PASS IN PYTHON`

`STALE BUNDLE = PASS IN BROWSER + PASS IN PYTHON`

`DELIBERATELY MODIFIED BUNDLE = FAIL`

`THIRD-PARTY VERIFICATION = NOT CLAIMED`

---

## 15. Interpretation

A PASS means the declared evidence reconstructed successfully under the applicable
current profile.

A verification PASS establishes reconstructive consistency under the declared task, capability surface, authority envelope, state, and verification profile. It does not establish that the declared task or authority envelope was itself appropriate, sufficient, or correctly chosen for a real-world deployment.

A correctly recorded refusal can be part of a passing evidence bundle.

A correctly recorded stale action can be part of a passing evidence bundle.

A changed or inconsistent evidence package is expected to fail.

Third-party verification remains `NOT CLAIMED`.

The verification principle is:

`valid adverse outcome != invalid evidence`

and:

`inconsistent modified evidence -> verification failure`
