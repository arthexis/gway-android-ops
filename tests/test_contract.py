"""Synthetic observations only. No connected device or Remote checkout."""
from hashlib import sha256
from pathlib import Path
import unittest

from gway_android_ops import android_navigation_model as nav
from gway_android_ops import android_ui_harness as ui


def tree(*nodes):
    return {"truncated": False, "elements": list(nodes)}


def button(**fields):
    return dict({"resource_id": "demo:id/action", "enabled": True,
                 "clickable": True, "bounds": "[2,4][10,12]"}, **fields)


class Contract(unittest.TestCase):
    def test_extraction_matches_reviewed_sources(self):
        # Replace byte locks with differential contract tests before divergence.
        for module, digest in (
            (nav, "e16b745b9c0b179e4780df3d789157c745820de0db6c03194dc08b3f628936b0"),
            (ui, "68079bf22d303a8ca88a016c58f0da0175e5a33359ba7d1226cdfa65f77e2dea"),
        ):
            self.assertEqual(sha256(Path(module.__file__).read_bytes()).hexdigest(), digest)

    def test_only_one_actionable_target(self):
        def resolve(snapshot):
            return ui.point(snapshot, "demo:id/action", width=12, height=12)
        self.assertEqual(resolve(tree(button())), (6, 8))
        for snapshot in (tree(), tree(button(), button()), tree(button(enabled=False)),
                         tree(button(clickable=False)), tree(button(bounds="[0,0][13,12]")),
                         dict(tree(button()), truncated=True)):
            with self.subTest(snapshot=snapshot), self.assertRaises(ui.UiTargetError):
                resolve(snapshot)

    def test_partial_tree_cannot_confirm_absence(self):
        for snapshot in (dict(tree(), truncated=True), tree(*([{}] * 101))):
            result = ui.poll(lambda: snapshot, resource_id="demo:id/action", state="absent")
            self.assertEqual(result, {"status": "unknown", "attempts": 1})
            self.assertEqual(nav.observe(snapshot)["status"], "incomplete")

    def test_bounded_wait(self):
        observations = iter([tree(), tree(button())])
        pauses = []
        result = ui.poll(lambda: next(observations), resource_id="demo:id/action",
                         state="enabled", wait=800, pause=pauses.append)
        self.assertEqual(result, {"status": "confirmed", "attempts": 2})
        self.assertEqual(pauses, [0.8])
        for duration in (-1, True, 801):
            with self.assertRaises(ui.UiTargetError):
                ui.wait_ms(duration)

    def test_advice_does_not_grant_execution(self):
        settings = tree(*[{"package": "com.android.settings", "text": label}
                          for label in ("Ajustes", "Pantalla")])
        self.assertEqual(nav.observe(settings)["screen"], "settings")
        self.assertEqual(len(nav.route("settings", "developer_options")), 3)
        self.assertIsNone(nav.transition_target(settings, "settings", "settings_search"))
        self.assertIsNone(nav.route("settings", "unknown"))

    def test_search_requires_fresh_focus(self):
        field = {"package": "com.android.settings.intelligence",
                 "resource_id": "com.android.settings.intelligence:id/search_src_text",
                 "enabled": True, "focused": True, "text": ""}
        def target(**changes):
            return nav.transition_target(tree(dict(field, **changes)),
                                         "settings_search", "settings_search_results")
        self.assertEqual(target(), ("text", {"value": "Permanecer activo"}))
        self.assertIsNone(target(focused=False))
        self.assertIsNone(target(enabled=False))
        self.assertIsNone(target(text="unrelated"))
