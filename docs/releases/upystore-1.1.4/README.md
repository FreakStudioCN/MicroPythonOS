# uPyStore 1.1.4 on BadgeHub

Published on 2026-12-01 as BadgeHub revision 1, with publisher FreakStudio and badge `mpos_api_0`:

https://badgehub.eu/page/project/com.freakstudio.upystore

The public API, API-0 catalog entry, downloaded MPK, two screenshots and icon were checked after publication. The MPK and screenshots match the tested local artifacts byte for byte; the server-generated icon matches the original pixels. This is not a new official OS PR.

This supersedes the 1.1.1 candidate; intermediate 1.1.2/1.1.3 packages remain in test evidence and are not release recommendations. The local r3 and version-named MPKs are byte-identical; r3 is not a server-assigned published revision.

The package preserves the official-store-derived UI, independent identity/service/settings and strict size/SHA256, path/launcher, staging/rollback and cache checks. It repairs pending-update loss, stale-receipt reinstalls, removal during asynchronous install, reconnect state loss and hidden Update All on return. Built-in AppStore and framework files are unchanged by this repair.

Source: https://github.com/FreakStudioCN/MicroPythonOS/commit/8f80cd9640a6fb9e34be2780371d0ff7f8c42e30
Repair PR: https://github.com/FreakStudioCN/MicroPythonOS/pull/4
Device/runtime results: ../../test-results/upystore-repair-2026-11-30.md

The attached screenshots are real device framebuffer captures, not camera photos or a new video. Publication and device installation are separate checks; see the dated publication report for the final device result and any failed/recovered attempts.

Publication and device verification:
../../test-results/upystore-badgehub-2026-12-01.md

Public details:
https://badgehub.eu/api/v3/projects/com.freakstudio.upystore

Public MPK:
https://badgehub.eu/api/v3/projects/com.freakstudio.upystore/rev1/files/com.freakstudio.upystore_1.1.4.mpk

Publishing requirements: https://docs.micropythonos.com/apps/badgehub/
https://docs.micropythonos.com/apps/publishing-apps/
