# Independent uPyStore client

[返回安装入口](../README.md) · 独立 uPyStore 1.1.5 为未发布源码，以下保留历史版本说明。

uPyStore 1.1.4 (`com.freakstudio.upystore`) reuses the official MicroPythonOS
AppStore interface and management flows as an independently installed app.
The official `com.micropythonos.appstore` remains the BadgeHub client. No board,
firmware, framework or built-in AppStore source is changed by this branch.

The independent client retains lists, downloaded/fallback icons, categories,
Installed/Updates, descriptions, installed/published versions, Open, Uninstall,
individual updates, Update All, settings and boot-service notifications. Its
foreground and background requests use uPyStore; background update checks do
not inherit a foreground search query. Searching does not clear pending
updates or request another full background catalog.

App-local `upystore_` modules, preferences, receipts, request queue, update
manager and notification identity are separate from the official store.
Installed-app metadata is copied before it is enriched for this storefront.
Update notifications have a manifest-declared app-owned action/data route so
the Updates destination survives dispatch and notification persistence.

Whole-package installation requires published size/SHA256, safe archive paths,
matching identity/version and a declared launcher with a syntactically valid
Python entry or a compatible MPY header. Validated files are promoted from
staging with rollback. Old helper modules are invalidated before reopening.
Runtime dependencies and successful launch are verified separately.

Installation and reproduction:
https://github.com/FreakStudioCN/MicroPythonOS/blob/feature/upystore-app/internal_filesystem/apps/com.freakstudio.upystore/README.md

Hardware results and evidence boundaries:
https://github.com/FreakStudioCN/MicroPythonOS/blob/feature/upystore-app/docs/test-results/upystore-standalone-2026-11-20.md

The early simplified prototype and the November 19 built-in-store integration
remain historical branches. This branch replaces the prototype's application
identity with the fuller official-store-derived implementation. Tested source
snapshots, intermediate MPKs and original logs are retained in the evidence
archive; earlier videos retain their original version labels.

Upstream discussion:
https://github.com/MicroPythonOS/MicroPythonOS/issues/207

The former shared integration was merged as official PR #415. This separate
application is not a new official PR. Organization-branch commits,
public app-store publication, official PR submission and official merge are
separate states. The initial delivery did not publish the app; the BadgeHub release completed on 2026-12-01 is recorded below. No new official OS PR was opened.

## Reviewed-fix refresh (2026-11-30)

PR #415 async/extent extraction, guarded progress callbacks and failed-detail retry behavior are reused. Older firmware uses the framework installer fallback. Built-in AppStore files, settings and original receipts were preserved on D-Shell.

Current results: docs/test-results/upystore-standalone-2026-11-30.md

Historical BadgeHub preparation: docs/releases/upystore-1.1.1/README.md (superseded by 1.1.4).

## Update-list and uninstall-race repairs

Use the 1.1.4 package in docs/releases/upystore-1.1.4/. Version 1.1.1 is historical.
Search/offline/initial renders no longer replace the complete pending-update registry. Update-only installation checks actual installed files immediately before promotion. Waiting/error states and pending update actions survive foreground rendering and Activity resume.

Current results: docs/test-results/upystore-repair-2026-11-30.md

## BadgeHub publication (2026-12-01)

uPyStore 1.1.4 is published as revision 1:
https://badgehub.eu/page/project/com.freakstudio.upystore

Public package integrity and D-Shell installation through the existing AppStore BadgeHub backend, Open and return were verified. The original store files and preferences were preserved. This is app distribution, not a new OS PR or an all-app/OTA acceptance.

Results and reproduction: docs/test-results/upystore-badgehub-2026-12-01.md

On the existing AppStore, select BadgeHub, refresh/search for uPyStore, open its details, install and then choose Open. The published app uses upystore.io independently.
