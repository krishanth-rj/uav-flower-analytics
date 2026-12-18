import datetime as dt
import tempfile
import unittest
from pathlib import Path

import yaml

from src.training.experiment_launcher import (
    ConfigurationError,
    create_unique_output_dir,
    load_config,
    resolve_split_path,
    select_config,
    validate_config,
)
from src.training.reporting import detection_metrics_report


class ExperimentLauncherTests(unittest.TestCase):
    def base_config(self):
        return {
            "experiment_id": "E02_test",
            "status": "proposed_not_run",
            "model_checkpoint": "/tmp/checkpoint.pt",
            "output_project": "/tmp/outputs",
            "output_name": "test",
            "training_args": {
                "task": "detect", "mode": "train", "data": "/tmp/data.yaml",
                "epochs": 50, "patience": 15, "batch": 16, "imgsz": 800,
                "device": "mps", "seed": 42, "deterministic": True,
                "val": True, "split": "val",
            },
        }

    def test_config_loading_and_environment_resolution(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.yaml"
            path.write_text("experiment_id: E02\nmodel_checkpoint: ${WEIGHTS}\n", encoding="utf-8")
            loaded = load_config(path, {"WEIGHTS": "/model.pt"})
            self.assertEqual(loaded["model_checkpoint"], "/model.pt")

    def test_missing_required_fields_fail(self):
        with self.assertRaises(ConfigurationError):
            validate_config({"experiment_id": "incomplete"}, require_paths=False)

    def test_dataset_path_resolution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "images" / "val").mkdir(parents=True)
            data_yaml = root / "data.yaml"
            data_yaml.write_text(yaml.safe_dump({"path": str(root), "val": "images/val"}), encoding="utf-8")
            self.assertEqual(resolve_split_path(data_yaml, "val"), (root / "images" / "val").resolve())

    def test_unique_names_and_existing_output_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
            first = create_unique_output_dir(tmp, "E02", benchmark=True, now=now, token="aaa")
            second = create_unique_output_dir(tmp, "E02", benchmark=True, now=now, token="bbb")
            self.assertNotEqual(first, second)
            with self.assertRaises(FileExistsError):
                create_unique_output_dir(tmp, "E02", benchmark=True, now=now, token="aaa")

    def test_correct_experiment_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.yaml").write_text("experiment_id: E00\n", encoding="utf-8")
            (root / "b.yaml").write_text("experiment_id: E02\n", encoding="utf-8")
            self.assertEqual(select_config(root, "E02").name, "b.yaml")

    def test_test_split_is_rejected(self):
        config = self.base_config()
        config["training_args"]["split"] = "test"
        with self.assertRaisesRegex(ConfigurationError, "Test split is prohibited"):
            validate_config(config, require_paths=False)

    def test_detection_metrics_report_does_not_require_seen(self):
        class BoxMetrics:
            mp = 0.6
            mr = 0.5
            map50 = 0.4
            map = 0.3
            ap_class_index = [0, 2]
            p = [0.7, 0.5]
            r = [0.6, 0.4]
            ap50 = [0.5, 0.3]
            ap = [0.35, 0.2]

        class Metrics:
            box = BoxMetrics()
            names = {0: "tip", 2: "tight_cluster"}

        report = detection_metrics_report(Metrics(), image_count=611)
        self.assertEqual(report["image_count"], 611)
        self.assertEqual(report["precision"], 0.6)
        self.assertEqual(report["per_class"][1]["class_name"], "tight_cluster")
        self.assertNotIn("seen", report)

    def test_detection_metrics_report_omits_unsupplied_image_count(self):
        class BoxMetrics:
            mp = mr = map50 = map = 0.0
            ap_class_index = []
            p = r = ap50 = ap = []

        class Metrics:
            box = BoxMetrics()
            names = {}

        report = detection_metrics_report(Metrics())
        self.assertNotIn("image_count", report)

    def test_detection_metrics_report_rejects_mismatched_class_arrays(self):
        class BoxMetrics:
            mp = mr = map50 = map = 0.0
            ap_class_index = [0]
            p = r = ap = []
            ap50 = [0.0]

        class Metrics:
            box = BoxMetrics()
            names = {0: "tip"}

        with self.assertRaisesRegex(ValueError, "do not match"):
            detection_metrics_report(Metrics())


if __name__ == "__main__":
    unittest.main()
