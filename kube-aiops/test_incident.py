import io
import json
import subprocess
import unittest
from unittest.mock import Mock, patch
import incident as app


def state(count=0, enabled="true", ready=0):
    return json.dumps({"metadata": {"resourceVersion": "42", "uid": "abc",
                                    "labels": {"aiops-demo": enabled}},
                       "spec": {"replicas": count}, "status": {"availableReplicas": ready}})


class IncidentTest(unittest.TestCase):
    def test_memory(self):
        self.assertEqual(app.diagnose("last state OOMKilled")["match"], "memory")

    def test_image(self):
        self.assertEqual(app.diagnose("ImagePullBackOff")["match"], "image")

    def test_probe(self):
        self.assertEqual(app.diagnose("readiness probe failed")["match"], "probe")

    def test_crash(self):
        self.assertEqual(app.diagnose("CrashLoopBackOff")["match"], "crash")

    def test_unknown(self):
        self.assertEqual(app.diagnose("payment completed")["match"], "unknown")

    def test_mixed(self):
        self.assertEqual(app.diagnose("scaled to zero OOMKilled")["match"], "unknown")

    def test_no_cluster(self):
        run = Mock()
        app.recover("image", run)
        run.assert_not_called()

    def test_cancel(self):
        run = Mock(return_value=state())
        self.assertEqual(app.recover("capacity", run, lambda _: "yes"), "cancelled")
        self.assertEqual(run.call_count, 1)

    def test_wrong_state(self):
        for data in [state(1), state(enabled="false")]:
            run = Mock(return_value=data)
            self.assertIn("blocked", app.recover("capacity", run))
            self.assertEqual(run.call_count, 1)

    def test_recovery(self):
        run = Mock(side_effect=[state(), "", "", state(1, ready=1)])
        label = app.diagnose("deployment scaled to zero replicas")["match"]
        self.assertIn("verified:", app.recover(label, run, lambda _: "RESTORE"))
        ops = json.loads(run.call_args_list[1].args[-1])
        self.assertEqual([op["value"] for op in ops], ["42", 0, 1])
        self.assertEqual(run.call_args_list[2].args[:2], ("rollout", "status"))

    def test_concurrent_change(self):
        run = Mock(side_effect=[state(), subprocess.CalledProcessError(1, "patch")])
        with self.assertRaises(subprocess.CalledProcessError):
            app.recover("capacity", run, lambda _: "RESTORE")
        self.assertEqual(run.call_count, 2)

    def test_no_false_success(self):
        run = Mock(side_effect=[state(), "", "", state(1)])
        with self.assertRaises(RuntimeError):
            app.recover("capacity", run, lambda _: "RESTORE")

    @patch("incident.urlopen", return_value=io.BytesIO(b'{"response":"review"}'))
    def test_local_summary(self, post):
        self.assertEqual(app.explain(app.diagnose("OOMKilled private-data")), "review")
        self.assertNotIn(b"private-data", post.call_args.args[0].data)
