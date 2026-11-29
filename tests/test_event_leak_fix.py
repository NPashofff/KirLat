"""_ReturnedEventLeakFix: компенсира само ако изтичането в PyObjC наистина го има."""
import ctypes
import sys
import unittest

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__file__)))

from kirlat.hotkey import _ReturnedEventLeakFix  # noqa: E402


class Event:
    pass


def leaky_trampoline(fix, event):
    """Имитира обвивката на PyObjC: връщаната стойност остава с една референция повече."""
    result = fix(event)
    ctypes.pythonapi.Py_IncRef(ctypes.py_object(result))
    return result


class LeakFixTest(unittest.TestCase):
    def test_compensates_when_leaking(self):
        fix = _ReturnedEventLeakFix()
        leaky_trampoline(fix, Event())     # пробата: никой друг не държи референция
        events = [Event() for _ in range(3)]
        base = [sys.getrefcount(e) for e in events]
        for e in events:
            leaky_trampoline(fix, e)
        del e
        self.assertEqual(fix.state, "fix")
        self.assertEqual([sys.getrefcount(e) for e in events], base)

    def test_stays_off_without_leak(self):
        fix = _ReturnedEventLeakFix()
        fix(Event())                        # пробата
        events = [Event() for _ in range(3)]
        base = [sys.getrefcount(e) for e in events]
        for e in events:
            fix(e)
        del e
        self.assertEqual(fix.state, "off")
        self.assertEqual([sys.getrefcount(e) for e in events], base)

    def test_none_is_passed_through(self):
        fix = _ReturnedEventLeakFix()
        self.assertIsNone(fix(None))
        self.assertEqual(fix.state, "probe")


if __name__ == "__main__":
    unittest.main()
