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
    load_cases,
    parse_verdict,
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

    def test_normal_ok_at_4_of_5(self):
        r = self._run("normal", 4)
        self.assertEqual((r.passes, r.runs, r.ok), (4, 5, True))

    def test_normal_fails_at_3_of_5(self):
        r = self._run("normal", 3)
        self.assertEqual((r.passes, r.runs, r.ok), (3, 5, False))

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


if __name__ == "__main__":
    unittest.main()
