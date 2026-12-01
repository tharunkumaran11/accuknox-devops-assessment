import contextlib
import io
import runpy
import unittest
from types import SimpleNamespace
from unittest.mock import patch


class SystemHealthTests(unittest.TestCase):
    def run_monitor(self, cpu=10, memory=20, disk=30, processes=40):
        output = io.StringIO()

        with patch("psutil.cpu_percent", return_value=cpu), \
             patch("psutil.virtual_memory",
                   return_value=SimpleNamespace(percent=memory)), \
             patch("psutil.disk_usage",
                   return_value=SimpleNamespace(percent=disk)), \
             patch("psutil.pids", return_value=list(range(processes))), \
             contextlib.redirect_stdout(output):

            with self.assertRaises(SystemExit) as result:
                runpy.run_path("scripts/system_health.py",
                               run_name="__main__")

        return result.exception.code, output.getvalue()

    def test_healthy(self):
        code, output = self.run_monitor()
        self.assertEqual(code, 0)
        self.assertIn("OK:", output)

    def test_each_alert(self):
        cases = [
            ({"cpu": 81}, "CPU"),
            ({"memory": 81}, "Memory"),
            ({"disk": 86}, "Disk"),
            ({"processes": 501}, "Process"),
        ]

        for values, metric in cases:
            with self.subTest(metric=metric):
                code, output = self.run_monitor(**values)
                self.assertEqual(code, 1)
                self.assertIn(f"ALERT: {metric}", output)

    def test_exact_thresholds_are_healthy(self):
        code, output = self.run_monitor(
            cpu=80, memory=80, disk=85, processes=500
        )
        self.assertEqual(code, 0)
        self.assertNotIn("ALERT:", output)


if __name__ == "__main__":
    unittest.main()
