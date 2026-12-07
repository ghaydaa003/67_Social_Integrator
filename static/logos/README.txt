P4 - Person 4 owns this folder.

youtube.svg and mastodon.svg are simple placeholder marks drawn by hand:
a red tile with a play triangle, and a purple tile with an "m". They are
NOT the official brand logos.

If you want the real logos, download them from each platform's own brand
page and save them here with exactly these two file names. Nothing in the
code changes - cards.js builds the path from the post's "platform" value:

    "/static/logos/" + post.platform + ".svg"
