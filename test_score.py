import copy
import unittest
from score import demo, score_experiment, score_case

class TestScorer(unittest.TestCase):
    def test_frozen_blurry_late_missing(self):
        rows = score_experiment(demo())["trials"]["toy-1"]
        self.assertEqual(rows["clean/hold"]["hit_rate"], 1)
        self.assertEqual(rows["clean/hold"]["median_ms_success_only"], 80)
        for key in ("clean/change","bad/hold","bad/change"):
            self.assertEqual(rows[key]["hit_rate"], 0)
            self.assertEqual(rows[key]["missed"], ["event-1"])
    def test_command_with_no_frames_not_discarded(self):
        c=demo()["cases"][0]
        c["frames"]=[]
        self.assertEqual(score_case(c)["required"],1)
        self.assertEqual(score_case(c)["hits"],0)
    def test_unmatched_budget_rejected(self):
        e=demo();e["cases"][0]["display_budget_ms"]=200
        with self.assertRaises(ValueError):score_experiment(e)
    def test_incomplete_cells_rejected(self):
        e=demo();e["cases"].pop()
        with self.assertRaises(ValueError):score_experiment(e)
    def test_decoded_but_not_presented_rejected(self):
        c=demo()["cases"][0];c["frames"][0]["display_ms"]=None
        self.assertEqual(score_case(c)["hits"],0)
    def test_frame_with_wrong_command_ignored(self):
        c=demo()["cases"][0];c["frames"][0]["command_id"]="unrelated"
        self.assertEqual(score_case(c)["hits"],0)
    def test_late_and_incorrect_frames_do_not_hide_early_correct_frame(self):
        c=demo()["cases"][0]
        f=dict(c["frames"][0], display_ms=95,sharpness_ok=True)
        c["frames"] += [f,dict(f,display_ms=85),dict(f,display_ms=70,geometry_ok=False)]
        self.assertEqual(score_case(c)["median_ms_success_only"],85)
    def test_deadline_outside_budget_rejected(self):
        c=demo()["cases"][0];c["commands"][0]["deadline_ms"]=120
        with self.assertRaises(ValueError):score_case(c)
    def test_non_boolean_required_flag_rejected(self):
        c=demo()["cases"][0];c["commands"][0]["required"]="true"
        with self.assertRaises(ValueError):score_case(c)
if __name__=="__main__": unittest.main()
