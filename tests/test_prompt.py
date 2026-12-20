"""Run with python -m unittest discover -s tests in a Hermes environment."""

import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from hermes_cli.plugins import PluginContext, PluginManager, PluginManifest
from hermes_constants import reset_hermes_home_override, set_hermes_home_override

spec = importlib.util.spec_from_file_location(
    "temper_ontology", Path(__file__).resolve().parents[1] / "__init__.py"
)
plugin = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin)


class PromptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.path = self.home / "memories" / "ONTOLOGY.yaml"
        self.path.parent.mkdir()
        self.enterContext(patch.dict(os.environ, TEMPER_ONTOLOGY_PATH=""))
        self.addCleanup(reset_hermes_home_override, set_hermes_home_override(self.home))
        self.manager = PluginManager()
        plugin.register(PluginContext(PluginManifest(name="temper-ontology"), self.manager))

    def render(self):
        return [s.content for s in self.manager.render_system_prompt_sections({})]

    def test_reload_after_creation_edit_and_removal(self):
        self.assertEqual(self.render(), [])
        self.path.write_text("work: {done: reviewed}")
        self.assertIn("done: reviewed", self.render()[0])
        self.path.write_text("work: {done: published}")
        self.assertIn("done: published", self.render()[0])
        self.path.unlink()
        self.assertEqual(self.render(), [])

    def test_profile_and_explicit_override_at_render_time(self):
        self.path.write_text("work: {done: first}")
        other = self.home / "other"
        (other / "memories").mkdir(parents=True)
        (other / "memories" / self.path.name).write_text("work: {done: second}")
        self.addCleanup(reset_hermes_home_override, set_hermes_home_override(other))
        self.assertIn("done: second", self.render()[0])
        os.environ["TEMPER_ONTOLOGY_PATH"] = str(self.path)
        self.assertIn("done: first", self.render()[0])

    def test_complete_section_or_nothing(self):
        self.path.write_text("work: {done: x}")
        padding = "x" * (4000 - len(self.render()[0]))
        self.path.write_text("work: {done: x" + padding + "}")
        self.assertEqual(len(self.render()[0]), 4000)
        self.path.write_text("work: {done: xx" + padding + "}")
        self.assertEqual(self.render(), [])

    def test_invalid_yaml_is_skipped(self):
        self.path.write_text("work: [")
        self.assertEqual(self.render(), [])
