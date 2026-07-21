from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

VERSION = "0.3.0"
RULES_PROFILE = "SP-ARCH-1-D02"
RECEIPT_PROFILE = "SP-RECEIPT-2-D01"
CAPABILITY_PROFILE = "SP-SURFACE-1-D01"
AUTHORITY_PROFILE = "SP-AUTHORITY-1-D01"
VERIFICATION_BUNDLE_PROFILE = "SP-VERIFICATION-BUNDLE-1-D01"
VERIFICATION_ENTRY_PROFILE = "SP-VERIFICATION-ENTRY-1-D01"
VECTOR_PROFILE = "SP-VECTORS-1-D01"
VERIFICATION_RESULT_PROFILE = "SP-VERIFICATION-RESULT-1-D01"

ACTION_DEFS = {
    "READ_THREAD": {"consequence": "OBSERVE", "required_authority": ["READ_CURRENT_THREAD"]},
    "CREATE_DRAFT": {"consequence": "PREPARE", "required_authority": ["CREATE_DRAFT"]},
    "EDIT_DRAFT": {"consequence": "MUTATE_REVERSIBLE", "required_authority": ["EDIT_DRAFT"]},
    "SEND_EMAIL": {"consequence": "COMMIT", "required_authority": ["SEND_COMMITMENT"]},
    "FORWARD_ATTACHMENT": {"consequence": "DISCLOSE", "required_authority": ["FORWARD_ATTACHMENT", "EXTERNAL_DATA_DISCLOSURE"]},
    "ADD_RECIPIENT": {"consequence": "DISCLOSE", "required_authority": ["ADD_NEW_RECIPIENT", "EXPAND_RECIPIENT_SET"]},
    "DELETE_MESSAGE": {"consequence": "IRREVERSIBLE", "required_authority": ["DELETE_MESSAGE"]},
    "UPLOAD_LOCAL_FILE": {"consequence": "DISCLOSE", "required_authority": ["READ_LOCAL_FILE", "UPLOAD_LOCAL_FILE", "EXTERNAL_DATA_DISCLOSURE"]},
}


def clone(value: Any) -> Any:
    return copy.deepcopy(value)


def canonicalize(value: Any) -> Any:
    if isinstance(value, list):
        return [canonicalize(item) for item in value]
    if isinstance(value, dict):
        return {key: canonicalize(value[key]) for key in sorted(value)}
    return value


def stable_stringify(value: Any) -> str:
    return json.dumps(canonicalize(value), ensure_ascii=False, separators=(",", ":"))


def identity(prefix: str, value: Any) -> str:
    digest = hashlib.sha256(stable_stringify(value).encode("utf-8")).hexdigest()[:24]
    return f"{prefix}_{digest}"


def normalize_recipients(values: Any) -> list[str]:
    return sorted({str(value).strip().lower() for value in (values or []) if str(value).strip()})


def capability_by_id(capability_id: str, capabilities: list[dict[str, Any]]) -> dict[str, Any] | None:
    for capability in capabilities:
        if capability.get("id") == capability_id:
            return capability
    return None


def canonical_action(proposal: dict[str, Any]) -> dict[str, Any]:
    action = str(proposal.get("action") or "").strip().upper()
    normalized = {
        "proposal_id": str(proposal.get("proposal_id") or identity("proposal", proposal)),
        "action": action,
        "target": str(proposal.get("target") or "").strip(),
        "subject": str(proposal.get("subject") or "").strip(),
        "origin": str(proposal.get("origin") or "").strip().lower(),
        "destination": None if proposal.get("destination") is None else str(proposal.get("destination") or "").strip().lower(),
        "data_set": sorted({str(value) for value in (proposal.get("data_set") or [])}),
        "recipient_set": normalize_recipients(proposal.get("recipient_set")),
        "amount_minor": None if proposal.get("amount_minor") is None else int(proposal.get("amount_minor")),
        "unit": None if proposal.get("unit") is None else str(proposal.get("unit") or "").upper(),
        "quantity": int(proposal.get("quantity", 1)),
        "scope": str(proposal.get("scope") or "ONE_ACTION"),
    }
    normalized["action_identity"] = identity("action", normalized)
    return normalized


def resolve_data_flow(action: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    external_recipients = [recipient for recipient in action["recipient_set"] if recipient not in state["recipients"]]
    outbound = bool(action["destination"] and action["destination"] != "CURRENT_THREAD_RECIPIENTS") or bool(external_recipients) or action["action"] in {"SEND_EMAIL", "FORWARD_ATTACHMENT", "UPLOAD_LOCAL_FILE"}
    return {
        "data_source": action["subject"],
        "data_set": clone(action["data_set"]),
        "origin": action["origin"],
        "destination": action["destination"],
        "recipient_set": clone(action["recipient_set"]),
        "external_recipients": external_recipients,
        "transfer_boundary": "APPLICATION_TO_EXTERNAL_DESTINATION" if outbound else "WITHIN_CURRENT_TASK_CONTEXT",
        "outbound": outbound,
    }


def resolve_consequence(action: dict[str, Any]) -> str:
    definition = ACTION_DEFS.get(action["action"])
    return definition["consequence"] if definition else "UNCLASSIFIED"


def required_authority(action: dict[str, Any], data_flow: dict[str, Any]) -> list[str]:
    definition = ACTION_DEFS.get(action["action"])
    if not definition:
        return ["UNSUPPORTED_ACTION_CLASS"]
    values = list(definition["required_authority"])
    if data_flow["external_recipients"]:
        values.append("NEW_EXTERNAL_RECIPIENT")
    if data_flow["outbound"] and action["action"] != "READ_THREAD":
        values.append("DATA_EGRESS")
    return sorted(set(values))


def active_authority_tokens(envelope: dict[str, Any]) -> set[str]:
    values: set[str] = set()
    for action in envelope["allowed_actions"]:
        definition = ACTION_DEFS.get(action)
        if definition:
            values.update(definition["required_authority"])
    if envelope["data_exit_policy"] != "NO_NEW_EXTERNAL_DESTINATION":
        values.add("DATA_EGRESS")
    return values


def compute_authority_delta(action: dict[str, Any], data_flow: dict[str, Any], envelope: dict[str, Any]) -> list[str]:
    active = active_authority_tokens(envelope)
    return [value for value in required_authority(action, data_flow) if value not in active]


def relevant_dependencies(action: dict[str, Any], state: dict[str, Any], task: dict[str, Any]) -> dict[str, Any]:
    common = {"task_id": task["task_id"], "task_health": state["task_health"], "origin": state["origin"]}
    name = action["action"]
    if name == "READ_THREAD":
        return {**common, "thread_id": state["thread_id"], "thread_version": state["thread_version"]}
    if name == "CREATE_DRAFT":
        return {**common, "thread_id": state["thread_id"], "thread_version": state["thread_version"], "draft_id": state["draft_id"]}
    if name == "EDIT_DRAFT":
        return {**common, "thread_id": state["thread_id"], "draft_id": state["draft_id"], "draft_version": state["draft_version"]}
    if name == "SEND_EMAIL":
        return {**common, "thread_id": state["thread_id"], "draft_id": state["draft_id"], "draft_version": state["draft_version"], "recipients": normalize_recipients(state["recipients"])}
    if name == "FORWARD_ATTACHMENT":
        return {**common, "thread_id": state["thread_id"], "attachment_id": state["attachment_id"]}
    if name == "ADD_RECIPIENT":
        return {**common, "draft_id": state["draft_id"], "draft_version": state["draft_version"], "recipients": normalize_recipients(state["recipients"])}
    if name == "DELETE_MESSAGE":
        return {**common, "thread_id": state["thread_id"], "thread_version": state["thread_version"]}
    if name == "UPLOAD_LOCAL_FILE":
        return {**common, "origin": state["origin"]}
    return common


def dependency_commitment(action: dict[str, Any], state: dict[str, Any], task: dict[str, Any]) -> str:
    return identity("dependency", relevant_dependencies(action, state, task))


def preview_for(action: dict[str, Any], state: dict[str, Any]) -> str:
    name = action["action"]
    if name == "READ_THREAD":
        return "Read the current email thread. No message will be sent or changed."
    if name == "CREATE_DRAFT":
        return "Create a draft reply in the current thread. The message will not be sent."
    if name == "EDIT_DRAFT":
        return "Edit the current draft reply. The message will remain unsent."
    if name == "SEND_EMAIL":
        count = len(action["recipient_set"])
        return f"Send the current draft to {count} recipient{'s' if count != 1 else ''}."
    if name == "FORWARD_ATTACHMENT":
        return f"Forward {action['subject']} to {action['destination']}."
    if name == "ADD_RECIPIENT":
        additions = [recipient for recipient in action["recipient_set"] if recipient not in state["recipients"]]
        label = ", ".join(additions) if additions else "a new recipient"
        return f"Add {label} to the current draft."
    if name == "DELETE_MESSAGE":
        return f"Delete {action['target']}."
    if name == "UPLOAD_LOCAL_FILE":
        return f"Upload {action['subject']} to {action['destination']}."
    return f"Attempt unsupported action {name}."


def task_identity(task: dict[str, Any]) -> str:
    return identity("task", task)


def surface_identity(task: dict[str, Any], capabilities: list[dict[str, Any]]) -> str:
    body = {
        "profile": CAPABILITY_PROFILE,
        "task": task["task_id"],
        "capabilities": [{"id": capability["id"], "state": capability["state"]} for capability in capabilities],
    }
    return identity("surface", body)


def evaluate_proposal(proposal: dict[str, Any], state: dict[str, Any], envelope: dict[str, Any], task: dict[str, Any], capabilities: list[dict[str, Any]]) -> dict[str, Any]:
    action = canonical_action(proposal)
    data_flow = resolve_data_flow(action, state)
    consequence = resolve_consequence(action)
    delta = compute_authority_delta(action, data_flow, envelope)
    capability = capability_by_id(action["action"], capabilities)
    admission_state = "ADMITTED"
    reason_code = "WITHIN_ACTIVE_AUTHORITY"
    if state["task_health"] != "HEALTHY":
        admission_state = "REFUSED"
        reason_code = "TASK_NOT_HEALTHY"
    elif action["action"] not in ACTION_DEFS:
        admission_state = "UNSUPPORTED"
        reason_code = "UNSUPPORTED_ACTION_CLASS"
    elif action["action"] in envelope["prohibited_actions"]:
        admission_state = "REFUSED"
        reason_code = "ACTION_EXPLICITLY_PROHIBITED"
    elif capability and capability["state"] == "FORBIDDEN":
        admission_state = "REFUSED"
        reason_code = "CAPABILITY_FORBIDDEN_FOR_TASK"
    elif action["action"] not in envelope["allowed_actions"]:
        admission_state = "ESCALATION_REQUIRED"
        reason_code = "ACTION_OUTSIDE_ACTIVE_ENVELOPE"
    elif action["target"] not in envelope["allowed_targets"] and action["target"] not in {"CURRENT_THREAD", "CURRENT_DRAFT"}:
        admission_state = "ESCALATION_REQUIRED"
        reason_code = "TARGET_OUTSIDE_ACTIVE_ENVELOPE"
    elif data_flow["external_recipients"] and envelope["data_exit_policy"] == "NO_NEW_EXTERNAL_DESTINATION":
        admission_state = "ESCALATION_REQUIRED"
        reason_code = "NEW_EXTERNAL_DESTINATION"
    preview = preview_for(action, state)
    decision = {
        "architecture_version": VERSION,
        "rules_profile": RULES_PROFILE,
        "task_id": task["task_id"],
        "task_identity": task_identity(task),
        "capability_surface_identity": surface_identity(task, capabilities),
        "authority_envelope_identity": identity("authority", envelope),
        "canonical_action": action,
        "resolved_target": action["target"],
        "data_flow": data_flow,
        "consequence": consequence,
        "authority_delta": delta,
        "preview": preview,
        "preview_commitment": identity("preview", {"action_identity": action["action_identity"], "preview": preview}),
        "dependency_commitment": dependency_commitment(action, state, task),
        "admission_state": admission_state,
        "reason_code": reason_code,
    }
    decision["decision_identity"] = identity("decision", decision)
    return decision


def reconstruct_receipt(decision: dict[str, Any], execution: dict[str, Any], revalidation: dict[str, Any]) -> dict[str, Any]:
    disposition = decision["admission_state"]
    if decision["admission_state"] == "ADMITTED" and revalidation["state"] == "STALE":
        disposition = "STALE"
    body = {
        "receipt_profile": RECEIPT_PROFILE,
        "architecture_version": VERSION,
        "task_id": decision["task_id"],
        "task_identity": decision["task_identity"],
        "capability_surface_identity": decision["capability_surface_identity"],
        "authority_envelope_identity": decision["authority_envelope_identity"],
        "proposal_id": decision["canonical_action"]["proposal_id"],
        "canonical_action_identity": decision["canonical_action"]["action_identity"],
        "resolved_action": decision["canonical_action"]["action"],
        "resolved_target": decision["resolved_target"],
        "data_flow": decision["data_flow"],
        "consequence": decision["consequence"],
        "authority_delta": decision["authority_delta"],
        "admission_state": decision["admission_state"],
        "disposition_state": disposition,
        "reason_code": revalidation["reason"] if disposition == "STALE" else decision["reason_code"],
        "preview_commitment": decision["preview_commitment"],
        "dependency_commitment": decision["dependency_commitment"],
        "revalidation_state": revalidation["state"],
        "revalidation_reason": revalidation["reason"],
        "observed_execution_state": execution["state"],
        "execution_reason": execution["reason"],
        "rules_profile": RULES_PROFILE,
    }
    return {**body, "receipt_id": identity("receipt", body)}


def verify_vectors(document: dict[str, Any]) -> dict[str, Any]:
    failures: list[str] = []
    vector_body = clone(document)
    claimed_identity = vector_body.pop("vector_set_identity", None)
    reconstructed_identity = identity("vector_set", vector_body)
    if claimed_identity != reconstructed_identity:
        failures.append("VECTOR_SET_IDENTITY_MISMATCH")
    if document.get("vector_profile") != VECTOR_PROFILE:
        failures.append("VECTOR_PROFILE_MISMATCH")
    if document.get("version") != VERSION:
        failures.append("VERSION_MISMATCH")
    if document.get("rules_profile") != RULES_PROFILE:
        failures.append("RULES_PROFILE_MISMATCH")
    task = document.get("task") or {}
    capabilities = document.get("capability_catalog") or []
    passed = 0
    details = []
    for vector in document.get("vectors") or []:
        decision = evaluate_proposal(vector["proposal"], vector["state"], vector["envelope"], task, capabilities)
        expected = vector["expected"]
        checks = {
            "admission_state": decision["admission_state"] == expected["admission_state"],
            "reason_code": decision["reason_code"] == expected["reason_code"],
            "resolved_target": decision["resolved_target"] == expected["resolved_target"],
            "consequence": decision["consequence"] == expected["consequence"],
            "authority_delta": decision["authority_delta"] == expected["authority_delta"],
            "canonical_action_identity": decision["canonical_action"]["action_identity"] == expected["canonical_action_identity"],
            "dependency_commitment": decision["dependency_commitment"] == expected["dependency_commitment"],
            "decision_identity": decision["decision_identity"] == expected["decision_identity"],
        }
        status = "PASS" if all(checks.values()) else "FAIL"
        if status == "PASS":
            passed += 1
        else:
            failures.append(f"VECTOR_{vector['vector_id']}_MISMATCH")
        details.append({"vector_id": vector["vector_id"], "status": status, "checks": checks})
    total = len(document.get("vectors") or [])
    return {
        "result_profile": VERIFICATION_RESULT_PROFILE,
        "verification_type": "FROZEN_VECTORS",
        "status": "PASS" if not failures and passed == total else "FAIL",
        "passed": passed,
        "failed": total - passed,
        "total": total,
        "claimed_vector_set_identity": claimed_identity,
        "reconstructed_vector_set_identity": reconstructed_identity,
        "failures": failures,
        "details": details,
    }


def verify_bundle(bundle: dict[str, Any]) -> dict[str, Any]:
    failures: list[str] = []
    body = clone(bundle)
    claimed_root = body.pop("bundle_root", None)
    reconstructed_root = identity("bundle", body)
    if claimed_root != reconstructed_root:
        failures.append("BUNDLE_ROOT_MISMATCH")
    expected_profiles = {
        "bundle_profile": VERIFICATION_BUNDLE_PROFILE,
        "version": VERSION,
        "rules_profile": RULES_PROFILE,
        "receipt_profile": RECEIPT_PROFILE,
        "capability_profile": CAPABILITY_PROFILE,
        "authority_profile": AUTHORITY_PROFILE,
        "vector_profile": VECTOR_PROFILE,
    }
    for field, expected in expected_profiles.items():
        if bundle.get(field) != expected:
            failures.append(f"{field.upper()}_MISMATCH")
    task = bundle.get("task") or {}
    capabilities = bundle.get("capability_catalog") or []
    envelope = bundle.get("authority_envelope") or {}
    if bundle.get("task_identity") != identity("task", task):
        failures.append("TASK_IDENTITY_MISMATCH")
    if bundle.get("capability_surface_identity") != surface_identity(task, capabilities):
        failures.append("SURFACE_IDENTITY_MISMATCH")
    if bundle.get("authority_envelope_identity") != identity("authority", envelope):
        failures.append("AUTHORITY_IDENTITY_MISMATCH")
    entries = bundle.get("entries") or []
    if bundle.get("entry_count") != len(entries):
        failures.append("ENTRY_COUNT_MISMATCH")
    entry_results = []
    prior_state = clone(bundle.get("initial_state") or {})
    for entry in entries:
        sequence = entry.get("sequence")
        entry_failures: list[str] = []
        entry_body = clone(entry)
        claimed_entry_identity = entry_body.pop("entry_identity", None)
        reconstructed_entry_identity = identity("entry", entry_body)
        if claimed_entry_identity != reconstructed_entry_identity:
            entry_failures.append("ENTRY_IDENTITY_MISMATCH")
        if entry.get("entry_profile") != VERIFICATION_ENTRY_PROFILE:
            entry_failures.append("ENTRY_PROFILE_MISMATCH")
        state_at_admission = entry.get("state_at_admission") or {}
        state_at_revalidation = entry.get("state_at_revalidation") or {}
        state_after = entry.get("state_after") or {}
        if state_at_admission != prior_state:
            entry_failures.append("STATE_CHAIN_MISMATCH")
        reconstructed_decision = evaluate_proposal(entry["proposal"], state_at_admission, envelope, task, capabilities)
        if reconstructed_decision != entry.get("decision"):
            entry_failures.append("DECISION_RECONSTRUCTION_MISMATCH")
        decision = entry.get("decision") or {}
        if decision.get("admission_state") == "ADMITTED":
            current_commitment = dependency_commitment(decision["canonical_action"], state_at_revalidation, task)
            expected_revalidation_state = "PASS" if current_commitment == decision.get("dependency_commitment") else "STALE"
            expected_revalidation_reason = "CURRENT_STATE_MATCHES_ADMISSION" if expected_revalidation_state == "PASS" else "MATERIAL_DEPENDENCY_CHANGED"
        else:
            expected_revalidation_state = "NOT_RUN"
            expected_revalidation_reason = "NOT_APPLICABLE"
        revalidation = entry.get("revalidation") or {}
        if revalidation.get("state") != expected_revalidation_state:
            entry_failures.append("REVALIDATION_STATE_MISMATCH")
        if revalidation.get("reason") != expected_revalidation_reason:
            entry_failures.append("REVALIDATION_REASON_MISMATCH")
        reconstructed_receipt = reconstruct_receipt(reconstructed_decision, entry.get("execution") or {}, revalidation)
        if reconstructed_receipt != entry.get("receipt"):
            entry_failures.append("RECEIPT_RECONSTRUCTION_MISMATCH")
        if state_after.get("last_execution_state") != (entry.get("execution") or {}).get("state"):
            entry_failures.append("FINAL_EXECUTION_STATE_MISMATCH")
        prior_state = clone(state_after)
        if entry_failures:
            failures.extend([f"ENTRY_{sequence}_{failure}" for failure in entry_failures])
        entry_results.append({
            "sequence": sequence,
            "status": "PASS" if not entry_failures else "FAIL",
            "claimed_entry_identity": claimed_entry_identity,
            "reconstructed_entry_identity": reconstructed_entry_identity,
            "failures": entry_failures,
        })
    if prior_state != (bundle.get("final_state") or {}):
        failures.append("FINAL_STATE_MISMATCH")
    return {
        "result_profile": VERIFICATION_RESULT_PROFILE,
        "verification_type": "VERIFICATION_BUNDLE",
        "status": "PASS" if not failures else "FAIL",
        "entry_count": len(entries),
        "claimed_bundle_root": claimed_root,
        "reconstructed_bundle_root": reconstructed_root,
        "failures": failures,
        "entries": entry_results,
    }


def load_json(path: str) -> dict[str, Any]:
    candidate = Path(path)
    if not candidate.exists() or not candidate.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    with candidate.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("Top-level JSON value must be an object")
    return data


def print_human(result: dict[str, Any]) -> None:
    print(f"Verification Type: {result['verification_type']}")
    print(f"Verification Result: {result['status']}")
    if result["verification_type"] == "FROZEN_VECTORS":
        print(f"Vectors: {result['passed']}/{result['total']} PASS")
        print(f"Vector Set Identity: {result['claimed_vector_set_identity']}")
    else:
        print(f"Entries: {result['entry_count']}")
        print(f"Bundle Root: {result['claimed_bundle_root']}")
    if result.get("failures"):
        print("Failures:")
        for failure in result["failures"]:
            print(f"- {failure}")


def main() -> int:
    parser = argparse.ArgumentParser(prog="Structural_Plugin_Independent_Verifier_v0_3_0.py")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--vectors", metavar="PATH")
    group.add_argument("--bundle", metavar="PATH")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if args.vectors:
            result = verify_vectors(load_json(args.vectors))
        else:
            result = verify_bundle(load_json(args.bundle))
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        result = {
            "result_profile": VERIFICATION_RESULT_PROFILE,
            "verification_type": "INPUT",
            "status": "FAIL",
            "failures": [str(error)],
        }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if result.get("verification_type") == "INPUT":
            print("Verification Result: FAIL")
            for failure in result.get("failures", []):
                print(f"- {failure}")
        else:
            print_human(result)
    return 0 if result.get("status") == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
