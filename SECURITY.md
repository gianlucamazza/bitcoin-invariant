# Security

This is a research model, not production software. It must never be used to secure real funds.

- The code never handles real private keys, never connects to the Bitcoin network, and uses
  synthetic data only.
- Hashes in `commitments/` are SHA-256 tagged hashes used for identity/commitment modelling;
  no signature scheme is implemented, and "authorization" in the model is abstract.
- If you find a flaw in a *claim* (a proof, a counterexample, a misattributed citation), please
  open an issue or contact the author privately; research errata are treated as security issues
  of the knowledge base.
