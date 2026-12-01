import contextlib
import io
import runpy
import unittest
import urllib.error
from unittest.mock import MagicMock, patch


class AppHealthTests(unittest.TestCase):
    def run_checker(self, status=200, error=None):
        response = MagicMock()
        response.__enter__.return_value.status = status
        output = io.StringIO()

        with patch("sys.argv", ["app_health.py", "http://example.test"]), \
             patch("urllib.request.urlopen",
                   return_value=response, side_effect=error), \
             contextlib.redirect_stdout(output):

            with self.assertRaises(SystemExit) as result:
                runpy.run_path("scripts/app_health.py",
                               run_name="__main__")

        return result.exception.code, output.getvalue()

    def test_http_200_is_up(self):
        code, output = self.run_checker()
        self.assertEqual(code, 0)
        self.assertIn("UP:", output)

    def test_http_errors_are_down(self):
        for status in (404, 500):
            with self.subTest(status=status):
                error = urllib.error.HTTPError(
                    "http://example.test", status, "Error", {}, None
                )
                code, output = self.run_checker(error=error)
                self.assertEqual(code, 1)
                self.assertIn(f"HTTP {status}", output)

    def test_connection_failure_is_down(self):
        error = urllib.error.URLError("Connection refused")
        code, output = self.run_checker(error=error)
        self.assertEqual(code, 1)
        self.assertIn("DOWN:", output)

    def test_timeout_is_down(self):
        code, output = self.run_checker(error=TimeoutError("Timed out"))
        self.assertEqual(code, 1)
        self.assertIn("DOWN:", output)


if __name__ == "__main__":
    unittest.main()
