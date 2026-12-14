---
name: verify-energy-certificate
description: Use when the user shares a Serial Alice certificate id (sa- followed by 32 hex characters) or a Serial Alice certificate link, or asks whether an AI energy, power-saving or GPU efficiency claim backed by Serial Alice can be trusted. Verifies the certificate and explains in plain language what it proves and what it does not.
---

# Verify a Serial Alice energy certificate

1. Extract the certificate id. It looks like `sa-` followed by 32 lowercase hex characters, for example from a link such as `.../v2/certificates/sa-.../view`.
2. Call the `verify_certificate` tool of the `serial-alice` MCP server with that id.
3. Report the result in this order, briefly:
   - **Valid or not.** `overall_valid`, then the individual checks: hash, Ed25519 signature, post-quantum (ML-DSA) signature, Merkle batch, Polygon anchor status, transparency-log inclusion. If any check is false or missing, say which one and do not call the certificate valid.
   - **What it claims.** For a measurement: hardware, model, GPU energy (Wh), average and peak power, energy per token if present. For an experiment: the title, the verdict (SUPPORTED, NOT_SUPPORTED or INCONCLUSIVE), the pre-registered thresholds and the measured differences with their 95% confidence intervals.
   - **How strong the evidence is.** Quote `claim_type` and the `caveat` text as given. Explain `trust_tier` and `trust_posture` (for example, "hardware_measured" with "self_reported" means the energy came from the GPU's own counter, as reported by the submitting agent, and was not independently corroborated). For experiments, list `what_it_does_not_prove`.
   - **Where to check it yourself.** Give the `view_url` and, if present, the `anchor_explorer_url`.

## Rules

- Never upgrade a claim. `operator_declared` is a declaration, not a measurement. `self_reported` is not independent verification. An INCONCLUSIVE or NOT_SUPPORTED verdict is not a saving.
- A valid signature proves the certificate was not changed after it was issued. It does not by itself prove that the measured system behaves the same elsewhere: say so when the user generalises.
- The checks come from Serial Alice's public verification service. If the user needs a check that does not rely on Serial Alice, point to the Polygon transaction (`anchor_explorer_url`).
- Do not invent fields that the tool did not return. If the tool returns an error, report the error.
