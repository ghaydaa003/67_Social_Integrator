"""
fetchers/mastodon.py  (Person 1)

Reads the logged-in user's home timeline (the posts from the accounts they
follow) and turns every post into the common post format (Agreement 1), so
the rest of the app never has to know it came from Mastodon.

    fetch_mastodon(access_token) -> list of posts

The access token comes from Person 3's login and belongs to the user who is
logged in. To test this file on its own, before the login exists, run it
directly: it falls back to MASTODON_TEST_TOKEN from .env.
"""

from datetime import timezone

from bs4 import BeautifulSoup
from mastodon import Mastodon

from config import MASTODON_BASE_URL

# How many posts to ask for. Mastodon allows up to 40 per request.
TIMELINE_LIMIT = 20


def _to_iso_z(value):
    """
    Mastodon gives the date as a Python datetime object, NOT as text.

    Everything else in the project stores the date as text in one single
    format ("2026-12-03T15:30:00Z"). If we saved the raw object instead,
    it would be stored as "2026-12-03 18:00:00+00:00" - a space instead of
    the T - and then sorting "newest first" and the date filters would both
    go quietly wrong, because the database compares that text letter by
    letter. So we convert it here, once.
    """
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _plain_text(html):
    """
    Mastodon post text arrives as HTML. Turn it into plain readable text.

    Two traps here:
      * "</p><p>" must become a space, or the last word of one paragraph is
        glued to the first word of the next.
      * A hashtag is written as "#<span>cats</span>", so a plain
        get_text(separator=" ") turns "#cats" into "# cats". We add the
        spaces ourselves, only where a paragraph or a line break ends.
    """
    if not html:
        return ""
    soup = BeautifulSoup(html, "html.parser")
    for line_break in soup.find_all("br"):
        line_break.replace_with(" ")
    for paragraph in soup.find_all("p"):
        paragraph.append(" ")
    # split()/join() collapses any run of spaces or newlines into one space
    return " ".join(soup.get_text().split())


def _media_list(attachments):
    """
    Turn Mastodon's attachments into our media boxes.

    Careful: attachment["type"] is not a plain string, it is a special value
    from the library. It COMPARES equal to "image", but if you save it
    directly you get "MediaAttachmentType.IMAGE" in the database. So we
    compare it and write our own plain text instead.
    """
    media = []
    for attachment in attachments:
        kind = attachment.get("type")
        if kind == "image":
            our_type = "image"
        elif kind == "video" or kind == "gifv":   # a gifv is a short silent video
            our_type = "video"
        else:
            continue                              # audio or unknown: skip it

        url = attachment.get("url")
        if not url:
            continue
        media.append(
            {
                "type": our_type,
                "url": url,
                "thumbnail": attachment.get("preview_url") or "",
            }
        )
    return media


def _author_name(account):
    """Prefer the display name ('Ada Lovelace'); fall back to the @handle."""
    return account.get("display_name") or account.get("acct") or account.get("username") or "Unknown"


def fetch_mastodon(access_token, limit=TIMELINE_LIMIT):
    """
    Return the newest posts from the home timeline, in the common format.

    Anything that goes wrong (no internet, expired login, Mastodon down)
    is raised as a Mastodon error and handled by Person 3's /api/refresh.
    """
    client = Mastodon(
        access_token=access_token,
        api_base_url=MASTODON_BASE_URL,
        request_timeout=10,          # never hang forever on a slow network
    )

    posts = []
    for item in client.timeline_home(limit=limit):
        # A boost (repost) carries the real post inside "reblog". We want the
        # original: its author, its text and its media - not the booster's.
        post = item.get("reblog") or item
        account = post.get("account") or {}

        posts.append(
            {
                "platform": "mastodon",
                "post_id": str(post.get("id", "")),
                "author": _author_name(account),
                "content": _plain_text(post.get("content")),
                "timestamp": _to_iso_z(post["created_at"]),
                "post_url": post.get("url") or post.get("uri") or "",
                "media": _media_list(post.get("media_attachments") or []),
            }
        )
    return posts


if __name__ == "__main__":
    # Test this file on its own, FROM THE MAIN PROJECT FOLDER:
    #     python -m fetchers.mastodon
    # Not 'python fetchers/mastodon.py': this file is called mastodon.py,
    # the same as the library, so Python would import this file instead of
    # the library and fail with an ImportError.
    import sys

    from config import MASTODON_TEST_TOKEN

    # The Windows console cannot print every character people post (emoji,
    # Arabic, Chinese). Without this line, printing a post can crash with a
    # UnicodeEncodeError - which is the console's fault, not the fetcher's.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    for post in fetch_mastodon(MASTODON_TEST_TOKEN):
        print(post["timestamp"], "|", post["author"], "|", len(post["media"]), "media")
        print("   ", post["content"][:80])
