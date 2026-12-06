"""
fetchers/youtube.py  (Person 1)

Reads the newest videos from the channels listed in channels.py and turns
each one into the common post format (Agreement 1).

    fetch_youtube() -> list of posts

YouTube needs only an API key, because we read public channels - nobody
logs in. The key is in .env and reaches us through config.py.

Quota: the free key allows 10,000 "units" a day. We use 2 units per channel
(one channels.list + one playlistItems.list). We never call search.list,
which costs 100 units for a single call.
"""

import requests

from channels import CHANNELS, VIDEOS_PER_CHANNEL
from config import YOUTUBE_API_KEY

API_URL = "https://www.googleapis.com/youtube/v3/"


def _get(endpoint, params):
    """
    One place for every call to YouTube, so the error handling is written once.

    Raises RuntimeError with a readable message. Person 3's /api/refresh
    catches it, puts it in the "errors" list, and still shows Mastodon posts.
    """
    params = dict(params)
    params["key"] = YOUTUBE_API_KEY

    try:
        response = requests.get(API_URL + endpoint, params=params, timeout=10)
    except requests.exceptions.Timeout:
        raise RuntimeError("YouTube is too slow to answer. Showing saved posts.")
    except requests.exceptions.ConnectionError:
        raise RuntimeError("No connection to YouTube. Showing saved posts.")

    if response.status_code in (400, 403):
        # Tested against the real API: a WRONG key answers 400, not 403.
        # 403 means the key is fine but something else is blocking us -
        # quota used up, or the API not switched on for that project.
        raise RuntimeError(_key_problem(response))
    if response.status_code == 429:
        raise RuntimeError("Too many YouTube requests. Try again in a few minutes.")
    if response.status_code != 200:
        raise RuntimeError("YouTube answered with error %s." % response.status_code)

    return response.json()


def _key_problem(response):
    """Turn YouTube's own explanation into a sentence we can show the user."""
    reason = ""
    try:
        error = response.json().get("error") or {}
        reason = ((error.get("errors") or [{}])[0]).get("reason", "")
    except ValueError:
        pass                      # the answer was not JSON at all

    if reason in ("quotaExceeded", "dailyLimitExceeded"):
        return "YouTube daily quota is used up. It resets at midnight Pacific time."
    if reason == "accessNotConfigured":
        return "YouTube Data API v3 is not switched on for this key's project."
    if response.status_code == 400 or reason in ("badRequest", "keyInvalid"):
        return "YouTube key is not valid. Check YOUTUBE_API_KEY in .env."
    return "YouTube refused the request. Check the key and its restrictions."


def _uploads_playlist(handle):
    """
    Every channel has a hidden playlist holding all its uploads.
    Returns (playlist_id, channel_title), or (None, None) if the handle is wrong.
    Costs 1 unit.
    """
    data = _get("channels", {"part": "contentDetails,snippet", "forHandle": handle})
    items = data.get("items") or []
    if not items:
        return None, None
    channel = items[0]
    playlist_id = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    title = channel["snippet"].get("title", handle)
    return playlist_id, title


def _thumbnail(thumbnails):
    """Pick the best picture YouTube offers for the video."""
    for size in ("high", "medium", "default"):
        if size in thumbnails:
            return thumbnails[size].get("url", "")
    return ""


def _videos_from_playlist(playlist_id, channel_title):
    """The newest videos in that playlist, as posts. Costs 1 unit."""
    data = _get(
        "playlistItems",
        {
            "part": "snippet,contentDetails",
            "playlistId": playlist_id,
            "maxResults": VIDEOS_PER_CHANNEL,
        },
    )

    posts = []
    for item in data.get("items") or []:
        snippet = item.get("snippet") or {}
        details = item.get("contentDetails") or {}

        video_id = details.get("videoId") or snippet.get("resourceId", {}).get("videoId")
        if not video_id:
            continue                        # private or deleted video: skip it

        title = snippet.get("title", "")
        description = snippet.get("description", "")
        content = title
        if description:
            # Descriptions can be enormous; the card only needs a taste of it.
            content = title + " - " + description[:300]

        posts.append(
            {
                "platform": "youtube",
                "post_id": video_id,
                "author": snippet.get("channelTitle") or channel_title,
                "content": content,
                # YouTube already sends the date as text in our format.
                "timestamp": details.get("videoPublishedAt") or snippet.get("publishedAt", ""),
                "post_url": "https://www.youtube.com/watch?v=" + video_id,
                "media": [
                    {
                        "type": "youtube",
                        "url": "https://www.youtube.com/embed/" + video_id,
                        "thumbnail": _thumbnail(snippet.get("thumbnails") or {}),
                    }
                ],
            }
        )
    return posts


def fetch_youtube(errors=None):
    """
    The newest videos from every channel in channels.py, in the common format.

    A channel whose handle is wrong is skipped, so one typo does not stop the
    others - but the skip is not silent: pass the list that /api/refresh shows
    to the user as "errors" and the channel's name is added to it.
    A key or network problem stops everything and is raised, because it
    affects every channel equally.
    """
    if not YOUTUBE_API_KEY:
        raise RuntimeError("No YouTube API key: YOUTUBE_API_KEY is empty in .env.")

    posts = []
    for handle in CHANNELS:
        playlist_id, channel_title = _uploads_playlist(handle)
        if not playlist_id:
            if errors is not None:
                errors.append("YouTube: no channel found for %s - check the handle "
                              "in channels.py." % handle)
            continue
        posts.extend(_videos_from_playlist(playlist_id, channel_title))
    return posts


if __name__ == "__main__":
    # Test this file on its own:  python -m fetchers.youtube
    import sys

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    for post in fetch_youtube():
        print(post["timestamp"], "|", post["author"], "|", post["post_id"])
        print("   ", post["content"][:80])
