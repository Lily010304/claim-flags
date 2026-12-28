# claim-flags
Flags medical insurance claim lines for human review, each with a reason: duplicates, unbundled lab panels, repeats that come too soon, and providers priced far above peers.

Run: `python claim_flags.py` · Test: `python -m unittest`

Python standard library only. Codes, prices and intervals are made-up samples; real ones must come from the insurer's policy and clinical team. A flag is a reason to look, not a fraud verdict.
