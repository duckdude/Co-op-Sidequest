"""Build the public progress snapshot from explicitly labeled issue summaries."""

import json
import re
import sys
from pathlib import Path


def read_locked_projects(board):
    section = re.search(
        r'<script type="application/json" id="locked-projects">\s*(.*?)\s*</script>',
        board.read_text(encoding="utf-8"),
        re.DOTALL,
    )
    if section is None:
        raise ValueError("The board is missing its locked-projects configuration.")
    projects = json.loads(section.group(1))
    if not isinstance(projects, dict):
        raise ValueError("The locked-projects configuration must be a JSON object.")
    return projects.keys()


def progress_from_pages(pages, locked_projects):
    items = sorted((issue for page in pages for issue in page), key=lambda issue: issue["number"])
    progress = {}
    for issue in items:
        if "pull_request" in issue:
            continue
        labels = {label["name"] for label in issue["labels"]}
        if "public-progress" not in labels:
            continue
        project_labels = [
            label.removeprefix("project:")
            for label in labels
            if re.fullmatch(r"project:[a-z0-9]+(?:-[a-z0-9]+)*", label)
        ]
        if len(project_labels) != 1 or project_labels[0] in locked_projects:
            continue
        if issue["state"] == "closed":
            status = "parked" if issue.get("state_reason") == "not_planned" else "done"
        else:
            category = (issue.get("status") or {}).get("category")
            active = category == "started" or (category in (None, "backlog") and "in-progress" in labels)
            status = "doing" if active else "next"
        progress.setdefault(project_labels[0], []).append([status, issue["title"], issue["number"]])
    return progress


if __name__ == "__main__":
    destination = Path(sys.argv[1])
    locked_projects = read_locked_projects(Path("index.html"))
    progress = progress_from_pages(json.load(sys.stdin), locked_projects)
    destination.write_text(
        json.dumps(progress, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
