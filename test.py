#!/usr/bin/env python3
import glob
import json
import unittest


class HudsonTestCase(unittest.TestCase):
    def test_build_targets(self):
        models_json = set()

        with open("updater/devices.json", "r") as f:
            for device in json.load(f):
                self.assertFalse(
                    device["model"] in models_json,
                    f"Duplicate model in devices.json: {device['model']}",
                )
                models_json.add(device["model"])

        models_hudson = set()

        with open("lineage-build-targets", "r") as f:
            for line in f.readlines():
                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                model, _, _, _ = line.split()

                self.assertFalse(
                    model in models_hudson,
                    f"Duplicate model in lineage-build-targets: {model}",
                )
                models_hudson.add(model)

        models_missing = models_hudson - models_json

        if models_missing:
            self.fail(f"Missing models in devices.json: {', '.join(models_missing)}")

    def _assert_sorted(self, entries, source):
        self.assertEqual(
            entries,
            sorted(entries, key=str.upper),
            f"{source} is not sorted with 'LC_ALL=C sort --ignore-case'",
        )

    def _target_sections(self, path):
        sections = []
        section = []

        with open(path, "r") as f:
            for line in f:
                line = line.strip()

                if not line:
                    continue

                if line.startswith("#"):
                    if section:
                        sections.append(section)
                        section = []
                    continue

                section.append(line)

        if section:
            sections.append(section)

        return sections

    def test_build_targets_sorted(self):
        for section in self._target_sections("lineage-build-targets"):
            self._assert_sorted(section, "lineage-build-targets")

    def test_devices_json_sorted(self):
        with open("updater/devices.json", "r") as f:
            models = [device["model"] for device in json.load(f)]

        self._assert_sorted(models, "updater/devices.json")

    def test_json(self):
        for file in glob.glob("updater/*.json"):
            with open(file, "r") as f:
                try:
                    json.load(f)
                except json.JSONDecodeError as e:
                    self.fail(f"Failed to load {file}")


if __name__ == "__main__":
    unittest.main()
