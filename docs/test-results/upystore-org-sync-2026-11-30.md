# Independent uPyStore: organization fork synchronization (2026-11-30)

The organization main was fast-forwarded from 311f9790ca51e2d15240c32563fb8bb5db4c482e to official main c94049cd905368faa4b68b997789f2aff9449016 (86 commits). The previous organization main is retained in backup/org-main-before-upystore-20261130. The feature branch was backed up locally as backup/upystore-app-before-main-sync-20261130, with a Git bundle, before merging official main. Existing app commits and evidence are preserved.

The merge required no manual conflict resolution. Independent app files are byte-identical to the same-day tested ac83ac0a snapshot, including the 1.1.1 MPK inputs. Built-in AppStore and framework sources match official main exactly. A former regular-app entry was removed from OS CHANGELOG to comply with the updated AGENTS.md rule; the independent release notes remain in docs/releases/upystore-1.1.1/.

After synchronization, 49 CPython tests, 29 native MicroPython tests (15 install safety, 5 coexistence, 9 update flow) and project make lint passed. Native tests use the latest Python framework export and the existing Unix interpreter, not a newly built firmware. The same-day 26 D-Shell checks and user confirmation remain valid for the unchanged app artifact; a complete latest-OS firmware flash has not been performed or claimed.

The unmodified new version-check script reports None on Windows because it passes native backslashes to git show revision:path. The recorded host path-normalization review changes only that lookup path and confirms version 1.1.1 with no pending app-source changes. The upstream script is unmodified. Earlier auxiliary API-index/Pylint observations remain documented; this does not claim every auxiliary checker is clean.

- Existing device results: docs/test-results/upystore-standalone-2026-11-30.md
- Integration test evidence: docs/test-results/evidence/upystore-org-sync-20261130.zip
- BadgeHub candidate: docs/releases/upystore-1.1.1/ (prepared, not published)
- Package SHA256: 73f69db25006390af1809bb3bde0235257f68863b70e406d22b48387b2ea5337

Organization-fork synchronization, merging the independent app into the organization main, official upstream acceptance, and public BadgeHub publication are separate events. This operation authorizes the first two; it does not submit a new official PR or publish a release.
