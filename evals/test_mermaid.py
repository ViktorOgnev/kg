import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills/hm-orchestrator/scripts/hm_map_to_mermaid.py"
)
build_mermaid = runpy.run_path(str(SCRIPT))["build_mermaid"]


def example_map():
    return {
        "goal": {
            "id": "g1",
            "name": "Упростить вход",
            "metrics": [{"id": "m1", "name": "Activation%", "target": "50%"}],
        },
        "subjects": [{"id": "s1", "name": "Новые пользователи"}],
        "hypotheses": [
            {"id": "h1", "linkage": "via_subject", "subject_ref": "s1"},
            {
                "id": "h2",
                "linkage": "direct",
                "goal_ref": "g1",
                "subject_ref": None,
                "then_metrics_impact": [{"metric": "Activation%"}],
                "priority": "high",
            },
        ],
        "tasks": [{"id": "t1", "linked_hypothesis": "h2"}],
    }


class MermaidTest(unittest.TestCase):
    def test_links_and_default_dagre(self):
        source = build_mermaid(example_map())
        self.assertIn('"layout": "dagre"', source)
        self.assertIn("h1 --> s1\n", source)
        self.assertIn("s1 --> g1\n", source)
        self.assertIn("h2 --> g1\n", source)
        self.assertIn("t1 --> h2\n", source)
        self.assertNotIn("h1 --> g1\n", source)
        self.assertNotIn("h2 --> m1\n", source)
        self.assertIn("тогда влияет на: Activation%", source)

    def test_elk_and_metric_arrows(self):
        data = example_map()
        data["topology"] = {"layout_engine": "elk", "link_mode": "arrows"}
        source = build_mermaid(data)
        self.assertIn("\n  layout: elk\n", source)
        self.assertIn("h2 --> g1\n", source)
        self.assertIn("h2 --> m1\n", source)

    def test_legacy_direct_goal_reference_by_name(self):
        data = example_map()
        data["hypotheses"][1] = {"goal_ref": data["goal"]["name"]}
        self.assertIn("h2 --> g1\n", build_mermaid(data))
        data["hypotheses"][1]["goal_ref"] = "другая цель"
        self.assertNotIn("h2 --> g1\n", build_mermaid(data))

    def test_cli_writes_repeatable_output_and_preserves_input(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            map_path = root / ".hm/map.json"
            map_path.parent.mkdir()
            original = json.dumps(example_map(), ensure_ascii=False)
            map_path.write_text(original, encoding="utf-8")
            output_path = root / "hm/map.mmd"

            for _ in range(2):
                subprocess.run(
                    [sys.executable, str(SCRIPT)], cwd=root, check=True,
                    capture_output=True, text=True,
                )
                self.assertEqual(
                    output_path.read_text(encoding="utf-8"), build_mermaid(example_map())
                )
                self.assertEqual(map_path.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
