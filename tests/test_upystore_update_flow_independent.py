import asyncio
import sys
import unittest

sys.path.insert(0, 'apps/com.freakstudio.upystore')

from mpos import AppManager, Intent, NotificationManager, TaskManager
import upystore_app
import upystore_core
import upystore_source


class TestUpdates(unittest.TestCase):
    def setUp(self):
        asyncio.new_event_loop()
        self.saved = []
        self.replace(upystore_core.UPyStoreUpdateManager, '_instance', None)
        self.manager = upystore_core.UPyStoreUpdateManager.get_instance()
        self.replace(self.manager, '_notify_updates_available', lambda: None)
        self.replace(self.manager, '_clear_notification', lambda: None)

    def replace(self, owner, name, value):
        self.saved.append((owner, name, getattr(owner, name)))
        setattr(owner, name, value)

    def tearDown(self):
        for owner, name, original in reversed(self.saved):
            setattr(owner, name, original)

    def test_update_check_retains_revision_and_source(self):
        calls = []
        async def catalog(url):
            calls.append(url)
            return [{'slug': 'com.test.a', 'name': 'A', 'version': '1.0.0', 'revision': 2, '_store_source': 'upystore', '_store_slug': 'com-test-a'}]
        self.replace(upystore_source, 'fetch_updates', catalog)
        self.replace(upystore_core, 'update_available', lambda *args: True)
        asyncio.get_event_loop().run_until_complete(self.manager.check_for_updates(force=True))
        self.assertEqual(calls, ['https://upystore.io/app_index.json'])
        self.assertEqual(self.manager.current_state, 'updates_available')
        self.assertEqual(self.manager.updatable_apps[0]['revision'], 2)
        self.assertEqual(self.manager.updatable_apps[0]['_store_source'], 'upystore')

    def test_update_request_error_recovers_on_retry(self):
        async def failure(url):
            raise ValueError('unavailable package metadata')
        self.replace(upystore_source, 'fetch_updates', failure)
        asyncio.get_event_loop().run_until_complete(self.manager.check_for_updates(force=True))
        self.assertEqual(self.manager.current_state, 'error')
        self.assertFalse(self.manager._check_in_progress)
        async def success(url):
            return []
        upystore_source.fetch_updates = success
        asyncio.get_event_loop().run_until_complete(self.manager.check_for_updates(force=True))
        self.assertEqual(self.manager.current_state, 'no_updates')

    def test_notification_launches_independent_updates_page(self):
        self.manager.updatable_apps = [{'fullname': 'com.test.a'}]
        self.replace(self.manager, '_update_notifications_enabled', lambda: True)
        notifications = []
        self.replace(NotificationManager, 'notify', notifications.append)
        upystore_core.UPyStoreUpdateManager._notify_updates_available(self.manager)
        self.assertEqual(len(notifications), 1)
        notification = notifications[0]
        self.assertEqual(notification.notification_id, 'upystore.updates_available')
        self.assertEqual(notification.app_fullname, 'com.freakstudio.upystore')
        self.assertEqual(notification.intent.app_fullname, 'com.freakstudio.upystore')
        self.assertEqual(notification.intent.extras['category'], 'Updates')

    def test_update_all_is_sequential_and_rechecks_after_refresh(self):
        store = upystore_app.UPyStore()
        store._has_foreground = False
        events = []
        async def install(app, **kwargs):
            events.append(app['fullname'])
            await TaskManager.sleep_ms(0)
        self.replace(upystore_app, 'install_package', install)
        self.replace(upystore_app, "update_available", lambda *args: True)
        self.replace(AppManager, 'refresh_apps', lambda: events.append('refresh'))
        self.replace(self.manager, 'check_for_updates_now', lambda: events.append('recheck'))
        apps = [{'fullname': name, 'download_url': 'https://upystore.io/package.mpk'} for name in ('com.test.a', 'com.test.b')]
        asyncio.get_event_loop().run_until_complete(store._run_update_all(apps))
        self.assertEqual(events, ['com.test.a', 'com.test.b', 'refresh', 'recheck'])
        self.assertFalse(store._batch_updating)

    def test_persisted_notification_dispatch_preserves_updates_category(self):
        from mpos import Notification
        self.manager.updatable_apps = [{'fullname': 'com.test.a'}]
        self.replace(self.manager, '_update_notifications_enabled', lambda: True)
        notifications = []
        self.replace(NotificationManager, 'notify', notifications.append)
        upystore_core.UPyStoreUpdateManager._notify_updates_available(self.manager)
        notification = Notification.from_persisted_dict(notifications[0].to_persisted_dict())
        AppManager.refresh_apps()
        calls = []
        self.replace(AppManager, 'start_app', lambda fullname, intent=None, **kwargs: calls.append((fullname, intent)) or True)
        self.assertTrue(NotificationManager._dispatch_intent(notification))
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], 'com.freakstudio.upystore')
        self.assertIsNotNone(calls[0][1])
        self.assertEqual(calls[0][1].extras['category'], 'Updates')

    def test_pause_detaches_only_own_callback(self):
        store = upystore_app.UPyStore()
        store._has_foreground = True
        store._stop_all_timers = lambda: None
        self.manager.set_state_callback(store._on_update_state_change)
        store.onPause(None)
        self.assertIsNone(self.manager._state_callback)
        self.assertFalse(self.manager.suppress_notifications)
        self.assertFalse(store.has_foreground())

    def test_settings_keep_icons_wip_and_notifications_without_backend_switch(self):
        store = upystore_app.UPyStore()
        store.appFullName = 'com.freakstudio.upystore'
        store.prefs = object()
        store._icon_pipeline = 'download'
        intents = []
        store.startActivity = intents.append
        store.settings_button_tap(None)
        settings = intents[0].extras['settings']
        keys = [setting['key'] for setting in settings]
        self.assertEqual(keys, ['store_query', 'icon_pipeline', 'hide_wip', 'update_notifications'])

    def test_search_does_not_clear_existing_updates_or_request_background_catalog(self):
        store = upystore_app.UPyStore()
        store._data_loaded = True
        self.manager.updatable_apps = [{'fullname': 'com.test.a'}]
        calls = []
        self.replace(self.manager, 'clear_updates_notification', lambda: calls.append('clear'))
        self.replace(self.manager, 'check_for_updates_now', lambda: calls.append('check'))
        store._store_source_changed('calculator')
        self.assertFalse(store._data_loaded)
        self.assertEqual(self.manager.updatable_apps, [{'fullname': 'com.test.a'}])
        self.assertEqual(calls, [])

    def test_category_options_include_installed_updates_and_catalog_categories(self):
        import lvgl as lv
        from mpos import App
        store = upystore_app.UPyStore()
        store._has_foreground = True
        store._hide_wip = True
        store._wip_apps = []
        store._selected_category = 'All'
        store.apps = [App(name='A', fullname='com.test.a', category='utilities', load_icons=False)]
        screen = lv.obj()
        store.category_dropdown = lv.dropdown(screen)
        try:
            store._update_category_dropdown()
            self.assertIn('Installed', store._category_options)
            self.assertIn('Updates', store._category_options)
            self.assertTrue(any('utilities' in value.lower() for value in store._category_options))
        finally:
            screen.delete()

    def _pending_row(self, fullname):
        return {"fullname": fullname, "version": "2.0.0", "name": fullname, "revision": 2,
                "download_url": "https://upystore.io/api/v1/apps/" + fullname + "/download",
                "_store_source": "upystore", "_store_slug": fullname.replace(".", "-")}

    def _real_store(self):
        import lvgl as lv
        from mpos import App
        store = upystore_app.UPyStore()
        store.appFullName = "com.freakstudio.upystore"
        store.intent = Intent().putExtra("category", "Updates")
        store.setContentView = lambda screen: None
        store.onCreate()
        store._has_foreground = True
        store._icon_pipeline = "none"
        store._show_scan_message = lambda *args: None
        installed = [App(name=name, fullname="com.test." + name.lower(), version="1.0.0",
                         installed_path="apps/com.test." + name.lower(), load_icons=False) for name in ("A", "B")]
        self.replace(AppManager, "get_app_list", lambda: installed)
        self.replace(upystore_core, "update_available", lambda *args: True)
        self.replace(upystore_app, "update_available", lambda *args: True)
        self.manager.updatable_apps = [self._pending_row("com.test.a"), self._pending_row("com.test.b")]
        self.manager.current_state = "updates_available"
        return store, installed

    def _dispose_store(self, store):
        store._has_foreground = False
        store.onDestroy(None)

    def test_real_initial_installed_render_preserves_pending_updates(self):
        store, installed = self._real_store()
        try:
            store.apps = installed
            store.create_apps_list()
            self.assertEqual(len(self.manager.updatable_apps), 2)
            self.assertEqual(len(store._displayed_apps), 2)
            self.assertEqual(store.update_all_label.get_text(), "Update 2 Apps")
        finally:
            self._dispose_store(store)

    def test_real_search_refresh_and_update_all_keep_unmatched_updates(self):
        store, installed = self._real_store()
        async def partial_catalog(url):
            return [{"slug": "com.test.a", "fullname": "com.test.a", "name": "A", "version": "2.0.0",
                     "revision": 2, "_store_source": "upystore", "_store_slug": "com-test-a"}]
        self.replace(upystore_source, "fetch_index", partial_catalog)
        tasks = []
        store._run_update_all = lambda rows: list(rows)
        self.replace(TaskManager, "create_task", tasks.append)
        try:
            asyncio.get_event_loop().run_until_complete(store.download_app_index(upystore_source.index_url()))
            self.assertEqual(sorted(row["fullname"] for row in self.manager.updatable_apps), ["com.test.a", "com.test.b"])
            store._update_all_click(None)
            self.assertEqual(sorted(row["fullname"] for row in tasks[-1]), ["com.test.a", "com.test.b"])
        finally:
            self._dispose_store(store)

    def test_real_offline_refresh_preserves_pending_updates(self):
        store, installed = self._real_store()
        async def offline(url):
            raise OSError("offline fixture")
        self.replace(upystore_source, "fetch_index", offline)
        try:
            asyncio.get_event_loop().run_until_complete(store.download_app_index(upystore_source.index_url()))
            self.assertTrue(store._catalog_error)
            self.assertEqual(len(self.manager.updatable_apps), 2)
            self.assertEqual(store.update_all_label.get_text(), "Update 2 Apps")
        finally:
            self._dispose_store(store)

    def test_partial_metadata_adds_an_update_without_removing_an_unseen_one(self):
        self.manager.updatable_apps = [self._pending_row("com.test.b")]
        self.replace(upystore_core, "update_available", lambda *args: True)
        app = type("App", (), {"fullname": "com.test.a", "installed_path": "apps/com.test.a",
            "_remote_version": "2.0.0", "version": "1.0.0", "name": "A", "download_url": "https://upystore.io/a",
            "revision": 2, "_store_source": "upystore", "_store_slug": "com-test-a"})()
        rows = self.manager.merge_catalog_updates([app])
        self.assertEqual(sorted(row["fullname"] for row in rows), ["com.test.a", "com.test.b"])

    def test_removed_app_is_pruned_from_cached_pending_updates(self):
        self.manager.updatable_apps = [self._pending_row("com.test.a"), self._pending_row("com.test.b")]
        self.replace(upystore_core, "update_available", lambda fullname, *args: fullname == "com.test.a")
        rows = self.manager.merge_catalog_updates([])
        self.assertEqual([row["fullname"] for row in rows], ["com.test.a"])

    def test_batch_rechecks_app_removed_between_installs(self):
        store = upystore_app.UPyStore()
        store._has_foreground = False
        events = []
        available = {"com.test.a", "com.test.b"}
        async def install(row, **kwargs):
            events.append(row["fullname"])
            available.discard("com.test.b")
            await TaskManager.sleep_ms(0)
        self.replace(upystore_app, "install_package", install)
        self.replace(upystore_app, "update_available", lambda fullname, *args: fullname in available)
        self.replace(AppManager, "refresh_apps", lambda: None)
        self.replace(self.manager, "check_for_updates_now", lambda: None)
        rows = [self._pending_row("com.test.a"), self._pending_row("com.test.b")]
        asyncio.get_event_loop().run_until_complete(store._run_update_all(rows))
        self.assertEqual(events, ["com.test.a"])

    def test_batch_rechecks_install_after_awaiting_details(self):
        store = upystore_app.UPyStore()
        store._has_foreground = False
        events = []
        available = [True]
        async def details(*args):
            available[0] = False
            return {"download_url": "https://upystore.io/package.mpk"}
        async def install(row, **kwargs):
            events.append(row["fullname"])
        self.replace(upystore_source, "fetch_details", details)
        self.replace(upystore_app, "install_package", install)
        self.replace(upystore_app, "update_available", lambda *args: available[0])
        self.replace(AppManager, "refresh_apps", lambda: None)
        self.replace(self.manager, "check_for_updates_now", lambda: None)
        row = self._pending_row("com.test.a")
        row["download_url"] = None
        asyncio.get_event_loop().run_until_complete(store._run_update_all([row]))
        self.assertEqual(events, [])

    def test_foreground_reconciliation_does_not_reenter_render_callback(self):
        store, installed = self._real_store()
        callbacks = []
        self.manager.set_state_callback(callbacks.append)
        try:
            store.apps = installed
            store.create_apps_list()
            self.assertEqual(callbacks, [])
            self.assertEqual(self.manager.current_state, "updates_available")
        finally:
            self.manager.clear_state_callback()
            self._dispose_store(store)

    def test_partial_catalog_keeps_reconnect_eligible_states(self):
        from upystore_core import UPyStoreUpdateState
        self.replace(upystore_core, "update_available", lambda *args: False)
        tasks = []
        self.replace(TaskManager, "create_task", tasks.append)
        for state in (UPyStoreUpdateState.IDLE, UPyStoreUpdateState.WAITING_WIFI, UPyStoreUpdateState.ERROR):
            self.manager.current_state = state
            self.manager.updatable_apps = []
            self.manager.merge_catalog_updates([])
            self.assertEqual(self.manager.current_state, state)
            before = len(tasks)
            self.manager._network_changed(True)
            self.assertEqual(len(tasks), before + 1)

    def test_resume_keeps_pending_update_banner_when_background_checks_are_disabled(self):
        import lvgl as lv
        from upystore_core import UPyStoreUpdateState
        store, installed = self._real_store()
        self.replace(self.manager, "_update_notifications_enabled", lambda: False)
        try:
            store.apps = installed
            store._data_loaded = True
            store.create_apps_list()
            for state in (UPyStoreUpdateState.IDLE, UPyStoreUpdateState.WAITING_WIFI, UPyStoreUpdateState.ERROR):
                self.manager.current_state = state
                store.onPause(store.main_screen)
                store.onResume(store.main_screen)
                self.assertFalse(store.update_all_button.has_flag(lv.obj.FLAG.HIDDEN))
                self.assertEqual(store.update_all_label.get_text(), "Update 2 Apps")
                self.assertEqual(self.manager.current_state, state)
        finally:
            store.onPause(store.main_screen)
            self._dispose_store(store)






if __name__ == '__main__':
    unittest.main()
