# Bob US Election

An educational webcomic starring Bob (from anglaisb2.com) explaining the US presidential election system, built for a French 1ère AMC (Anglais Monde Contemporain) class.

Live site: https://niconoilhan.github.io/bob-us-election/

Design spec: [`docs/superpowers/specs/2026-08-08-bob-us-election-design.md`](docs/superpowers/specs/2026-08-08-bob-us-election-design.md)
Implementation plan: [`docs/superpowers/plans/2026-08-08-bob-us-election-implementation.md`](docs/superpowers/plans/2026-08-08-bob-us-election-implementation.md)

## Known limitations

- `ch5-inauguration.jpg` was hand-picked from Pexels search results rather than the automatic top hit (the default query kept returning the Lincoln Memorial instead of the Capitol) — re-running `scripts/fetch_images.py` from scratch would not reproduce this exact file.
- True mobile-viewport (≈390px) rendering has not been verified with real device emulation — local tooling on this machine could not force a narrow headless viewport. The CSS uses relative units and `max-width` containers throughout and no overflow was found up to 500px in testing, but a manual check on an actual phone is recommended before classroom use.
- `ch5-flag-handshake.jpg` (Chapter 5) shows both an EU and a US flag, reading more as an international meeting than a purely domestic transfer of power — acceptable but not an ideal match.
