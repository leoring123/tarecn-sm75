import json
from datetime import datetime, timezone
from pathlib import Path

from tarecn.state import JobState


def build_report(db_path, project_name="unknown"):
    state = JobState(db_path)
    pending = state.list_by_status("pending")
    running = state.list_by_status("running")
    success = state.list_by_status("success")
    failed = state.list_by_status("failed")
    report = {
        "project": project_name,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "total": len(pending) + len(running) + len(success) + len(failed),
            "pending": len(pending),
            "running": len(running),
            "success": len(success),
            "failed": len(failed),
        },
        "jobs": {
            "pending": [j["job_id"] for j in pending],
            "running": [j["job_id"] for j in running],
            "success": [j["job_id"] for j in success],
            "failed": [j["job_id"] for j in failed],
        },
        "failures": [
            {"job_id": j["job_id"], "error": j.get("error")} for j in failed
        ],
    }
    return report


def write_report(db_path, out_path, project_name="unknown"):
    report = build_report(db_path, project_name)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    return out
