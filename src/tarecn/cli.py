import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from tarecn.config import load_config, config_to_env
from tarecn.doctor import run_doctor
from tarecn.models import load_manifest, build_fetch_plan
from tarecn.paths import ProjectPaths
from tarecn.planner import build_plan
from tarecn.project import load_project
from tarecn.queue import JobQueue
from tarecn.report import build_report, write_report
from tarecn.state import JobState
from tarecn.stitch import stitch_command

ROOT = Path(os.environ.get("TARECN_ROOT", Path(__file__).resolve().parents[2]))
DB_PATH = ROOT / "state" / "tarecn.sqlite3"


def _force_utf8_stdout():
    """Ensure stdout can handle non-ASCII characters in this subprocess."""
    try:
        if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
            sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        # Fallback for TextIOWrapper without reconfigure (py<3.7 or detached buffer).
        try:
            import io
            if hasattr(sys.stdout, "buffer"):
                sys.stdout = io.TextIOWrapper(
                    sys.stdout.buffer,
                    encoding="utf-8",
                    newline="",
                    errors="replace",
                )
        except Exception:
            pass


def build_parser():
    parser = argparse.ArgumentParser(prog="tarecn")
    subparsers = parser.add_subparsers(dest="command")

    doctor_parser = subparsers.add_parser("doctor", help="Run project doctor checks")
    doctor_parser.add_argument("--json", action="store_true", help="Print JSON report")

    models_parser = subparsers.add_parser("models", help="Manage model assets")
    models_subparsers = models_parser.add_subparsers(dest="models_command", required=True)
    models_fetch_parser = models_subparsers.add_parser("fetch", help="Fetch required models")
    models_fetch_parser.add_argument("--plan-only", action="store_true",
                                    help="Only print the fetch plan, do not fetch")

    plan_parser = subparsers.add_parser("plan", help="Build a render plan for a project")
    plan_parser.add_argument("--project", required=True, help="Relative path to project JSON")
    plan_parser.add_argument("--out", help="Optional path to write the plan JSON to")
    plan_parser.add_argument("--dry-run", action="store_true", help="Print the plan without rendering")

    render_parser = subparsers.add_parser("render", help="Render jobs from a plan file")
    render_parser.add_argument("--plan", required=True, help="Path to plan JSON file")
    render_parser.add_argument("--backend", choices=["cli", "http", "mock"], default="cli",
                               help="Backend to use for rendering")

    serve_parser = subparsers.add_parser("serve", help="Manage the tela resident service")
    serve_subparsers = serve_parser.add_subparsers(dest="serve_command", required=True)
    serve_subparsers.add_parser("start", help="Start the tela service")
    serve_subparsers.add_parser("status", help="Show the tela service status")
    serve_subparsers.add_parser("stop", help="Stop the tela service")

    jobs_parser = subparsers.add_parser("jobs", help="Inspect and retry render jobs")
    jobs_subparsers = jobs_parser.add_subparsers(dest="jobs_command", required=True)
    jobs_subparsers.add_parser("list", help="List jobs across all statuses")
    jobs_show_parser = jobs_subparsers.add_parser("show", help="Show a single job")
    jobs_show_parser.add_argument("job_id", help="Job id to show")
    jobs_retry_parser = jobs_subparsers.add_parser("retry", help="Retry a failed job")
    jobs_retry_parser.add_argument("job_id", help="Job id to retry")

    stitch_parser = subparsers.add_parser("stitch", help="Generate the ffmpeg stitch command")
    stitch_parser.add_argument("--project", required=True, help="Relative path to project JSON")

    report_parser = subparsers.add_parser("report", help="Build a render report")
    report_parser.add_argument("--project", required=True, help="Relative path to project JSON")
    report_parser.add_argument("--out", help="Optional path to write the report JSON to")
    return parser


def _run_doctor(args):
    report = run_doctor(ROOT)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("official_tela_supported: %s" % report.get("official_tela_supported"))
        print("missing_required_models: %d" % len(report.get("missing_required_models") or []))
        print("warnings: %d" % len(report.get("warnings") or []))
    return 0


def _run_models_fetch(args):
    if args.plan_only:
        plan = build_fetch_plan(ROOT, load_manifest(ROOT))
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0
    print("real model fetch is not executed by default; use --plan-only to inspect the plan")
    return 0


def _run_plan(args):
    plan = build_plan(ROOT, args.project)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.dry_run:
        print("# dry-run plan: %s" % plan.get("project"))
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        print("\n".join(" ".join(job["command"]) for job in plan["jobs"]))
    return 0


def _run_render(args):
    with open(args.plan, "r", encoding="utf-8") as handle:
        plan_data = json.load(handle)
    if args.backend == "mock":
        from tarecn.backends.mock import MockBackend
        backend = MockBackend()
        results = []
        for job in plan_data["jobs"]:
            result = backend.render(job["command"], job["output"])
            results.append({
                "shot_id": job.get("shot_id"),
                "status": result.status,
                "output": result.output,
                "message": result.message,
            })
        summary = {"backend": "mock", "ok": True, "jobs": results}
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    if args.backend == "cli":
        from tarecn.backends.tela_cli import TelaCliBackend

        backend = TelaCliBackend()
        backend_script = ROOT / "experiments" / "sm75" / "fl2va_backend.py"
        results = []
        all_ok = True
        for job in plan_data["jobs"]:
            attempts = 1 + int(job.get("retries", 0))
            for attempt in range(1, attempts + 1):
                command = [sys.executable, str(backend_script),
                           "--command", " ".join(job["command"])]
                result = backend.render(command, job["output"])
                if result.status == "success":
                    break
                print(f"[retry] {job.get('shot_id')} attempt {attempt}/{attempts}: {result.message[:200]}",
                      file=sys.stderr)
            ok = result.status == "success"
            all_ok = all_ok and ok
            results.append({
                "shot_id": job.get("shot_id"),
                "status": result.status,
                "output": result.output,
                "message": result.message[-2000:],
            })
        print(json.dumps({"backend": "cli", "ok": all_ok, "jobs": results},
                         ensure_ascii=False, indent=2))
        return 0 if all_ok else 2

    print(json.dumps({"ok": False, "error": "cli/http real backend placeholder"},
                     ensure_ascii=False, indent=2))
    return 2


def _run_serve(args):
    if args.serve_command == "start":
        if shutil.which("tela") is None:
            print(json.dumps(
                {"ok": False, "error": "tela serve not available: missing tela binary or unsupported GPU (sm_75)"},
                ensure_ascii=False, indent=2))
            return 2
        print(json.dumps(
            {"ok": False, "error": "tela serve not available: sm_75 is not officially supported, real serve refused"},
            ensure_ascii=False, indent=2))
        return 2
    if args.serve_command == "status":
        print(json.dumps(
            {"ok": True, "running": False,
             "note": "tela serve not managed locally; on sm_75 real serve is unsupported"},
            ensure_ascii=False, indent=2))
        return 0
    print(json.dumps(
        {"ok": True, "stopped": False, "note": "no local tela serve to stop"},
        ensure_ascii=False, indent=2))
    return 0


def _run_jobs(args):
    state = JobState(DB_PATH)
    if args.jobs_command == "list":
        jobs = []
        for status in ("pending", "running", "success", "failed"):
            jobs.extend(state.list_by_status(status))
        print(json.dumps({"jobs": jobs}, ensure_ascii=False, indent=2))
        return 0
    if args.jobs_command == "show":
        job = state.get(args.job_id)
        if job is None:
            print(json.dumps({"ok": False, "error": "job not found"}, ensure_ascii=False, indent=2))
            return 2
        print(json.dumps(job, ensure_ascii=False, indent=2))
        return 0
    if args.jobs_command == "retry":
        job = state.get(args.job_id)
        if job is None:
            print(json.dumps({"ok": False, "error": "job not found"}, ensure_ascii=False, indent=2))
            return 2
        if job.get("status") != "failed":
            print(json.dumps({"ok": False, "error": "job is not in failed state"},
                             ensure_ascii=False, indent=2))
            return 2
        queue = JobQueue(state)
        queue.requeue_failed()
        print(json.dumps({"ok": True, "job_id": args.job_id, "requeued": True},
                         ensure_ascii=False, indent=2))
        return 0
    return 2


def _run_stitch(args):
    project = load_project(ROOT, args.project)
    plan = build_plan(ROOT, args.project)
    inputs = [job["output"] for job in plan["jobs"]]
    if not inputs:
        print(json.dumps({"ok": False, "error": "no shots to stitch"},
                         ensure_ascii=False, indent=2))
        return 2
    output = "output/final/" + project.get("name", "clip") + ".mp4"
    cmd = stitch_command(ROOT, inputs, output)
    print(json.dumps({
        "ok": True,
        "command": cmd,
        "output": output,
        "note": "ffmpeg/ffprobe not executed; run the command manually (tools not installed on this machine)",
    }, ensure_ascii=False, indent=2))
    return 0


def _run_report(args):
    project = load_project(ROOT, args.project)
    project_name = project.get("name", "unknown")
    if args.out:
        write_report(DB_PATH, args.out, project_name)
        print(json.dumps({"ok": True, "written": args.out}, ensure_ascii=False, indent=2))
        return 0
    report = build_report(DB_PATH, project_name)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def main(argv=None):
    _force_utf8_stdout()
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        config = load_config(ROOT)
        os.environ.update(config_to_env(config))
        ProjectPaths(ROOT).ensure_dirs()

        if args.command == "doctor":
            return _run_doctor(args)
        if args.command == "models" and args.models_command == "fetch":
            return _run_models_fetch(args)
        if args.command == "plan":
            return _run_plan(args)
        if args.command == "render":
            return _run_render(args)
        if args.command == "serve":
            return _run_serve(args)
        if args.command == "jobs":
            return _run_jobs(args)
        if args.command == "stitch":
            return _run_stitch(args)
        if args.command == "report":
            return _run_report(args)
    except (ValueError, FileNotFoundError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2

    parser.print_help()
    return 0
