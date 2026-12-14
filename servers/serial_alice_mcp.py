#!/usr/bin/env python3
"""Serial Alice MCP server (stdio, Python standard library only).

Read-only tools that check Serial Alice energy certificates through the public
verification API. No API key is needed and nothing is written anywhere.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

VERSION = "0.1.2"
API = os.environ.get("SERIAL_ALICE_API", "https://api.serialalice.pt").rstrip("/")
CERT_ID = re.compile(r"^sa-[0-9a-f]{32}$")
USER_AGENT = f"serial-alice-claude-plugin/{VERSION}"

TOOLS = [
    {
        "name": "verify_certificate",
        "title": "Verify a Serial Alice energy certificate",
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
        "description": (
            "Verify a Serial Alice energy certificate by its id (sa- followed by 32 hex characters). "
            "Checks the hash, the Ed25519 and post-quantum ML-DSA signatures, the Merkle batch, the "
            "Polygon anchor and inclusion in the public transparency log, and returns what the "
            "certificate claims (energy, hardware, claim type and its caveat, or the verdict of an "
            "experiment). Uses the public verification API; no key needed."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {"certificate_id": {"type": "string", "description": "e.g. sa-3876e944848e46619273269a5577f7b9"}},
            "required": ["certificate_id"],
            "additionalProperties": False,
        },
    },
]


def _get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        return None, str(e)


def _pct(x):
    return None if x is None else round(x * 100, 2)


def verify_certificate(certificate_id):
    cid = (certificate_id or "").strip().lower()
    if not CERT_ID.match(cid):
        return {"error": "Not a Serial Alice certificate id: expected 'sa-' followed by 32 hex characters."}, True
    status, v = _get(f"/v2/certificates/{cid}/verify")
    if status == 404:
        return {"certificate_id": cid, "found": False, "error": "No certificate with this id."}, True
    if status != 200 or not isinstance(v, dict):
        return {"certificate_id": cid, "error": f"Verification API unavailable (status {status})."}, True
    ct_status, ct = _get(f"/v2/ct-log/verify/{cid}")
    cert = v.get("certificate") or {}

    out = {
        "certificate_id": cid,
        "overall_valid": v.get("overall_valid"),
        "checks": {
            "hash_valid": v.get("hash_valid"),
            "ed25519_signature_valid": v.get("signature_valid"),
            "pqc_signature_valid": v.get("pqc_signature_valid"),
            "merkle_valid": v.get("merkle_valid"),
            "anchor_status": v.get("anchor_status"),
            "anchor_tx": v.get("anchor_tx_hash"),
            "anchor_explorer_url": v.get("anchor_explorer_url"),
            "transparency_log_included": (ct or {}).get("included") if ct_status == 200 else None,
            "transparency_log_chain_valid": (ct or {}).get("chain_valid") if ct_status == 200 else None,
        },
        "signing_key": {
            "ed25519_key_id": v.get("signing_key_id"),
            "pqc_key_id": v.get("signing_key_id_pqc"),
            "custody": v.get("key_custody"),
            "forgeable_by_issuer": v.get("forgeable_by_issuer"),
            "key_status": v.get("key_status"),
        },
        "trust": {
            "trust_tier": v.get("trust_tier"),
            "trust_posture": v.get("trust_posture"),
            "assurance_level": v.get("assurance_level"),
        },
        "issued_at": cert.get("issued_at"),
        "view_url": f"{API}/v2/certificates/{cid}/view",
        "warnings": v.get("warnings") or [],
        "errors": v.get("errors") or [],
    }

    ev = cert.get("evaluation")
    if isinstance(ev, dict) and ev.get("verdict"):
        spec = (cert.get("experiment") or {}).get("spec") or {}
        strength = ev.get("evidence_strength") or {}
        if not out["trust"]["trust_posture"]:
            out["trust"] = {
                "trust_tier": ", ".join(strength.get("trust_tiers") or []) or None,
                "trust_posture": strength.get("weakest_posture"),
                "claim_types": strength.get("claim_types"),
                "source": "weakest repetition (evaluation.evidence_strength)",
            }
        out["experiment"] = {
            "title": spec.get("title"),
            "verdict": ev.get("verdict"),
            "verdict_recomputes": (v.get("outcome_checks") or {}).get("verdict_recomputes"),
            "preregistered_predicates": [
                {k: p.get(k) for k in ("metric", "op", "comparison", "threshold")} for p in spec.get("predicates") or []
            ],
            "measured_deltas_pct": [
                {"metric": c.get("metric"), "comparison": c.get("comparison"),
                 "point": _pct(c.get("point_delta")) if c.get("comparison") == "relative" else c.get("point_delta"),
                 "ci95": [_pct(c.get("ci_low")), _pct(c.get("ci_high"))] if c.get("comparison") == "relative"
                 else [c.get("ci_low"), c.get("ci_high")]}
                for c in ev.get("comparisons") or []
            ],
            "repetitions": len(cert.get("repetitions") or []),
            "evidence_strength": (ev.get("evidence_strength") or {}).get("summary"),
            "what_it_proves": (ev.get("scope") or {}).get("proves"),
            "what_it_does_not_prove": (ev.get("scope") or {}).get("does_not_prove"),
        }
    else:
        energy = cert.get("energy") or {}
        verification = cert.get("verification") or {}
        out["measurement"] = {
            "claim_type": cert.get("claim_type") or verification.get("claim_type"),
            "caveat": verification.get("caveat"),
            "independent_verification": verification.get("independent_verification"),
            "hardware": cert.get("hardware"),
            "model_id": cert.get("model_id"),
            "gpu_energy_wh": energy.get("gpu_energy_wh"),
            "total_energy_wh": energy.get("total_energy_wh"),
            "average_power_w": energy.get("average_power_w"),
            "peak_power_w": energy.get("peak_power_w"),
            "tokens_output": cert.get("tokens_output"),
            "uwh_per_token": cert.get("uwh_per_token"),
            "measurement_window": cert.get("measurement_window"),
        }
    return out, False


def _result(req_id, result):
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _error(req_id, code, message):
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def handle(msg):
    method, req_id = msg.get("method"), msg.get("id")
    if req_id is None:
        return None  # notification
    if method == "initialize":
        proto = (msg.get("params") or {}).get("protocolVersion") or "2025-06-18"
        return _result(req_id, {
            "protocolVersion": proto,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "serial-alice", "version": VERSION},
        })
    if method == "ping":
        return _result(req_id, {})
    if method == "tools/list":
        return _result(req_id, {"tools": TOOLS})
    if method == "tools/call":
        params = msg.get("params") or {}
        if params.get("name") != "verify_certificate":
            return _error(req_id, -32602, f"Unknown tool: {params.get('name')}")
        data, is_error = verify_certificate((params.get("arguments") or {}).get("certificate_id"))
        return _result(req_id, {
            "content": [{"type": "text", "text": json.dumps(data, indent=2, ensure_ascii=False)}],
            "structuredContent": data,
            "isError": is_error,
        })
    return _error(req_id, -32601, f"Method not found: {method}")


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            reply = _error(None, -32700, "Parse error")
        else:
            try:
                reply = handle(msg)
            except Exception as e:  # never crash the server on one bad request
                reply = _error(msg.get("id"), -32603, f"Internal error: {e}")
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
