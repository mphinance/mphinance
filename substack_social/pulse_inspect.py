"""Quick: peek at the /profile/posts response shape for one author to confirm engagement fields."""
import os, sys, json, requests

SID = os.environ["SUBSTACK_SID"]
session = requests.Session()
session.cookies.set("substack.sid", SID, domain=".substack.com")
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}

# Pick a known active author — use the first ID from /feed/following
r = session.get("https://substack.com/api/v1/feed/following?limit=5", headers=H, timeout=10)
ids = r.json()
print(f"sample follow ids: {ids[:3]}")

# Fetch posts for the first non-self author
for uid in ids:
    if uid == 108093971:  # self
        continue
    r2 = session.get(f"https://substack.com/api/v1/profile/posts?profile_user_id={uid}", headers=H, timeout=15)
    if r2.status_code != 200:
        print(f"{uid}: {r2.status_code}")
        continue
    posts = r2.json().get("posts", [])
    if not posts:
        continue
    p = posts[0]
    print(f"\nAuthor {uid} — first post keys:")
    print(sorted(p.keys()))
    print(f"\nSample values:")
    for k in ["id", "title", "post_date", "reaction_count", "comment_count", "restacks_count",
             "reactions", "truncated_body_text", "canonical_url", "publishedBylines"]:
        v = p.get(k)
        if isinstance(v, str) and len(v) > 100:
            v = v[:100] + "..."
        print(f"  {k}: {v}")
    break
