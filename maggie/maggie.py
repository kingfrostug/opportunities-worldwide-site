"""Maggie: finds new opportunity posts and reports them as a GitHub issue for a person to check."""
import json, os, re, time, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_PER_RUN, MAX_AGE_DAYS = 25, 7

def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "MaggieBot/1.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def parse(xml, now):
    found = []
    for item in ET.fromstring(xml).iter("item"):
        title = re.sub(r"[\[\]<>@#`]", "", item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        date = item.findtext("pubDate")
        if date and now - parsedate_to_datetime(date).timestamp() > MAX_AGE_DAYS * 86400:
            continue
        if title and re.fullmatch(r"https?://[^\s()<>]+", link):
            found.append((title, link))
    return found

def main():
    repo, token = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
    api = f"https://api.github.com/repos/{repo}/issues"
    auth = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    # links already reported, read from Maggie's earlier issues
    seen = set()
    for page in range(1, 11):
        issues = json.loads(get(f"{api}?state=all&creator=github-actions%5Bbot%5D&per_page=100&page={page}", headers=auth))
        for i in issues:
            seen.update(re.findall(r"\]\((https?://[^\s)]+)\)", i.get("body") or ""))
        if len(issues) < 100:
            break
    new, failed, sources = [], [], 0
    for line in open(os.path.join(HERE, "sources.txt")):
        url = line.strip()
        if not url or url.startswith("#"):
            continue
        sources += 1
        try:
            for title, link in parse(get(url), time.time()):
                if link not in seen:
                    seen.add(link)
                    new.append((title, link))
        except Exception as e:
            failed.append(f"{url} ({type(e).__name__})")
    for f in failed:
        print("Could not read:", f)
    if sources and len(failed) == sources:
        raise SystemExit("No source could be read")
    if not new:
        print("Nothing new")
        return
    owner = repo.split("/")[0]
    body = f"@{owner} Maggie found these. They are NOT verified. Check each on the provider's official page before adding it.\n\n"
    body += "\n".join(f"- [ ] [{t}]({u})" for t, u in new[:MAX_PER_RUN])
    if failed:
        body += "\n\nSources that could not be read: " + ", ".join(failed)
    title = f"Maggie: {min(len(new), MAX_PER_RUN)} new opportunities to check"
    get(api, data=json.dumps({"title": title, "body": body}).encode(), headers=auth)
    print(title)

if __name__ == "__main__":
    main()
