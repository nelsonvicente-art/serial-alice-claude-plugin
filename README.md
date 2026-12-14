# Serial Alice for Claude

**Someone shows you an AI energy saving. Can you check it in ten seconds?**

[![Licence: Apache 2.0](https://img.shields.io/badge/licence-Apache%202.0-blue)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-8a63ff)](https://code.claude.com/docs/en/plugins)
[![MCP: remote, read-only](https://img.shields.io/badge/MCP-remote%2C%20read--only-0a7)](#data-and-network-use)
[![No API key](https://img.shields.io/badge/API%20key-not%20needed-informational)](#data-and-network-use)

English · [Português](README.pt.md)

Serial Alice issues signed certificates for the energy used by AI workloads on GPUs: measurements (energy, power, energy per token) and pre-registered experiments ("does this power limit save at least 3% energy per token?"). This plugin lets anyone ask Claude to verify one, and get a plain answer on what it proves and what it does not.

```
/plugin install serial-alice --marketplace nelsonvicente-art/serial-alice-claude-plugin
```

Then ask: *"Verify the Serial Alice certificate sa-3876e944848e46619273269a5577f7b9 and tell me what it proves."*

## What you get

<img src="docs/assets/example.png" width="720" alt="Claude verifying a real Serial Alice certificate: all checks pass, -5.4% energy per token, and what it does not prove">

For every certificate, Claude reports:

- **Integrity.** Hash, Ed25519 signature, post-quantum ML-DSA-65 signature, Merkle batch, Polygon anchor and inclusion in the public transparency log, each with its own result.
- **Who could have signed it.** Where the signing keys live (for example, inside a trusted execution environment) and whether the issuer could forge them.
- **What it claims.** The measured energy and power, or the verdict of a pre-registered experiment with its thresholds and 95% confidence intervals.
- **What it does not prove.** The claim type and its caveat, quoted as signed. A self-reported measurement is not presented as independent, and an inconclusive verdict is not presented as a saving.
- **Where to check it yourself.** The certificate page and the Polygon transaction.

## Why it matters

| | A typical efficiency claim | A Serial Alice certificate, checked with this plugin |
|---|---|---|
| Evidence | A slide or a blog post | A signed record of the measurement or experiment |
| When the rules were set | Usually after the test | Thresholds signed before the first run (experiments) |
| Tampering | Hard to tell | Any change breaks the signatures; the batch root is on Polygon |
| Limits | Rarely stated | The caveat travels with the certificate and Claude repeats it |
| Who can check | Whoever trusts the vendor | Anyone, in a chat |

## What is in the plugin

| Component | What it does |
|---|---|
| MCP server `serial-alice` | Remote, at `https://api.serialalice.pt/mcp`. One read-only tool, `verify_certificate`. |
| Skill `verify-energy-certificate` | Tells Claude how to present the result without overstating it. |

The plugin itself contains no code: only the skill, the server address and this documentation.

## Data and network use

- Claude sends only the certificate id you ask about to `https://api.serialalice.pt/mcp`.
- No API key, account or personal data is needed or sent. The server is read-only: it writes nothing and keeps no session.
- The checks are computed by Serial Alice's public verification service, the same one behind `/v2/certificates/<id>/verify`. To check without relying on Serial Alice, open the Polygon transaction the tool returns.

Privacy policy: https://serialalice.pt/privacy

## Limits

- It verifies Serial Alice certificates only. It does not measure anything on your machine.
- A valid certificate proves the record was not changed after it was issued. How strong the measurement itself is depends on its trust tier and caveat, which the plugin always shows.

## License

Apache License 2.0. See [LICENSE](LICENSE).

Produced by Serial Alice.
