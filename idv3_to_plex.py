from plexapi.server import PlexServer
from mutagen.id3 import ID3
import os

PLEX_URL = "http://127.0.0.1:32400"
PLEX_TOKEN = "YOUR_TOKEN_HERE"
MUSIC_SECTION = "Music"

plex = PlexServer(PLEX_URL, PLEX_TOKEN)
music = plex.library.section(MUSIC_SECTION)

def get_id3_artist_album(path):
    tags = ID3(path)
    # Track artist
    artist = tags.get('TPE1')
    artist = artist.text[0] if artist else None
    # Album artist (preferred) falls back to track artist
    album_artist = tags.get('TPE2')
    album_artist = album_artist.text[0] if album_artist else artist
    # Album name
    album = tags.get('TALB')
    album = album.text[0] if album else None
    return artist, album_artist, album

for track in music.all():
    # Each Track has media parts; assume one file per track
    parts = track.iterParts()
    try:
        part = next(parts)
    except StopIteration:
        continue
    path = part.file
    if not (path and os.path.isfile(path)):
        continue

    artist, album_artist, album = get_id3_artist_album(path)
    if not album_artist or not album:
        continue

    changed = False

    # Fix album artist on the track’s grandparent
    if track.grandparentTitle != album_artist:
        track.grandparentTitle = album_artist
        changed = True

    # Fix album title
    if track.parentTitle != album:
        track.parentTitle = album
        changed = True

    if changed:
        track.save()
        # Lock artist (grandparent) and album (parent) on this track
        track.lockField('grandparentTitle')
        track.lockField('parentTitle')
        print(f"Updated & locked: {path}")
