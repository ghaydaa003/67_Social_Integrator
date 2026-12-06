"""
Fake posts for testing before the real fetchers work.

Every post follows Agreement 1 (option B: media list).
The media links are real, free test files, so images and videos
actually load on the page.

Test cases (Agreement 4):
  1. YouTube  - normal video
  2. YouTube  - video with a very long title
  3. Mastodon - text only, no media
  4. Mastodon - one image
  5. Mastodon - four images
  6. Mastodon - one video
  7. Mastodon - broken image link (tests "Media unavailable")
  8. Mastodon - same post_id as #3 (tests that duplicates are skipped)

Authors (two per platform, so the author filter can be tested):
  YouTube:  "Space News Daily", "Cairo Cooks"
  Mastodon: "Nile Photography", "Tech Bits"
"""

FAKE_POSTS = [
    # 1. YouTube - normal video
    {
        "platform": "youtube",
        "post_id": "aqz-KE-bpKQ",
        "author": "Space News Daily",
        "content": "Big Buck Bunny - a short open movie",
        "timestamp": "2026-12-01T10:00:00Z",
        "post_url": "https://www.youtube.com/watch?v=aqz-KE-bpKQ",
        "media": [
            {
                "type": "youtube",
                "url": "https://www.youtube.com/embed/aqz-KE-bpKQ",
                "thumbnail": "https://i.ytimg.com/vi/aqz-KE-bpKQ/hqdefault.jpg",
            }
        ],
    },
    # 2. YouTube - very long title
    {
        "platform": "youtube",
        "post_id": "jNQXAC9IVRw",
        "author": "Cairo Cooks",
        "content": (
            "The complete beginner's guide to making koshari at home: "
            "rice, lentils, pasta, crispy onions and the perfect tomato sauce, "
            "step by step, with every mistake we made so you don't have to"
        ),
        "timestamp": "2026-12-03T15:30:00Z",
        "post_url": "https://www.youtube.com/watch?v=jNQXAC9IVRw",
        "media": [
            {
                "type": "youtube",
                "url": "https://www.youtube.com/embed/jNQXAC9IVRw",
                "thumbnail": "https://i.ytimg.com/vi/jNQXAC9IVRw/hqdefault.jpg",
            }
        ],
    },
    # 3. Mastodon - text only
    {
        "platform": "mastodon",
        "post_id": "113500000003",
        "author": "Tech Bits",
        "content": "Reminder: always keep your API keys in a .env file, never in your code.",
        "timestamp": "2026-12-02T08:15:00Z",
        "post_url": "https://mastodon.social/@techbits/113500000003",
        "media": [],
    },
    # 4. Mastodon - one image
    {
        "platform": "mastodon",
        "post_id": "113500000004",
        "author": "Nile Photography",
        "content": "Sunset over the river tonight.",
        "timestamp": "2026-12-04T17:45:00Z",
        "post_url": "https://mastodon.social/@nilephoto/113500000004",
        "media": [
            {
                "type": "image",
                "url": "https://picsum.photos/id/1015/800/600",
                "thumbnail": "https://picsum.photos/id/1015/200/150",
            }
        ],
    },
    # 5. Mastodon - four images
    {
        "platform": "mastodon",
        "post_id": "113500000005",
        "author": "Nile Photography",
        "content": "Four shots from this weekend's trip.",
        "timestamp": "2026-12-05T12:00:00Z",
        "post_url": "https://mastodon.social/@nilephoto/113500000005",
        "media": [
            {
                "type": "image",
                "url": "https://picsum.photos/id/1016/800/600",
                "thumbnail": "https://picsum.photos/id/1016/200/150",
            },
            {
                "type": "image",
                "url": "https://picsum.photos/id/1018/800/600",
                "thumbnail": "https://picsum.photos/id/1018/200/150",
            },
            {
                "type": "image",
                "url": "https://picsum.photos/id/1039/800/600",
                "thumbnail": "https://picsum.photos/id/1039/200/150",
            },
            {
                "type": "image",
                "url": "https://picsum.photos/id/1043/800/600",
                "thumbnail": "https://picsum.photos/id/1043/200/150",
            },
        ],
    },
    # 6. Mastodon - one video
    {
        "platform": "mastodon",
        "post_id": "113500000006",
        "author": "Tech Bits",
        "content": "Short clip: a flower opening (free test video).",
        "timestamp": "2026-12-06T09:20:00Z",
        "post_url": "https://mastodon.social/@techbits/113500000006",
        "media": [
            {
                "type": "video",
                "url": "https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4",
                "thumbnail": "https://picsum.photos/id/152/200/150",
            }
        ],
    },
    # 7. Mastodon - broken image link
    {
        "platform": "mastodon",
        "post_id": "113500000007",
        "author": "Nile Photography",
        "content": "This image link is broken on purpose (should show 'Media unavailable').",
        "timestamp": "2026-11-30T20:00:00Z",
        "post_url": "https://mastodon.social/@nilephoto/113500000007",
        "media": [
            {
                "type": "image",
                "url": "https://example.invalid/missing-photo.jpg",
                "thumbnail": "",
            }
        ],
    },
    # 8. Mastodon - DUPLICATE of #3 (same platform + post_id)
    {
        "platform": "mastodon",
        "post_id": "113500000003",
        "author": "Tech Bits",
        "content": "Reminder: always keep your API keys in a .env file, never in your code.",
        "timestamp": "2026-12-02T08:15:00Z",
        "post_url": "https://mastodon.social/@techbits/113500000003",
        "media": [],
    },
]
