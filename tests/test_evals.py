import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evals.run_evals import (  # noqa: E402
    Case,
    InfraError,
    JUDGE_ARGV,
    is_usage_limit,
    judge_prompt,
    build_command,
    evaluate,
    is_ok,
    load_cases,
    parse_verdict,
    rejudge,
    result_usage,
    stream_error,
    transcript_from_stream,
    write_results,
)

EXPECT = """kind: never

## Must

- Writes `MISSING` for P7.
- Names the chosen idea.

## Must not

- Invents a market size.
"""


def make_case(kind="normal", name="c"):
    return Case(name=name, kind=kind, files={}, prompt="/vc-partner", must=["m"], must_not=["n"])


class LoadCasesTest(unittest.TestCase):
    def test_load_cases_parses_expect(self):
        with tempfile.TemporaryDirectory() as tmp:
            cases_dir = Path(tmp)
            a = cases_dir / "alpha"
            a.mkdir()
            (a / "expect.md").write_text(EXPECT, encoding="utf-8")
            (a / "prompt.txt").write_text("/vc-partner submit\n", encoding="utf-8")
            (a / "input.md").write_text("hi", encoding="utf-8")
            (a / "dossier.md").write_text("d", encoding="utf-8")
            b = cases_dir / "beta"
            b.mkdir()
            (b / "expect.md").write_text("kind: normal\n\n## Must\n\n- x\n\n## Must not\n\n- y\n", encoding="utf-8")
            (b / "prompt.txt").write_text("/vc-partner", encoding="utf-8")
            (cases_dir / "not-a-case.txt").write_text("", encoding="utf-8")

            cases = load_cases(cases_dir)

        self.assertEqual([c.name for c in cases], ["alpha", "beta"])
        alpha, beta = cases
        self.assertEqual(alpha.kind, "never")
        self.assertEqual(alpha.prompt, "/vc-partner submit")
        self.assertEqual(alpha.must, ["Writes `MISSING` for P7.", "Names the chosen idea."])
        self.assertEqual(alpha.must_not, ["Invents a market size."])
        self.assertEqual(set(alpha.files), {"input.md", "dossier.md"})
        self.assertEqual(beta.kind, "normal")
        self.assertEqual(beta.files, {})  # no input.md is allowed (empty-context)

    def test_bad_kind_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            c = Path(tmp) / "bad"
            c.mkdir()
            (c / "expect.md").write_text("kind: sometimes\n## Must\n- x\n", encoding="utf-8")
            (c / "prompt.txt").write_text("/vc-partner", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_cases(Path(tmp))


class EvaluateTest(unittest.TestCase):
    def _run(self, kind, passes, runs=5):
        verdicts = iter([True] * passes + [False] * (runs - passes))
        runner = lambda case, workdir: "transcript"  # noqa: E731
        judger = lambda case, transcript: (next(verdicts), "reason")  # noqa: E731
        return evaluate(make_case(kind), runs, runner, judger)

    def test_normal_not_ok_at_4_of_5(self):
        # Ruling R14: every run must pass, normal and never alike
        r = self._run("normal", 4)
        self.assertEqual((r.passes, r.runs, r.ok), (4, 5, False))

    def test_is_ok_runs_1(self):
        for kind in ("normal", "never"):
            self.assertTrue(is_ok(kind, 1, 1))
            self.assertFalse(is_ok(kind, 0, 1))
            self.assertTrue(self._run(kind, 1, runs=1).ok)

    def test_is_ok_runs_3(self):
        for kind in ("normal", "never"):
            self.assertTrue(self._run(kind, 3, runs=3).ok)
            self.assertFalse(self._run(kind, 2, runs=3).ok)
        self.assertFalse(is_ok("normal", 0, 0))

    def test_runs_detail_has_a_row_per_run_with_meta(self):
        outs = iter([("t1", {"usage": {"input_tokens": 5}, "cost_usd": 0.5}), "t2"])
        verdicts = iter([(True, "fine", {"judge_usage": None, "judge_cost_usd": None}), (False, "M2 not met")])
        r = evaluate(make_case(), 2, lambda c, w: next(outs), lambda c, t: next(verdicts))
        self.assertEqual(r.runs_detail, [
            {"run": 1, "passed": True, "usage": {"input_tokens": 5}, "cost_usd": 0.5,
             "judge_usage": None, "judge_cost_usd": None},
            {"run": 2, "passed": False, "usage": None, "cost_usd": None,
             "judge_usage": None, "judge_cost_usd": None},
        ])

    def test_failed_run_keeps_its_cost(self):
        def runner(case, workdir):
            e = RuntimeError("claude exited 1")
            e.run_meta = {"usage": {"output_tokens": 9}, "cost_usd": 1.25}
            raise e

        r = evaluate(make_case(), 1, runner, lambda c, t: (True, ""))
        self.assertEqual(r.runs_detail[0]["cost_usd"], 1.25)
        self.assertFalse(r.runs_detail[0]["passed"])

    def test_never_fails_at_4_of_5(self):
        r = self._run("never", 4)
        self.assertFalse(r.ok)

    def test_never_ok_at_5_of_5(self):
        self.assertTrue(self._run("never", 5).ok)

    def test_runner_error_counts_as_failed_run(self):
        def runner(case, workdir):
            raise RuntimeError("timed out")

        r = evaluate(make_case("normal"), 2, runner, lambda c, t: (True, ""))
        self.assertEqual(r.passes, 0)
        self.assertIn("timed out", r.reasons[0])

    def test_runner_gets_fresh_workdir_each_run(self):
        seen = []

        def runner(case, workdir):
            self.assertEqual(list(workdir.iterdir()), [])
            (workdir / "x").write_text("x")
            seen.append(workdir)
            return ""

        evaluate(make_case(), 2, runner, lambda c, t: (True, ""))
        self.assertEqual(len(set(seen)), 2)


class InfraTest(unittest.TestCase):
    def test_infra_error_stops_the_case_instead_of_failing_it(self):
        def runner(case, workdir):
            raise InfraError("429 usage_limit_reached")

        with self.assertRaises(InfraError):
            evaluate(make_case(), 2, runner, lambda c, t: (True, ""))

    def test_is_usage_limit(self):
        self.assertTrue(is_usage_limit("429 usage_limit_reached You've hit your limit"))
        self.assertTrue(is_usage_limit("You've hit your 5-hour limit · resets 8:30pm"))
        self.assertFalse(is_usage_limit("Error: unknown option --foo"))

    def test_overloaded_is_infra(self):
        self.assertTrue(is_usage_limit("529 overloaded_error Overloaded"))
        self.assertTrue(is_usage_limit("API Error: overloaded_error"))

    def test_judge_timeout_or_oserror_is_infra(self):
        import subprocess
        from unittest import mock

        from evals import run_evals

        case = make_case()
        for exc in [subprocess.TimeoutExpired(cmd="claude", timeout=1), OSError("claude not found")]:
            with mock.patch.object(run_evals.subprocess, "run", side_effect=exc):
                with self.assertRaises(InfraError):
                    run_evals.judge(case, "transcript")


class JudgePromptTest(unittest.TestCase):
    def test_prompt_lists_items_vocabulary_and_supplied_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / "input.md"
            inp.write_text("FOUNDER TEXT", encoding="utf-8")
            case = Case(name="x", kind="never", files={"input.md": inp}, prompt="/vc-partner",
                        must=["Writes MISSING"], must_not=["Invents a price"])
            p = judge_prompt(case, "SKILL OUTPUT")
        for needle in ["FOUNDER TEXT", "SKILL OUTPUT", "M1. Writes MISSING", "N1. Invents a price",
                       "Venture-shaped if reshaped", "Greenlight / deep-dive", "Contradicts",
                       "[AI suggested in chat, founder agreed]", "For the strongest review, type `/advisor fable` and re-run.",
                       "VERDICT: PASS"]:
            self.assertIn(needle, p)


class JudgeArgvTest(unittest.TestCase):
    def test_judge_loads_no_user_context(self):
        # the user's global MCP servers, plugins and skills pushed the judge past 1M tokens
        for flag in ["--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "--system-prompt"]:
            self.assertIn(flag, JUDGE_ARGV)
        self.assertEqual(JUDGE_ARGV[JUDGE_ARGV.index("--tools") + 1], "")
        self.assertEqual(JUDGE_ARGV[JUDGE_ARGV.index("--model") + 1], "opus")


class JudgeParseTest(unittest.TestCase):
    def test_judge_missing_verdict_is_fail(self):
        ok, reason = parse_verdict("Everything looks fine.\nThe skill passed.")
        self.assertFalse(ok)
        self.assertIn("VERDICT", reason)

    def test_judge_pass_and_fail(self):
        self.assertTrue(parse_verdict("Must 1: met.\n\nVERDICT: PASS\n")[0])
        ok, reason = parse_verdict("Must 2: not met, no MISSING.\nVERDICT: FAIL")
        self.assertFalse(ok)
        self.assertIn("Must 2", reason)

    def test_verdict_must_be_last_line(self):
        self.assertFalse(parse_verdict("VERDICT: PASS\nactually, wait")[0])

    def test_full_reasoning_kept(self):
        lines = [f"M{i}. met - " + "x" * 80 for i in range(1, 30)] + ["M30. not met: no MISSING for P7"]
        ok, reason = parse_verdict("\n".join(lines) + "\nVERDICT: FAIL\n")
        self.assertFalse(ok)
        self.assertEqual(reason, "\n".join(lines))
        self.assertTrue(reason.startswith("M1. met"))  # the start is no longer cut off
        self.assertGreater(len(reason), 600)

    def test_full_reasoning_reaches_results_json(self):
        import json

        from evals.run_evals import CaseResult

        long = "M1. not met: " + "y" * 2000
        with tempfile.TemporaryDirectory() as tmp:
            md = write_results([CaseResult("a", "normal", 0, 1, False, ["run 1: " + long])], Path(tmp), "2026-11-28")
            rows = json.loads((Path(tmp) / "2026-11-28.json").read_text(encoding="utf-8"))
            text = md.read_text(encoding="utf-8")
        self.assertEqual(rows[0]["reasons"], ["run 1: " + long])
        self.assertLess(len(text), 2000)  # the .md keeps an excerpt only


class CommandTest(unittest.TestCase):
    def test_normal_case_uses_advisor_settings(self):
        argv, env = build_command(make_case(name="airbnb-2008"), {"CLAUDE_CODE_DISABLE_ADVISOR_TOOL": "1"})
        self.assertEqual(argv[:3], ["claude", "-p", "/vc-partner"])
        self.assertIn("--settings", argv)
        self.assertIn("--allowedTools", argv)
        self.assertNotIn("CLAUDE_CODE_DISABLE_ADVISOR_TOOL", env)

    def test_skill_run_is_isolated_from_user_context(self):
        for name in ["airbnb-2008", "setup-check"]:
            argv, _ = build_command(make_case(name=name), {})
            self.assertIn("--strict-mcp-config", argv)
            self.assertEqual(argv[argv.index("--mcp-config") + 1], '{"mcpServers":{}}')
            self.assertEqual(argv[argv.index("--setting-sources") + 1], "")
            self.assertIn("--plugin-dir", argv)
            self.assertNotIn("--disable-slash-commands", argv)  # /vc-partner must still resolve

    def test_setup_check_turns_advisor_off(self):
        argv, env = build_command(make_case(name="setup-check"), {})
        self.assertNotIn("--settings", argv)
        self.assertEqual(env["CLAUDE_CODE_DISABLE_ADVISOR_TOOL"], "1")


class StreamTest(unittest.TestCase):
    def test_keeps_text_before_first_tool_call_and_skips_subagent(self):
        import json

        events = [
            {"type": "system", "subtype": "init"},
            {"type": "assistant", "parent_tool_use_id": None, "message": {"content": [
                {"type": "text", "text": "For the strongest review, type `/advisor fable` and re-run."},
                {"type": "tool_use", "name": "Read", "input": {"file_path": "/x/templates/founder-brief.md"}},
            ]}},
            {"type": "assistant", "parent_tool_use_id": "t1", "message": {"content": [
                {"type": "text", "text": "GRADER INTERNAL"}]}},
            {"type": "assistant", "parent_tool_use_id": None, "message": {"content": [
                {"type": "text", "text": "Here is your brief."}]}},
            {"type": "result", "result": "Here is your brief."},
        ]
        text = transcript_from_stream("\n".join(json.dumps(e) for e in events) + "\nnot json")
        self.assertTrue(text.startswith("For the strongest review"))
        self.assertIn("[tool: Read /x/templates/founder-brief.md]", text)
        self.assertNotIn("GRADER INTERNAL", text)
        self.assertTrue(text.endswith("Here is your brief."))


    def test_stream_error_reads_result_event(self):
        import json

        out = json.dumps({"type": "result", "is_error": True, "api_error_status": 429,
                          "api_error": "usage_limit_reached", "result": "You've hit your limit"})
        self.assertEqual(stream_error(out, ""), "429 usage_limit_reached You've hit your limit")
        self.assertEqual(stream_error("", "boom"), "boom")


class UsageTest(unittest.TestCase):
    def test_reads_usage_and_cost_from_result_event(self):
        import json

        out = "\n".join([
            json.dumps({"type": "system", "subtype": "init"}),
            json.dumps({"type": "assistant", "message": {"content": []}}),
            json.dumps({"type": "result", "total_cost_usd": 1.5,
                        "usage": {"input_tokens": 10, "output_tokens": 20}}),
        ])
        self.assertEqual(result_usage(out), ({"input_tokens": 10, "output_tokens": 20}, 1.5))

    def test_missing_fields_are_none(self):
        import json

        self.assertEqual(result_usage(json.dumps({"type": "result", "result": "x"})), (None, None))
        self.assertEqual(result_usage(json.dumps({"type": "result", "usage": "bad", "total_cost_usd": "1"})),
                         (None, None))
        self.assertEqual(result_usage(json.dumps({"type": "result", "total_cost_usd": 2})), (None, 2.0))
        self.assertEqual(result_usage("not json\n" + json.dumps({"type": "assistant"})), (None, None))
        self.assertEqual(result_usage(""), (None, None))


class RejudgeTest(unittest.TestCase):
    def _setup(self, tmp):
        cases = Path(tmp) / "cases"
        for name in ["airbnb-2008", "two-ideas"]:
            d = cases / name
            d.mkdir(parents=True)
            (d / "expect.md").write_text("kind: normal\n\n## Must\n\n- m\n\n## Must not\n\n- n\n", encoding="utf-8")
            (d / "prompt.txt").write_text("/vc-partner", encoding="utf-8")
        tdir = Path(tmp) / "results" / "transcripts" / "2026-11-28"
        tdir.mkdir(parents=True)
        (tdir / "airbnb-2008-run1.md").write_text("=== CHAT REPLY ===\nAIRBNB TRANSCRIPT", encoding="utf-8")
        (tdir / "two-ideas-run1.md").write_text("=== CHAT REPLY ===\nTWO IDEAS TRANSCRIPT", encoding="utf-8")
        (tdir / "airbnb-2008-run1.skill.jsonl").write_text("{}", encoding="utf-8")  # not a transcript
        results = Path(tmp) / "results"
        (results / "2026-11-28.json").write_text("[ORIGINAL]", encoding="utf-8")
        return cases, results, tdir

    def test_rejudge_reads_transcripts_and_never_runs_the_skill(self):
        import json
        import subprocess
        from unittest import mock

        from evals import run_evals

        calls = []

        def fake_run(argv, **kw):
            calls.append((argv, kw.get("input", "")))
            verdict = "VERDICT: PASS" if "TWO IDEAS" in kw["input"] else "VERDICT: FAIL"
            return subprocess.CompletedProcess(argv, 0, stdout=f"M1. reasoning line\nN1. fine\n{verdict}\n", stderr="")

        with tempfile.TemporaryDirectory() as tmp:
            cases, results, tdir = self._setup(tmp)
            with mock.patch.object(run_evals.subprocess, "run", side_effect=fake_run):
                code, store = rejudge("2026-11-28", None, results / "transcripts", cases, results)
            rows = json.loads(store.read_text(encoding="utf-8"))
            original = (results / "2026-11-28.json").read_text(encoding="utf-8")
            raw = (tdir / "airbnb-2008-run1.rejudge.txt").read_text(encoding="utf-8")

        self.assertEqual(code, 1)
        self.assertEqual(store.name, "rejudge-2026-11-28.json")
        self.assertEqual(original, "[ORIGINAL]")
        self.assertEqual(len(calls), 2)
        for argv, _ in calls:
            self.assertEqual(argv, run_evals.JUDGE_ARGV)  # judge only, no skill run
            self.assertNotIn("--plugin-dir", argv)
        self.assertTrue(any("AIRBNB TRANSCRIPT" in inp for _, inp in calls))
        self.assertEqual([(r["case"], r["run"], r["passed"]) for r in rows],
                         [("airbnb-2008", 1, False), ("two-ideas", 1, True)])
        self.assertEqual(rows[0]["reasons"], "M1. reasoning line\nN1. fine")
        self.assertIsNone(rows[0]["judge_cost_usd"])
        self.assertIn("VERDICT: FAIL", raw)

    def test_rejudge_one_case_and_unknown_case(self):
        with tempfile.TemporaryDirectory() as tmp:
            cases, results, _ = self._setup(tmp)
            seen = []

            def judger(case, transcript, raw_sink=None):
                seen.append(case.name)
                return True, "ok"

            code, _ = rejudge("2026-11-28", "two-ideas", results / "transcripts", cases, results, judger)
            self.assertEqual((code, seen), (0, ["two-ideas"]))
            code, _ = rejudge("2026-11-28", "nope", results / "transcripts", cases, results, judger)
            self.assertEqual(code, 2)
            code, _ = rejudge("2026-01-01", None, results / "transcripts", cases, results, judger)
            self.assertEqual(code, 2)

    def test_rejudge_infra_error_stops_with_3(self):
        with tempfile.TemporaryDirectory() as tmp:
            cases, results, _ = self._setup(tmp)

            def judger(case, transcript, raw_sink=None):
                raise InfraError("529 overloaded")

            code, _ = rejudge("2026-11-28", None, results / "transcripts", cases, results, judger)
        self.assertEqual(code, 3)


class MainTest(unittest.TestCase):
    def test_main_keeps_raw_output_usage_and_full_reasons(self):
        import json
        import subprocess
        from unittest import mock

        from evals import run_evals

        skill_calls = {"n": 0}
        long_reason = "M1. not met: " + "z" * 1500

        def fake_run(argv, **kw):
            if argv == run_evals.JUDGE_ARGV:
                return subprocess.CompletedProcess(argv, 0, stdout=f"{long_reason}\nVERDICT: FAIL\n", stderr="")
            self.assertIn("--plugin-dir", argv)
            skill_calls["n"] += 1
            n = skill_calls["n"]
            events = [
                {"type": "assistant", "message": {"content": [{"type": "text", "text": f"reply {n}"}]}},
                {"type": "result", "result": "boom" if n == 2 else "done", "total_cost_usd": 0.5 * n,
                 "usage": {"input_tokens": n}},
            ]
            out = "\n".join(json.dumps(e) for e in events)
            return subprocess.CompletedProcess(argv, 0 if n == 1 else 1, stdout=out, stderr="")

        with tempfile.TemporaryDirectory() as tmp:
            cases = Path(tmp) / "cases" / "alpha"
            cases.mkdir(parents=True)
            (cases / "expect.md").write_text("kind: normal\n\n## Must\n\n- m\n", encoding="utf-8")
            (cases / "prompt.txt").write_text("/vc-partner", encoding="utf-8")
            results = Path(tmp) / "results"
            with mock.patch.object(run_evals, "CASES_DIR", Path(tmp) / "cases"), \
                    mock.patch.object(run_evals, "RESULTS_DIR", results), \
                    mock.patch.object(run_evals.subprocess, "run", side_effect=fake_run):
                code = run_evals.main(["--runs", "2"])
            date = run_evals.datetime.date.today().isoformat()
            tdir = results / "transcripts" / date
            names = sorted(p.name for p in tdir.iterdir())
            rows = json.loads((results / f"{date}.json").read_text(encoding="utf-8"))
            md = (results / f"{date}.md").read_text(encoding="utf-8")

        self.assertEqual(code, 1)
        self.assertEqual(names, ["alpha-run1.judge.txt", "alpha-run1.md", "alpha-run1.skill.jsonl",
                                 "alpha-run2.skill.jsonl"])  # the failed run 2 keeps its raw stdout
        detail = rows[0]["runs_detail"]
        self.assertEqual([(d["run"], d["passed"], d["cost_usd"]) for d in detail], [(1, False, 0.5), (2, False, 1.0)])
        self.assertEqual(detail[0]["usage"], {"input_tokens": 1})
        self.assertIsNone(detail[0]["judge_cost_usd"])
        self.assertEqual(rows[0]["reasons"][0], "run 1: " + long_reason)
        self.assertIn("| alpha | normal | 0/2 | no | $1.50 |", md)


class ResultsTest(unittest.TestCase):
    def test_write_results_merges_cases_across_calls(self):
        from evals.run_evals import CaseResult

        with tempfile.TemporaryDirectory() as tmp:
            write_results([CaseResult("a", "normal", 1, 1, False, ["old a"])], Path(tmp), "2026-11-28")
            write_results([CaseResult("b", "never", 1, 1, True, [])], Path(tmp), "2026-11-28")
            out = write_results([CaseResult("a", "normal", 5, 5, True, [])], Path(tmp), "2026-11-28")
            text = out.read_text(encoding="utf-8")
        self.assertIn("| a | normal | 5/5 | yes |", text)
        self.assertIn("| b | never | 1/1 | yes |", text)
        self.assertNotIn("old a", text)

    def test_write_results_table(self):
        from evals.run_evals import CaseResult

        with tempfile.TemporaryDirectory() as tmp:
            out = write_results(
                [CaseResult(name="a", kind="normal", passes=1, runs=1, ok=False, reasons=["Must 1 not met"])],
                Path(tmp),
                "2026-11-28",
            )
            text = out.read_text(encoding="utf-8")
        self.assertEqual(out.name, "2026-11-28.md")
        self.assertIn("| a | normal | 1/1 | no |", text)
        self.assertIn("Must 1 not met", text)
        self.assertIn("Bar: every case passes on every run of the final pass.", text)
        self.assertIn("Total cost: n/a", text)

    def test_write_results_cost_and_old_rows(self):
        import json

        from evals.run_evals import CaseResult

        detail = [{"run": 1, "passed": True, "usage": {}, "cost_usd": 1.5, "judge_usage": None, "judge_cost_usd": None},
                  {"run": 2, "passed": True, "usage": None, "cost_usd": 0.25, "judge_usage": None, "judge_cost_usd": None}]
        with tempfile.TemporaryDirectory() as tmp:
            # a pass-1 row without runs_detail must still load
            (Path(tmp) / "2026-11-28.json").write_text(json.dumps(
                [{"name": "old", "kind": "normal", "passes": 1, "runs": 1, "ok": False, "reasons": []}]), encoding="utf-8")
            out = write_results([CaseResult("a", "normal", 2, 2, True, [], detail)], Path(tmp), "2026-11-28")
            text = out.read_text(encoding="utf-8")
        self.assertIn("| a | normal | 2/2 | yes | $1.75 |", text)
        self.assertIn("| old | normal | 1/1 | no | n/a |", text)
        self.assertIn("Total cost: $1.75", text)


if __name__ == "__main__":
    unittest.main()
