"""Build the public progress snapshot from explicitly labeled issue summaries."""

import json
import os
import re
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen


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


PHASE_NAMES = {"Design Phase", "Build Phase", "QA/Testing"}
PHASE_QUERY = """
query($owner: String!, $cursor: String) {
  user(login: $owner) {
    projectV2(number: 2) {
      items(first: 100, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          isArchived
          content { ... on Issue { number repository { nameWithOwner } } }
          fieldValueByName(name: "Phase") {
            ... on ProjectV2ItemFieldSingleSelectValue { name updatedAt }
          }
        }
      }
    }
  }
}
"""


def project_items(token, repository):
    cursor = None
    while True:
        request = Request(
            "https://api.github.com/graphql",
            data=json.dumps({
                "query": PHASE_QUERY,
                "variables": {"owner": repository.split("/")[0], "cursor": cursor},
            }).encode(),
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        )
        try:
            with urlopen(request, timeout=20) as response:
                result = json.load(response)
        except URLError:
            raise SystemExit("Could not read GitHub Projects. Check the Phase sync token.") from None
        project = ((result.get("data") or {}).get("user") or {}).get("projectV2")
        if result.get("errors") or not project:
            raise SystemExit("Could not read project #2. Check the Phase sync token and field.")
        items = project["items"]
        yield from items["nodes"]
        if not items["pageInfo"]["hasNextPage"]:
            return
        cursor = items["pageInfo"]["endCursor"]


def public_phases(progress, items, repository):
    projects_by_issue = {
        number: project
        for project, rows in progress.items()
        for _, _, number in rows
    }
    phases_by_issue = {}
    newest_by_project = {}
    for item in items:
        if not item or item["isArchived"]:
            continue
        issue = item["content"] or {}
        number = issue.get("number")
        if number not in projects_by_issue or issue["repository"]["nameWithOwner"] != repository:
            continue
        value = item["fieldValueByName"] or {}
        name = value.get("name")
        if name not in PHASE_NAMES:
            continue
        phases_by_issue[str(number)] = name
        project = projects_by_issue[number]
        choice = (value["updatedAt"], number, name)
        if project not in newest_by_project or choice > newest_by_project[project]:
            newest_by_project[project] = choice
    return {
        "projects": {key: newest_by_project[key][2] for key in sorted(newest_by_project)},
        "issues": dict(sorted(phases_by_issue.items())),
    }


if __name__ == "__main__":
    destination = Path(sys.argv[1])
    locked_projects = read_locked_projects(Path("index.html"))
    progress = progress_from_pages(json.load(sys.stdin), locked_projects)
    token = os.environ.get("PROJECT_PHASE_READ_TOKEN")
    if token:
        repository = os.environ["GITHUB_REPOSITORY"]
        progress["_phases"] = public_phases(progress, project_items(token, repository), repository)
    destination.write_text(
        json.dumps(progress, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
