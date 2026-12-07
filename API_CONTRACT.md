# API contract

What `app.py` answers, and the exact words and shapes it answers with.
Person 5 builds `static/app.js` against this file. Person 4 only needs
section 3, the post object.

Owner: Person 3. Base URL: `http://127.0.0.1:5000`

## 1. The three rules

1. **The names never change.** Not the routes, not the filter words, not the
   keys inside the JSON. A typo on either side fails silently: you get an
   empty feed, not an error message.
2. **Every API route answers a JSON object**, never a bare list, even when
   something goes wrong. So read `data.posts` and `data.authors`, not the
   reply itself.
3. **The API only ever reads the database.** `POST /api/refresh` is the one
   route that contacts YouTube and Mastodon. That is why the page still
   shows posts with the Wi-Fi off.

Anyone who needs one of these changed says so in the group chat first, and
this file is updated before any code is.

## 2. The routes

| Route | Answers with | Notes |
|---|---|---|
| `GET /api/posts` | `{"posts": [ ... ]}`, newest first | Takes the four filters in section 4. No filters means everything. |
| `GET /api/authors` | `{"authors": [ ... ]}`, names A-Z | For the author dropdown. Only authors already in the database. |
| `POST /api/refresh` | `{"new_posts": 7, "errors": []}` | Must be POST. Can take a few seconds. |
| `GET /api/me` | `{"logged_in": true, "username": "..."}` | `username` is `null` when logged out. |
| `GET /login` | a redirect to mastodon.social | A plain link. Never fetch it. |
| `GET /logout` | a redirect to `/` | A plain link. Never fetch it. |

Two more routes exist but the page never calls them: `GET /` sends the page
itself, and `GET /callback` is where Mastodon returns the user after they
press Authorize. Eight routes in total.

> **The one that catches people:** `/login` and `/logout` are links, not
> fetches. They send the browser to another website and back.
> `fetch("/login")` looks like it works, returns nothing useful, and leaves
> the user logged out. Write them as `<a href="/login">` in the top bar.

## 3. The post object

Every post inside `{"posts": [...]}` has these seven keys, whatever platform
it came from. This is the only shape `renderPosts()` ever receives.

```json
{
  "platform":  "youtube",
  "post_id":   "jNQXAC9IVRw",
  "author":    "Cairo Cooks",
  "content":   "The complete beginner's guide to making koshari at home...",
  "timestamp": "2026-12-03T15:30:00Z",
  "post_url":  "https://www.youtube.com/watch?v=jNQXAC9IVRw",
  "media": [
    {
      "type":      "youtube",
      "url":       "https://www.youtube.com/embed/jNQXAC9IVRw",
      "thumbnail": "https://i.ytimg.com/vi/jNQXAC9IVRw/hqdefault.jpg"
    }
  ]
}
```

| Key | Always | What to do with it |
|---|---|---|
| `platform` | `"youtube"` or `"mastodon"` | Picks the logo and the left border colour. |
| `post_id` | text | The platform's own id. Unique per platform. |
| `author` | text | Card header. Matches the dropdown values exactly. |
| `content` | plain text | Already stripped of HTML. Use `textContent`, never `innerHTML`. |
| `timestamp` | `2026-12-03T15:30:00Z` | UTC, always this format. `new Date(p.timestamp)` parses it. |
| `post_url` | link | "Open original" link on the card. |
| `media` | a list, possibly empty | One entry per picture or video. `[]` means text-only: draw nothing. |

### Inside `media`

| `type` | `url` holds | Draw it as |
|---|---|---|
| `youtube` | an embed link | `<iframe src="...">` |
| `image` | a picture link | `<img src="...">`, up to 4 in a grid |
| `video` | an `.mp4` link | `<video controls poster="thumbnail">` |

Mastodon's `gifv` counts as `video`; the fetcher converts it before it ever
reaches the page.

## 4. The four filters

All optional, all combine, all on `/api/posts`. An empty value is the same as
not sending it.

| Write exactly | Value | Not |
|---|---|---|
| `platform` | `youtube` or `mastodon` | ~~source~~, ~~site~~ |
| `author` | a name from `/api/authors` | ~~user~~, ~~account~~ |
| `from` | `2026-12-04` | ~~date_from~~, ~~start~~ |
| `to` | `2026-12-06` | ~~date_to~~, ~~end~~ |

Dates are whole days and both ends are included, so
`from=2026-12-06&to=2026-12-06` returns that one day. Send a date picker's
value straight through: its format already matches.

### Tested against the real database

With seven posts saved, these are the answers it actually gave:

| Request | Posts |
|---|---|
| `/api/posts` | 7 |
| `/api/posts?platform=mastodon` | 5 |
| `/api/posts?platform=youtube` | 2 |
| `/api/posts?from=2026-12-04` | 3 |
| `/api/posts?to=2026-12-02` | 3 |
| `/api/posts?from=2026-12-06&to=2026-12-06` | 1 |
| `/api/posts?author=Nobody` | 0 |

## 5. Ready to paste

Load the feed, with filters:

```javascript
async function loadPosts() {
  const params = new URLSearchParams();
  const platform = document.getElementById("filter-platform").value;
  const author   = document.getElementById("filter-author").value;
  const from     = document.getElementById("filter-from").value;
  const to       = document.getElementById("filter-to").value;

  if (platform) params.set("platform", platform);
  if (author)   params.set("author", author);
  if (from)     params.set("from", from);
  if (to)       params.set("to", to);

  try {
    const res = await fetch("/api/posts?" + params.toString());
    if (!res.ok) throw new Error("server said " + res.status);
    const data  = await res.json();
    const posts = data.posts;               // the reply is {"posts": [ ... ]}
    renderPosts(posts);                     // Person 4's function
    if (posts.length === 0) showMessage("No posts match these filters.");
  } catch (err) {
    showMessage("Could not load posts: " + err.message);
  }
}
```

The refresh button:

```javascript
async function refresh() {
  const button = document.getElementById("refresh-button");
  button.disabled = true;
  button.textContent = "Refreshing...";
  try {
    const res  = await fetch("/api/refresh", { method: "POST" });
    const data = await res.json();
    showMessage(data.new_posts + " new posts");
    if (data.errors.length > 0) showMessage(data.errors.join(" "));
    await loadPosts();
  } catch (err) {
    showMessage("Refresh failed: " + err.message);
  } finally {
    button.disabled = false;
    button.textContent = "Refresh";
  }
}
```

Login state and the author dropdown, on page load:

```javascript
async function startUp() {
  const me = await (await fetch("/api/me")).json();
  document.getElementById("login-area").innerHTML = me.logged_in
    ? 'Logged in as @' + me.username + ' <a href="/logout">Log out</a>'
    : '<a href="/login">Log in with Mastodon</a>';

  const authors  = (await (await fetch("/api/authors")).json()).authors;
  const dropdown = document.getElementById("filter-author");
  for (const name of authors) {
    const option = document.createElement("option");
    option.value = name;
    option.textContent = name;
    dropdown.appendChild(option);
  }

  await loadPosts();
}
startUp();
```

## 6. The states to handle

| When | You get | Show |
|---|---|---|
| Nobody logged in | `logged_in: false`, YouTube posts still load | The "Log in with Mastodon" link. Not an error. |
| Refresh while logged out | `errors: ["Not logged in to Mastodon..."]` | The message. It is normal, not a failure. |
| Login expired | `errors: ["Your Mastodon login expired..."]` | The message, then call `/api/me` again: the server has already logged them out. |
| One platform down | `errors` has one entry, `new_posts` still counts the other | Both: the message and the new posts. |
| Database problem | status 500 and `{"error": "..."}` | Check `res.ok` before `res.json()`, or you print "undefined". |
| Filters match nothing | `{"posts": []}` with status 200 | "No posts match these filters", not a blank page. |

## 7. What is working today

| Part | State | Meaning for you |
|---|---|---|
| All 8 routes | live | Build against them now. |
| Mastodon login | live | Tested end to end with a real account. |
| Database, filters, de-duplication | live | Real SQLite, not fake data. |
| The fetchers | live | Mastodon brings real posts. |
| YouTube | waiting on a key | `/api/refresh` reports the missing key and still returns Mastodon posts. |

To run it: `python app.py` in the project folder, then open
<http://127.0.0.1:5000>. Open `/api/posts` in the browser to see exactly what
your JavaScript receives.
