---
name: chiptabot-delivery
description: >-
  Apply the ChiptaBot technical specification when implementing or reviewing football ticket purchase, inventory and sector pricing, payment, reconciliation, refund, QR admission, or the Telegram buyer and operator interfaces in this project.
---

# ChiptaBot implementation

Open `docs/futbol-chipta-boti-tz.md` from the project root. Use its acceptance test IDs to verify changes. Treat launch settings listed as proposals there as configurable until agreed.

- Align OpenAPI states, the UI state matrix, and database transitions before implementing dependent changes. Use server-provided allowed actions and machine-readable errors.
- Distinguish checkout cutoff from provider resolution. Keep ambiguous or accepted payments tied to reserved inventory until provider rules permit release. Duplicate events must leave one purchase, one ticket per unit, and one associated financial entry per source event.
- Record real late or duplicate captures as financial exceptions. Compare the internal ledger, PSP transaction report, settlement, and bank statement as separate sources. Preserve prior entries when making corrections.
- Verify that admin, buyer, and scanner each enforce resource scope. For a scan with uncertain connectivity, show an unchecked status and retry against the server with the same operation ID.
- Before integration, check final states and recovery in Q01–Q17. Provide the test result and remaining provider, venue, or financial decisions to the coordinating agent.
