"""Fetch subtasks of a Jira parent issue and write site/data.json (no secrets, no people, no descriptions)."""
import base64, json, os, sys, urllib.request
from datetime import datetime, timezone

SITE = os.environ.get("JIRA_SITE", "teknergy.atlassian.net")
PARENT = os.environ.get("JIRA_PARENT", "IIL-687")
auth = base64.b64encode(f"{os.environ['JIRA_EMAIL']}:{os.environ['JIRA_TOKEN']}".encode()).decode()


def _get(path, body=None):
    req = urllib.request.Request(f"https://{SITE}{path}", data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Basic {auth}", "Content-Type": "application/json", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except Exception as e:
        return getattr(e, "code", "ERR"), str(e)

if os.environ.get("JIRA_DEBUG"):
    st, me = _get("/rest/api/3/myself")
    print("myself:", st, "authenticated:", isinstance(me, dict) and "accountId" in me)
    for q in (f"key = {PARENT}", f"parent = {PARENT}", f"project = IIL ORDER BY key DESC"):
        st, r = _get("/rest/api/3/search/jql", {"jql": q, "maxResults": 3, "fields": ["summary"]})
        print("probe", q, "->", st, len(r.get("issues", [])) if isinstance(r, dict) else r)

issues, token = [], None
while True:
    body = {"jql": f"parent = {PARENT} ORDER BY key ASC", "maxResults": 100,
            "fields": ["summary", "status", "priority"]}
    if token:
        body["nextPageToken"] = token
    req = urllib.request.Request(
        f"https://{SITE}/rest/api/3/search/jql", data=json.dumps(body).encode(),
        headers={"Authorization": f"Basic {auth}", "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    print("jira response keys:", list(d.keys()), "count:", len(d.get("issues", [])), "warnings:", str(d.get("warningMessages") or d.get("errorMessages") or "")[:200])
    for i in d.get("issues", []):
        f = i["fields"]
        issues.append({"key": i["key"], "summary": f["summary"],
                       "status": f["status"]["name"],
                       "category": f["status"]["statusCategory"]["name"],
                       "priority": (f.get("priority") or {}).get("name", "-")})
    token = d.get("nextPageToken")
    if d.get("isLast", True) or not token:
        break

if not issues:
    sys.exit("No issues returned; refusing to overwrite data.json")
os.makedirs("site", exist_ok=True)
with open("site/data.json", "w", encoding="utf-8") as fh:
    json.dump({"updated": datetime.now(timezone.utc).isoformat(), "issues": issues}, fh, ensure_ascii=False)
print(f"{len(issues)} issues")
