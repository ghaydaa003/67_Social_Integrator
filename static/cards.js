/* ===================================================================
   cards.js   (P4 - Person 4)

   One job: renderPosts(posts) takes the list of posts the API gave us
   and draws one card for each. It never talks to the server - Person 5
   does that and hands the finished list to this function.

   Test it on its own, without the server:
       renderPosts(FAKE_POSTS)   (in the browser console)
   =================================================================== */

var MAX_IMAGES = 4;   // the plan says up to 4 pictures in a small grid


/* Turn "2026-12-06T09:20:00Z" into something a person reads.
   The post's time is UTC; the browser shows it in the reader's own time. */
function formatTime(timestamp) {
  var date = new Date(timestamp);
  if (isNaN(date)) {
    return timestamp;          // never show "Invalid Date" to the user
  }
  return date.toLocaleString(undefined, {
    day: "numeric", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit"
  });
}


/* Replace a dead picture or video with a short line of text, so a broken
   link never leaves an empty grey box on the page. */
function showAsBroken(element) {
  var note = document.createElement("div");
  note.className = "media-broken";
  note.textContent = "Media unavailable";
  if (element.parentNode) {
    element.parentNode.replaceChild(note, element);
  }
}


/* The header line: logo, author, and the date on the right. */
function buildHead(post) {
  var head = document.createElement("div");
  head.className = "card-head";

  var logo = document.createElement("img");
  // The file name comes from the post itself: youtube.svg or mastodon.svg
  logo.src = "/static/logos/" + post.platform + ".svg";
  logo.alt = post.platform;
  logo.className = "card-logo";
  logo.onerror = function () { logo.style.visibility = "hidden"; };

  var author = document.createElement("span");
  author.className = "card-author";
  author.textContent = post.author || "Unknown";

  var time = document.createElement("time");
  time.className = "card-time";
  time.dateTime = post.timestamp || "";
  time.textContent = formatTime(post.timestamp);

  head.appendChild(logo);
  head.appendChild(author);
  head.appendChild(time);
  return head;
}


/* A YouTube video: the embed link inside an <iframe>, so it plays here. */
function buildYouTube(item) {
  var frame = document.createElement("iframe");
  frame.src = item.url;
  frame.title = "YouTube video";
  frame.loading = "lazy";
  frame.allow = "accelerometer; clipboard-write; encrypted-media; picture-in-picture";
  frame.allowFullscreen = true;
  return frame;
}


/* A Mastodon video: the thumbnail is the poster shown before it plays. */
function buildVideo(item) {
  var video = document.createElement("video");
  video.controls = true;
  video.preload = "none";
  video.className = "media-video";
  if (item.thumbnail) {
    video.poster = item.thumbnail;
  }
  video.src = item.url;
  video.onerror = function () { showAsBroken(video); };
  return video;
}


/* Pictures: one fills the width, several sit in a small grid. */
function buildImages(items) {
  var grid = document.createElement("div");
  var shown = items.slice(0, MAX_IMAGES);
  grid.className = "media-images cols-" + shown.length;

  shown.forEach(function (item) {
    var image = document.createElement("img");
    image.src = item.url;
    image.alt = "";                 // decorative: the text already says it
    image.loading = "lazy";
    image.onerror = function () { showAsBroken(image); };
    grid.appendChild(image);
  });

  return grid;
}


/* All the media of one post. An empty list means a text-only post,
   and then this returns nothing at all. */
function buildMedia(media) {
  if (!media || media.length === 0) {
    return null;
  }

  var box = document.createElement("div");
  box.className = "media";

  var images = media.filter(function (item) { return item.type === "image"; });
  var others = media.filter(function (item) { return item.type !== "image"; });

  others.forEach(function (item) {
    if (item.type === "youtube") {
      box.appendChild(buildYouTube(item));
    } else if (item.type === "video") {
      box.appendChild(buildVideo(item));
    }
  });

  if (images.length > 0) {
    box.appendChild(buildImages(images));
  }

  return box.childNodes.length > 0 ? box : null;
}


/* One whole card. */
function buildCard(post) {
  var card = document.createElement("article");
  card.className = "card card-" + post.platform;

  card.appendChild(buildHead(post));

  if (post.content) {
    var text = document.createElement("p");
    text.className = "card-text";
    // textContent, never innerHTML: text written by a stranger on the
    // internet must never be able to run as code on our page.
    text.textContent = post.content;
    card.appendChild(text);
  }

  var media = buildMedia(post.media);
  if (media) {
    card.appendChild(media);
  }

  if (post.post_url) {
    var link = document.createElement("a");
    link.className = "card-link";
    link.href = post.post_url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = "Open on " + post.platform;
    card.appendChild(link);
  }

  return card;
}


/* THE function Person 5 calls. Empties the feed, then draws every post.
   The list arrives already sorted newest first by the database.

   emptyText is optional: Person 5 passes a different sentence when the feed
   is empty because of the filters rather than because nothing was fetched. */
function renderPosts(posts, emptyText) {
  var feed = document.getElementById("feed");
  feed.textContent = "";                    // clear whatever was there

  if (!posts || posts.length === 0) {
    var empty = document.createElement("div");
    empty.className = "empty";
    empty.textContent = emptyText || "No posts to show yet. Press Refresh to fetch some.";
    feed.appendChild(empty);
    return;
  }

  // A fragment keeps the browser from redrawing once per card.
  var batch = document.createDocumentFragment();
  posts.forEach(function (post) {
    batch.appendChild(buildCard(post));
  });
  feed.appendChild(batch);
}
