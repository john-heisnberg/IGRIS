# IGRIS — John
Derived from Argus by rootfaiyaz (Faiyaz Ahmad), https://github.com/rootfaiyaz/argus. Modification permission asserted by John; redistribution rights not independently verified.

Use Linux/WSL, Python 3.11+. Create a venv, activate it, run `pip install -e .`, then `python -m playwright install chromium`. On supported Linux distributions browser dependencies may require `python -m playwright install-deps chromium`. Kali compatibility is unverified. Start the existing local llama.cpp server as described in the UPSTREAM_REFERENCE.md and run `igris`. Do not configure remote backends for confidential work. Existing remote backend functionality remains available; this is not an enforced network sandbox.

Offline review: `python -m igris.ad_review evidence.txt --out reports`. Initial rules are deliberately limited to three explicit settings; missing/conflicting evidence is Not Assessed. Reports are static. No live model required for this command. New skills use the existing SKILL.md loader. The UPSTREAM_REFERENCE.md is retained for historical context; its Ego instructions and upstream benchmarks are not current IGRIS setup guidance.
