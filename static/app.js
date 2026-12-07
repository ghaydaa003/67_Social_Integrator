/* ===================================================================
   app.js   (P5 - Person 5)

   One job: talk to our own API, and hand whatever comes back to
   Person 4's renderPosts(). This file never builds a card itself.

   The routes and the filter words below are the agreement in
   API_CONTRACT.md. If one letter differs, nothing crashes - the page
   just stays empty - so they must match exactly.

   Remember: every API route answers an OBJECT, so we read data.posts
   and data.authors, not the reply itself.
   =================================================================== */

var messageBox   = document.getElementById("message");
var countLine    = document.getElementById("count");
var loginArea    = document.getElementById("login-area");
var refreshButton = document.getElementById("refresh-button");
var applyButton  = document.getElementById("apply-button");
var clearButton  = document.getElementById("clear-button");

var platformFilter = document.getElementById("filter-platform");
var authorFilter   = document.getElementById("filter-author");
var fromFilter     = document.getElementById("filter-from");
var toFilter       = document.getElementById("filter-to");


/* ---------- small helpers ----------------------------------------- */

function showMessage(text) {
  messageBox.textContent = text;
  messageBox.hidden = false;
}

function hideMessage() {
  messageBox.hidden = true;
  messageBox.textContent = "";
}

function setCount(howMany) {
  if (howMany === null) {
    countLine.textContent = "";
    return;
  }
  countLine.textContent = howMany === 1 ? "1 post" : howMany + " posts";
}

/* Every call to our API goes through here, so the error handling and the
   "did the server answer properly?" check are written once. */
async function askTheServer(url, options) {
  var response = await fetch(url, options);
  if (!response.ok) {
    throw new Error("the server answered " + response.status);
  }
  return await response.json();
}


/* ---------- 1. who is logged in ------------------------------------ */

async function loadLoginState() {
  loginArea.textContent = "";
  try {
    var me = await askTheServer("/api/me");

    if (me.logged_in) {
      var name = document.createElement("strong");
      name.textContent = "@" + me.username;

      var logout = document.createElement("a");
      logout.href = "/logout";          // a LINK, not a fetch
      logout.textContent = "Log out";

      loginArea.append("Logged in as ", name, " · ", logout);
    } else {
      var login = document.createElement("a");
      login.href = "/login";            // a LINK, not a fetch
      login.textContent = "Log in with Mastodon";
      loginArea.appendChild(login);
    }
  } catch (error) {
    loginArea.textContent = "Login status unknown";
  }
}


/* ---------- 2. the author dropdown --------------------------------- */

async function loadAuthors() {
  var chosen = authorFilter.value;      // keep what the user had selected
  try {
    var data = await askTheServer("/api/authors");

    authorFilter.textContent = "";
    var all = document.createElement("option");
    all.value = "";
    all.textContent = "All authors";
    authorFilter.appendChild(all);

    data.authors.forEach(function (name) {
      var option = document.createElement("option");
      option.value = name;
      option.textContent = name;
      authorFilter.appendChild(option);
    });

    authorFilter.value = chosen;        // put the selection back
  } catch (error) {
    // Not worth a message of its own: the feed itself will report trouble.
  }
}


/* ---------- 3. the feed, with whatever filters are set -------------- */

async function loadPosts() {
  var params = new URLSearchParams();

  // These four words are the agreement. Do not rename them.
  if (platformFilter.value) { params.set("platform", platformFilter.value); }
  if (authorFilter.value)   { params.set("author",   authorFilter.value); }
  if (fromFilter.value)     { params.set("from",     fromFilter.value); }
  if (toFilter.value)       { params.set("to",       toFilter.value); }

  var query = params.toString();

  try {
    var data = await askTheServer("/api/posts" + (query ? "?" + query : ""));

    // When the feed comes back empty, say WHY: no posts at all, or no posts
    // that match. Person 4's function prints whichever sentence we hand it.
    renderPosts(data.posts, query ? "No posts match these filters." : null);
    setCount(data.posts.length);
  } catch (error) {
    setCount(null);
    showMessage("Could not load the posts: " + error.message);
  }
}


/* ---------- 4. the Refresh button ---------------------------------- */

async function refresh() {
  refreshButton.disabled = true;
  refreshButton.textContent = "Refreshing...";
  hideMessage();

  try {
    var result = await askTheServer("/api/refresh", { method: "POST" });

    var lines = [];
    lines.push(result.new_posts === 1 ? "1 new post" : result.new_posts + " new posts");
    if (result.errors && result.errors.length > 0) {
      lines = lines.concat(result.errors);
    }
    showMessage(lines.join("  ·  "));

    // A refresh can bring posts from an author we have never seen, and it
    // can also end the Mastodon session if the login expired - so both of
    // these are loaded again, not just the feed.
    await loadAuthors();
    await loadLoginState();
    await loadPosts();
  } catch (error) {
    showMessage("Refresh failed: " + error.message);
  } finally {
    refreshButton.disabled = false;
    refreshButton.textContent = "Refresh";
  }
}


/* ---------- 5. buttons --------------------------------------------- */

refreshButton.addEventListener("click", refresh);

applyButton.addEventListener("click", function () {
  hideMessage();
  loadPosts();
});

clearButton.addEventListener("click", function () {
  platformFilter.value = "";
  authorFilter.value = "";
  fromFilter.value = "";
  toFilter.value = "";
  hideMessage();
  loadPosts();
});

// Changing a dropdown applies straight away; typing a date does not,
// so the date pickers wait for the Apply button.
platformFilter.addEventListener("change", loadPosts);
authorFilter.addEventListener("change", loadPosts);


/* ---------- 6. when the page opens --------------------------------- */

async function startUp() {
  await loadLoginState();
  await loadAuthors();
  await loadPosts();
}

startUp();
