"""Дымовые тесты декораторов."""
import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from tasktracker.decorators import count_calls, log_calls, retry  # noqa: E402

class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def greet(name):
            return name

        greet("a")
        greet("b")
        greet("c")
        self.assertEqual(greet.call_count, 3)

    def test_count_calls_independent(self):
        @count_calls
        def first():
            pass

        @count_calls
        def second():
            pass

        first()
        self.assertEqual(first.call_count, 1)
        self.assertEqual(second.call_count, 0)

    def test_wraps_keeps_metadata(self):
        @log_calls
        def add(a, b):
            """Складывает."""
            return a + b

        self.assertEqual(add.__name__, "add")
        self.assertEqual(add.__doc__, "Складывает.")

    def test_log_calls_prints_and_returns(self):
        @log_calls
        def add(a, b):
            return a + b

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            result = add(3, 5)
        self.assertEqual(result, 8)
        self.assertIn("add", buffer.getvalue())

    def test_retry_succeeds_after_failures(self):
        attempts = []

        @retry(times=3)
        def flaky():
            attempts.append(1)
            if len(attempts) < 3:
                raise ValueError("boom")
            return "ok"

        self.assertEqual(flaky(), "ok")
        self.assertEqual(len(attempts), 3)

    def test_retry_raises_last_exception(self):
        calls = []

        @retry(times=3)
        def always_fail():
            calls.append(1)
            raise ValueError(f"fail {len(calls)}")

        with self.assertRaises(ValueError) as context:
            always_fail()
        self.assertEqual(len(calls), 3)
        self.assertEqual(str(context.exception), "fail 3")

if __name__ == "__main__":
    unittest.main()