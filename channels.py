"""
channels.py  (Person 1)

The YouTube channels we follow. The fetcher asks each one for its newest
videos. Each entry is the channel's @handle, exactly as it appears in the
channel's URL: youtube.com/@NASA -> "@NASA".

To add a channel: open it on YouTube, copy the @handle, add it to the list.
Keep the list short - every channel costs 2 units of our 10,000 daily quota.
"""

CHANNELS = [
    "@NASA",
    "@veritasium",
    "@TED",
]

# How many of the newest videos to take from each channel.
VIDEOS_PER_CHANNEL = 10
