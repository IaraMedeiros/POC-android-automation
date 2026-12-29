import json
import statistics
from pathlib import Path
from typing import Any


def summarize(samples: list[dict[str, Any]]) -> dict[str, Any]:
    durations = [float(item["duration_seconds"]) for item in samples]
    failures = sum(bool(item.get("failure")) for item in samples)
    return {
        "sample_count": len(samples),
        "average_response_seconds": statistics.mean(durations) if durations else None,
        "maximum_response_seconds": max(durations) if durations else None,
        "failure_count": failures,
        "failure_rate": failures / len(samples) if samples else None,
    }


def write_report(path: str | Path, samples: list[dict[str, Any]], metadata: dict[str, Any]) -> dict[str, Any]:
    report = {"metadata": metadata, "summary": summarize(samples), "samples": samples}
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report