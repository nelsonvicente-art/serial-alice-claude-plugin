# Serial Alice plugin for Claude

Verify Serial Alice energy certificates from Claude, and get a plain-language account of what each one proves and what it does not.

Serial Alice issues signed certificates for the energy used by AI workloads on GPUs: measurements (energy, power, energy per token) and pre-registered experiments (for example, "does this power limit save at least 3% energy per token?"). Each certificate is signed with Ed25519 and a post-quantum ML-DSA-65 signature, batched in a Merkle tree, anchored on Polygon and recorded in a public transparency log. Anyone can check it without trusting Serial Alice.

## What it adds

- **MCP server `serial-alice`** with one read-only tool, `verify_certificate`: given an id such as `sa-3876e944848e46619273269a5577f7b9`, it returns the result of every check (hash, both signatures, Merkle batch, Polygon anchor, transparency log), the signing-key custody, the trust tier, and what the certificate claims, including its caveat.
- The checks are computed by Serial Alice's public verification service. To check without relying on that service, use the Polygon transaction link the tool returns.
- **Skill `verify-energy-certificate`**: tells Claude how to present the result without overstating it (a self-reported measurement is not an independent one; an inconclusive verdict is not a saving).

## Data and network use

- The tool only sends the certificate id you ask about, in HTTPS GET requests to `https://api.serialalice.pt` (`/v2/certificates/<id>/verify` and `/v2/ct-log/verify/<id>`).
- No API key, account or personal data is needed or sent. Nothing is written to disk. No other host is contacted.
- The server is a single Python file using only the standard library (`servers/serial_alice_mcp.py`), so nothing is installed.

## Requirements

- Claude Code (or Claude Cowork running on your computer), and Python 3.10 or newer available as `python3`.

## Install

In Claude Code:

```
/plugin install serial-alice --marketplace nelsonvicente-art/serial-alice-claude-plugin
```

## Try it

Ask Claude: "Verify the Serial Alice certificate sa-3876e944848e46619273269a5577f7b9 and tell me what it proves."

## License

Apache License 2.0. See `LICENSE`.

Produced by Serial Alice.
