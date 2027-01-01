"""Rose: screens the last day of Maggie's finds and writes one daily report. She never publishes."""
import json, os, re, datetime as dt
from maggie import get

LIMITED = r"\b(U\.?S\.? citizens|South African (students|citizens)|Nigerian|Indigenous|North America|Canadians?|Indian (students|nationals))"
FEE = r"(application|registration|processing|participation) fee(s)? (of|is)|non-refundable"
MONTHS = "January February March April May June July August September October November December".split()

def deadline(text):
    m = re.search(r"deadline\W{0,20}(?:(\d{1,2})(?:st|nd|rd|th)? (%s)|(%s) (\d{1,2})(?:st|nd|rd|th)?),? (20\d\d)" % (("|".join(MONTHS),) * 2), text, re.I)
    if not m:
        return None
    day, month = (m[1], m[2]) if m[1] else (m[4], m[3])
    try:
        return dt.date(int(m[5]), MONTHS.index(month.title()) + 1, int(day))
    except ValueError:
        return None

def screen(title, page, today):
    text = re.sub(r"<(script|style)\b.*?</\1>|<[^>]+>", " ", page, flags=re.S | re.I)
    text = re.sub(r"\s+|&nbsp;", " ", text)
    d = deadline(text)
    if d and d < today:
        return "out", f"closed {d}"
    if re.search(LIMITED, title, re.I):
        return "out", "title suggests it is limited to another group"
    if re.search(FEE, text, re.I):
        return "check", "mentions a fee"
    if not d:
        return "check", "no deadline found"
    return "good", f"closes {d}"

def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    api = f"https://api.github.com/repos/{repo}/issues"
    auth = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json"}
    now = dt.datetime.now(dt.timezone.utc)
    since = (now - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    issues = json.loads(get(f"{api}?state=all&creator=github-actions%5Bbot%5D&per_page=100", headers=auth))
    finds = []
    for i in issues:
        if i["title"].startswith("Maggie:") and i["created_at"] >= since:
            finds += re.findall(r"- \[.\] \[(.*?)\]\((https?://[^\s)]+)\)", i.get("body") or "")
    groups = {"good": [], "check": [], "out": []}
    for title, link in finds[:120]:
        try:
            kind, why = screen(title, get(link).decode("utf-8", "ignore"), now.date())
        except Exception:
            kind, why = "check", "page could not be opened"
        groups[kind].append(f"- [ ] [{title}]({link}): {why}")
    body = f"@{repo.split('/')[0]} Maggie found {len(finds)} posts in the last 24 hours. This is an automatic screen, NOT verification.\n"
    for key, head in (("good", "Shortlist"), ("check", "Check carefully"), ("out", "Set aside")):
        body += f"\n### {head} ({len(groups[key])})\n" + ("\n".join(groups[key]) or "None") + "\n"
    title = f"Rose: daily report {now.date()} ({len(groups['good'])} shortlisted)"
    get(api, data=json.dumps({"title": title, "body": body[:64000]}).encode(), headers=auth)
    print(title)

if __name__ == "__main__":
    main()
