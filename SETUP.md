# Setting the project up on your own laptop

For everyone on the team. Follow it once, top to bottom. It takes about
fifteen minutes, most of which is waiting for `pip`.

If you get stuck, find the error message in **"When it goes wrong"** at the
bottom. Nearly every problem is one of four things.

---

## Before you start

**You need three things.**

1. **Python 3.10 or newer.** Check what you have:

   ```
   python --version
   ```

   If that says 3.9 or lower, or says nothing at all, install Python from
   python.org first. On Windows, tick **"Add Python to PATH"** on the first
   screen of the installer - if you miss it, nothing below will work.

2. **Git.** Check with `git --version`. If it's missing, get it from
   git-scm.com.

3. **A private message from Ghaydaa** containing six values. It is not on
   GitHub and it never will be. Keep it where you can copy from it - you
   need it at step 5.

   If you haven't got it, ask before you start. You can finish steps 1-4
   without it, but the app won't run.

**You also need a mastodon.social account**, your own, free, takes two minutes
at <https://mastodon.social>. Step 7 explains why.

---

## Step 1 - Pick a folder

Go to wherever you keep your projects. Anywhere is fine, but **avoid OneDrive
and Desktop** - OneDrive syncs the `venv` folder in the background and that
makes everything slow and occasionally corrupt.

```
cd D:\projects
```

Mac or Linux:

```
cd ~/projects
```

## Step 2 - Download the code

```
git clone https://github.com/ghaydaa003/67_Social_Integrator.git
```

```
cd 67_Social_Integrator
```

You now have twenty files. There is no `.env` and no database - you make
those yourself in steps 5 and 8. That is deliberate.

## Step 3 - Make a virtual environment

A virtual environment is a private folder of Python packages that belongs to
this project only. Without one, you install the project's twenty packages
into your system Python, where they can collide with other coursework.

```
python -m venv venv
```

This takes about ten seconds and creates a `venv` folder. It is in
`.gitignore`, so it never gets pushed.

**Now switch it on.** This is the step people forget, and it causes most of
the errors further down.

Windows, PowerShell:

```
.\venv\Scripts\Activate.ps1
```

Mac or Linux:

```
source venv/bin/activate
```

**Your prompt must now start with `(venv)`.** Like this:

```
(venv) PS D:\projects\67_Social_Integrator>
```

If it doesn't, the rest of this will fail in confusing ways. See the
troubleshooting section - "running scripts is disabled" is the usual cause on
Windows.

## Step 4 - Install the packages

```
pip install -r requirements.txt
```

Twenty packages, about a minute on decent internet. Flask, Mastodon.py,
requests, BeautifulSoup and their dependencies. You'll see a wall of text
ending in `Successfully installed`.

## Step 5 - Make your .env file

This is where the keys go. **Copy the example file first** - don't create a
blank one, because the names have to match exactly.

Windows:

```
copy .env.example .env
```

Mac or Linux:

```
cp .env.example .env
```

Open `.env` in any text editor - Notepad, VS Code, whatever - and fill in the
six values from Ghaydaa's message:

| Name | What it is |
|---|---|
| `YOUTUBE_API_KEY` | One key for the whole team. Starts with `AIza`. |
| `MASTODON_BASE_URL` | Already filled in: `https://mastodon.social` |
| `MASTODON_CLIENT_ID` | Our registered Mastodon app. Same for everyone. |
| `MASTODON_CLIENT_SECRET` | The same app's secret. Same for everyone. |
| `MASTODON_TEST_TOKEN` | Only for testing the fetcher without logging in. |
| `FLASK_SECRET_KEY` | Any long random text. Yours can differ from ours. |

A finished line looks like this:

```
YOUTUBE_API_KEY=AIzaSyB3xK9mQ7vL2pR8nT4wX6yZ1aC5dE0fG9h
```

**Three ways to get this wrong**, all of which produce the same unhelpful
"key is not valid" message:

- quotes around the value - `YOUTUBE_API_KEY="AIza..."` makes the quotes part
  of the key
- a space before or after the `=`
- a stray blank `YOUTUBE_API_KEY=` line further down, which wins

Save the file. **Do not rename it, do not add `.txt`, and never commit it.**
`.gitignore` already blocks it, so you would have to go out of your way.

## Step 6 - Check the keys loaded

Before starting the server, make sure Python can see your keys. This prints
lengths only, so nothing secret ends up on screen:

```
python -c "import config; print('youtube', len(config.YOUTUBE_API_KEY), '| mastodon id', len(config.MASTODON_CLIENT_ID))"
```

You want roughly `youtube 39 | mastodon id 43`. A zero means that line of
`.env` didn't save or has a typo.

## Step 7 - Start it

```
python app.py
```

You'll see `Running on http://127.0.0.1:5000`. **Leave this window open** -
the server runs for as long as it's open. Ctrl+C stops it.

Open a browser at:

```
http://127.0.0.1:5000
```

**Use `127.0.0.1`, not `localhost`.** They reach the same machine, but the
browser treats them as two different sites with two different cookie jars.
Mastodon sends you back to `127.0.0.1` after login, so if you started on
`localhost` you'll arrive looking logged out and be very confused.

## Step 8 - Log in and fetch

Click **Log in with Mastodon**. You'll be sent to mastodon.social, asked to
approve, and sent back.

**Log in with your own account**, not Ghaydaa's. This is the part people
misunderstand: the Client ID and secret in `.env` identify *the app*, not a
person. Any mastodon.social user can log in through it, and each one gets
their own timeline. That's why you need your own account.

Then press **Refresh**. It takes a few seconds and should say something like
`50 new posts`.

**If Mastodon brings back zero posts, that's not a bug** - it's that your
account follows nobody, so your home timeline is genuinely empty. Go follow
five or ten accounts on mastodon.social and press Refresh again. YouTube will
work regardless, because it reads fixed channels from `channels.py`.

---

## How you know it worked

- Cards from both platforms, mixed together, newest first
- Red left edge on YouTube, purple on Mastodon
- `Logged in as @yourname` in the top bar
- The Platform dropdown filters to one or the other
- Pressing Refresh a second time says `0 new posts` - that's the
  de-duplication doing its job, not a failure

---

## Every time after the first

The venv and `.env` stay on your laptop. From then on it's two lines:

Windows:

```
cd D:\projects\67_Social_Integrator; .\venv\Scripts\Activate.ps1; python app.py
```

Mac or Linux:

```
cd ~/projects/67_Social_Integrator && source venv/bin/activate && python app.py
```

---

## When it goes wrong

| What you see | What it means | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'mastodon'` | The venv isn't active, so you're running the wrong Python | Run the activate line from step 3. Check for `(venv)` in your prompt. |
| `running scripts is disabled on this system` | Windows blocks the activate script | Skip activation. Use `.\venv\Scripts\python.exe app.py` instead - works regardless. |
| `Address already in use` / `WinError 10048` | A server is already running on port 5000 | Find the old window and press Ctrl+C. Don't change the port - the Mastodon login only works on 5000. |
| `No YouTube API key: YOUTUBE_API_KEY is empty in .env.` | `.env` missing, misnamed, or that line is blank | Step 5. Check the file is called exactly `.env`, not `.env.txt`. |
| `YouTube key is not valid` | Quotes or spaces around the key, or you copied it short | Step 5. Then step 6 to check the length is 39. |
| `quotaExceeded` from YouTube | The team used up 10,000 units today | Wait until it resets at midnight Pacific. Stop pressing Refresh. |
| Login loops back to a logged-out page | You opened `localhost:5000` instead of `127.0.0.1:5000` | Step 7. |
| Mastodon returns 0 posts every time | Your account follows nobody | Follow some accounts, then Refresh. |
| `python` not recognised | Python isn't on PATH | Reinstall Python with "Add Python to PATH" ticked. |

---

## Rules for the shared YouTube key

We use **one key for the five of us**. That means one shared allowance and one
shared way to lose it.

- **10,000 units a day, for the whole team.** Each press of Refresh costs 6.
  That's about 1,600 presses a day between us - plenty, unless something is
  looping.
- **Never put it in a file that gets committed.** It lives in `.env`, which is
  gitignored. Not in code, not in the README, not in the report.
- **Never paste it into a chat with people outside the team**, and don't put
  it in a screenshot of your editor. GitHub and Google both scan for leaked
  keys and will disable it - probably the night before the demo.
- **If you think it leaked, say so immediately.** It takes five minutes to
  make a new one. Hiding it costs us the demo.

The Mastodon client secret follows the same rules. Your Mastodon *password* is
yours alone and nobody on the team ever needs it.
