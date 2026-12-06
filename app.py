"""
app.py - P3 (Person 3) owns this file.

What this file is responsible for:
  1. serving the one web page            -> GET /
  2. "Log in with Mastodon" (OAuth)      -> GET /login, /callback, /logout
  3. the JSON API the page's JS calls    -> /api/posts, /api/authors,
                                            /api/refresh, /api/me

THE GOLDEN RULE
    The API reads from the DATABASE only.
    Only /api/refresh is allowed to talk to YouTube and Mastodon.
    That is why the site still shows posts when the internet is down.

Run it with:    python app.py        then open http://127.0.0.1:5000
"""


from flask import Flask, jsonify, redirect, render_template, request, session
from mastodon import Mastodon
from mastodon.errors import MastodonError, MastodonNetworkError, MastodonUnauthorizedError

# ---------------------------------------------------------------------------
# Keys  (Person 2's config.py reads them from .env, so no key is written in code)
# ---------------------------------------------------------------------------
from config import (
    FLASK_SECRET_KEY,
    MASTODON_BASE_URL,
    MASTODON_CLIENT_ID,
    MASTODON_CLIENT_SECRET,
    REDIRECT_URI,  # must match the Redirect URI registered on mastodon.social
)

# ---------------------------------------------------------------------------
# The other people's parts.  No fake data anywhere any more.
# ---------------------------------------------------------------------------
from db.database import create_table, get_authors, get_posts, save_posts   # Person 2
from fetchers.mastodon import fetch_mastodon                               # Person 1
from fetchers.youtube import fetch_youtube                                 # Person 1


# ---------------------------------------------------------------------------
# The app
# ---------------------------------------------------------------------------
app = Flask(__name__)
# Signs the session cookie that holds the user's Mastodon token.
app.secret_key = FLASK_SECRET_KEY or "development-only-key"

# Flask's session is a cookie in the user's browser. FLASK_SECRET_KEY signs it,
# so nobody can change or forge it - but its contents can still be read by
# whoever holds it. These two settings are what actually protect it:
app.config["SESSION_COOKIE_HTTPONLY"] = True   # JavaScript on the page cannot read it
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"  # other websites cannot make the browser send it
# (SESSION_COOKIE_SECURE belongs here too, but it needs HTTPS and we run on http://127.0.0.1.)

# The posts table must exist before any route runs. Doing it here, and not only
# in the __main__ block below, means it also happens under "flask run".
create_table()


def mastodon_client(access_token=None):
    """One place that builds a Mastodon connection, so the keys live here only."""
    return Mastodon(
        client_id=MASTODON_CLIENT_ID,
        client_secret=MASTODON_CLIENT_SECRET,
        api_base_url=MASTODON_BASE_URL,
        access_token=access_token,
        request_timeout=10,
    )


# ---------------------------------------------------------------------------
# Page and login routes
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    """Sends the empty page shell.  JavaScript fills it from the API."""
    return render_template("index.html")


@app.route("/login")
def login():
    """Sends the user to Mastodon's 'Authorize' page."""
    if not MASTODON_CLIENT_ID:
        return "No Mastodon keys in .env yet - see Step 2 of the plan.", 500
    url = mastodon_client().auth_request_url(
        client_id=MASTODON_CLIENT_ID,
        redirect_uris=REDIRECT_URI,
        scopes=["read"],
    )
    return redirect(url)


@app.route("/callback")
def callback():
    """Mastodon sends the user back here with a one-time code."""
    code = request.args.get("code")
    if not code:
        # The user pressed "Cancel" on the Authorize page.
        return redirect("/")
    try:
        client = mastodon_client()
        token = client.log_in(code=code, redirect_uri=REDIRECT_URI, scopes=["read"])
        # The token goes into Flask's session, which is a SIGNED COOKIE in the
        # user's browser: it cannot be forged or altered without
        # FLASK_SECRET_KEY, but whoever holds the cookie can read it.
        # The page's JavaScript cannot (SESSION_COOKIE_HTTPONLY above), and
        # /api/me deliberately returns only a name and true/false.
        session["mastodon_token"] = token
        session["mastodon_user"] = client.account_verify_credentials()["acct"]
    except MastodonError:
        session.clear()
    return redirect("/")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------------------------------------------------------------------
# API routes (always answer with JSON)
# ---------------------------------------------------------------------------
@app.route("/api/me")
def api_me():
    """Tells the page whether anyone is logged in."""
    return jsonify(
        {
            "logged_in": "mastodon_token" in session,
            "username": session.get("mastodon_user"),
        }
    )


@app.route("/api/posts")
def api_posts():
    """Reads from the database, with the filters the page asked for."""
    try:
        posts = get_posts(
            platform=request.args.get("platform") or None,
            author=request.args.get("author") or None,
            date_from=request.args.get("from") or None,
            date_to=request.args.get("to") or None,
        )
        return jsonify({"posts": posts})
    except Exception as error:
        return jsonify({"error": "Could not read the posts: %s" % error}), 500


@app.route("/api/authors")
def api_authors():
    """All author names, for Person 5's dropdown."""
    try:
        return jsonify({"authors": get_authors()})
    except Exception as error:
        return jsonify({"error": "Could not read the authors: %s" % error}), 500


@app.route("/api/refresh", methods=["POST"])
def api_refresh():
    """
    The ONLY route that talks to YouTube and Mastodon.

    One platform failing must never stop the other, so each fetcher sits in
    its own try/except and its problem goes into the "errors" list.
    """
    posts = []
    errors = []

    try:
        posts.extend(fetch_youtube(errors))
    except Exception as error:
        errors.append("YouTube: %s" % error)

    token = session.get("mastodon_token")
    if not token:
        errors.append("Not logged in to Mastodon - showing YouTube posts only.")
    else:
        try:
            posts.extend(fetch_mastodon(token))
        except MastodonUnauthorizedError:
            # The login expired or was revoked -> throw it away and ask again.
            session.clear()
            errors.append("Your Mastodon login expired. Please log in again.")
        except MastodonNetworkError:
            errors.append("No connection to Mastodon, showing saved posts.")
        except Exception as error:
            errors.append("Mastodon: %s" % error)

    try:
        new_posts = save_posts(posts)
    except Exception as error:
        return jsonify({"new_posts": 0, "errors": errors + ["Database: %s" % error]}), 500

    return jsonify({"new_posts": new_posts, "errors": errors})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
