import subprocess
import unittest
from types import SimpleNamespace
from runner import run_steps

class RunnerTests(unittest.TestCase):
    def test_optional_failure(self):
        events = []
        def execute(argv, **kwargs):
            self.assertFalse(kwargs["shell"])
            self.assertEqual(kwargs["stdout"], subprocess.DEVNULL)
            return SimpleNamespace(returncode=int(argv[0]))
        self.assertEqual(run_steps([("today",["0"],{},1,True),("tomorrow",["1"],{},1,False)],
            execute=execute, log=lambda event, **kw: events.append((event,kw))), 0)
        self.assertEqual(events[-1][1]["status"], "ok")
        self.assertEqual(events[-2][1]["status"], "failed")
    def test_required_timeout_still_attempts_prefetch(self):
        called = []
        def execute(argv, **kwargs):
            called.append(argv[0])
            if argv[0] == "today": raise subprocess.TimeoutExpired(argv, 1)
            return SimpleNamespace(returncode=0)
        self.assertEqual(run_steps([("today",["today"],{},1,True),("tomorrow",["tomorrow"],{},1,False)],
            execute=execute, log=lambda *a,**k: None), 1)
        self.assertEqual(called, ["today","tomorrow"])
    def test_launch_failure(self):
        def execute(*a,**k): raise OSError()
        self.assertEqual(run_steps([("today",["x"],{},1,True)], execute=execute,log=lambda *a,**k: None),1)

if __name__ == "__main__":
    unittest.main()
