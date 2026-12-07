# Social Media Integrator

A small website that collects the newest posts from **YouTube** and **Mastodon**,
saves them in one database, and shows them together on a single page, newest first.

NETW903 group project. Each part of the project is owned by one member, and the
owner is written at the top of every file.

---

## 1. Platforms chosen

| Platform | Why |
|---|---|
| **YouTube** | Free API key, no payment card needed, and every post is a video, which covers the "photos and videos" requirement on its own. |
| **Mastodon** | Free, open API with a real "log in with your social account" flow, and its posts carry images and videos as public links we can show directly. |

We did not use X (it charges per request), Reddit (closed to new API access in
October 2026) or Meta (needs a business account and only shows your own posts).

## 2. Refresh mode

We fetch the **latest** posts, not the most popular ones:

- YouTube: the newest uploads from each channel listed in `channels.py`.
- Mastodon: the newest posts in the logged-in user's home timeline.

This matches the requirement that the combined feed is ordered by date and time.

## 3. How to run it

```
git clone https://github.com/ghaydaa003/67_Social_Integrator.git
cd 67_Social_Integrator
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to a new file called `.env` and fill in the values:

| Name | Where it comes from |
|---|---|
| `YOUTUBE_API_KEY` | console.cloud.google.com, YouTube Data API v3, Credentials, API key |
| `MASTODON_BASE_URL` | `https://mastodon.social` |
| `MASTODON_CLIENT_ID` | mastodon.social, Preferences, Development, our registered application |
| `MASTODON_CLIENT_SECRET` | the same page |
| `MASTODON_TEST_TOKEN` | the same page, for testing the fetcher without logging in |
| `FLASK_SECRET_KEY` | any long random text |

Then start it:

```
python app.py
```

Open <http://127.0.0.1:5000>, click **Log in with Mastodon**, approve the request
on Mastodon, and press **Refresh**.

Without logging in, the site still works: YouTube posts and everything already
saved are shown, and a login button appears.

To test one fetcher on its own, run it as a module from the project folder:

```
python -m fetchers.mastodon
python -m fetchers.youtube
```

(`python fetchers/mastodon.py` does not work: the file has the same name as the
`mastodon` library, so Python would import the file instead of the library.)

## 4. Project structure

Each file has one job and one owner, so no file does two things at once.

```
app.py              P3  web server: page routes, login routes, JSON API
config.py           P2  reads the secret keys from .env
channels.py         P1  the list of YouTube channels we follow
fake_posts.py       --  example posts for testing before the fetchers run
.env                --  the secret keys (never uploaded)
.env.example        P2  the same names with empty values (uploaded)
.gitignore          --  what git must never upload
requirements.txt    --  the libraries this project needs
README.md           P2  this file
fetchers/
  youtube.py        P1  newest videos from each channel
  mastodon.py       P1  newest posts from the home timeline
db/
  database.py       P2  creates the table, saves posts, reads posts
templates/
  index.html        P4/P5  the page shell
static/
  style.css         P4  colours and layout
  cards.js          P4  renderPosts(posts): draws one card per post
  app.js            P5  calls the API: posts, filters, refresh, login status
  logos/            P4  the YouTube and Mastodon logos
```

Both fetchers return the **same dictionary**, whichever platform a post came from:

```python
{
  "platform":  "youtube" | "mastodon",
  "post_id":   "the platform's own id",
  "author":    "channel or account name",
  "content":   "plain text",
  "timestamp": "2026-12-06T09:20:00Z",   # ISO, UTC, always text
  "post_url":  "link to the original post",
  "media": [ {"type": "image"|"video"|"youtube", "url": "...", "thumbnail": "..."} ]
}
```

Because of this, the database, the API and the page never need to know where a
post came from, apart from showing the right logo and colour.

## 5. The database

One SQLite file, `posts.db`, with one table:

```sql
CREATE TABLE IF NOT EXISTS posts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    platform    TEXT NOT NULL,
    post_id     TEXT NOT NULL,
    author      TEXT,
    content     TEXT,
    timestamp   TEXT NOT NULL,
    post_url    TEXT,
    media       TEXT,          -- the media list, stored as JSON text
    fetched_at  TEXT,
    UNIQUE (platform, post_id)
);
```

**How duplicates are prevented.** A post is identified by its platform plus the
platform's own id, and `UNIQUE (platform, post_id)` makes that pair unique. Saving
uses `INSERT OR IGNORE`, so a post we already have is skipped instead of causing an
error, and `save_posts()` returns how many rows were really new. Pressing Refresh
twice therefore adds nothing the second time. (Tested: 20 posts saved, then 0.)

**Why the timestamp is text in one fixed format.** SQLite has no date type, so
`ORDER BY timestamp DESC` is really an alphabetical sort. Mastodon's library hands
us a Python `datetime` object, which would be stored as `2026-12-03 18:00:00+00:00`
with a space, while YouTube's dates arrive as `2026-12-03T15:30:00Z` with a T.
Mixing the two silently breaks both the ordering and the date filters, because a
space sorts before the letter T. `fetchers/mastodon.py` therefore converts every
date to the `...T...Z` form before it is saved.

## 6. Data flow

1. The user opens `/`. Flask sends one empty page.
2. The page's JavaScript calls `/api/posts`, `/api/authors` and `/api/me`.
3. `/api/posts` reads from **the database** and returns JSON. It never contacts
   YouTube or Mastodon.
4. The JavaScript draws one card per post.
5. When the user presses **Refresh**, the page calls `POST /api/refresh`. That is
   the only route that contacts the platforms: it runs both fetchers, each one
   inside its own `try`/`except`, saves whatever came back, and answers with how
   many posts were new and a list of any problems.
6. The page then loads `/api/posts` again and redraws.

Because the page only ever reads the database, the site still shows every saved
post when the internet is down or a platform is failing.

## 7. Security

- **No key is written in the code.** They live in `.env`, which is listed in
  `.gitignore` and has never been committed. `config.py` reads them and every
  other file imports them from there. `.env.example` shows the names only.
- **The Mastodon token is kept in Flask's session**, which is a cookie in the
  user's browser, signed with `FLASK_SECRET_KEY`: nobody can forge or change it,
  but it is not encrypted. The page's JavaScript cannot read it (`HttpOnly`),
  other websites cannot make the browser send it (`SameSite=Lax`), and
  `/api/me` returns only a name and true/false.
- **We ask for the `read` scope only.** The app cannot post, follow or delete
  anything on the user's behalf.
- **SQL uses `?` placeholders**, never text pasted into the query, so a filter
  value cannot change the meaning of the SQL (SQL injection).
- **Post text is inserted with `textContent`**, not `innerHTML`, so text written
  by a stranger on the internet cannot run as code on our page.
- If the Mastodon login expires or is refused (401), the session is cleared and
  the user is asked to log in again.

## 8. Known limits

- YouTube shows only the channels listed in `channels.py`; there is no YouTube
  login, because reading public channels needs only an API key.
- Mastodon shows only the home timeline of the user who is logged in, so the feed
  depends on who that account follows.
- A refresh brings the newest 10 videos per channel and the newest 20 Mastodon
  posts; older posts are only in the database if a previous refresh saved them.
- The free YouTube quota is 10,000 units a day. Each channel costs 2 units per
  refresh, so the limit is far away, but it is shared by the whole project.
- Mastodon media is linked, not downloaded, so a post whose media is deleted on
  the server shows "media unavailable".
