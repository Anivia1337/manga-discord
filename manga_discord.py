"""Shows on Discord which manga and chapter you are reading on anivia.ch/manga.

While a chapter is open, the site titles its tab "<manga> – Ch. <number> · Manga",
on the home, browse and isekai pages "<page> · Manga" (PAGES).
This program reads the browser window titles and hands that to the Discord desktop app.
Windows only, no installs: Python standard library.
"""
import ctypes
import json
import os
import re
import struct
import sys
import time
import uuid
from ctypes import wintypes

CLIENT_ID = '1583639661233045627'  # Application ID of your Discord app "Manga", see README.md
INTERVAL = 15  # seconds between looks; Discord takes at most 5 status changes per 20 seconds
LIBRARY = r'Y:\manga\data\library.json'  # the site's reading list: opening a chapter adds the manga with its cover
FALLBACK_IMAGE = 'https://anivia.ch/manga/kingfisher.jpg'  # shown where there is no cover: home, browse, isekai

CHAPTER_TITLE = re.compile(r'^(.+) – (Ch\. \S+|Oneshot) · Manga(?= |$)')
PAGES = {'Home': 'On the home page', 'Browse': 'Browsing', 'Isekai': 'Browsing isekai'}
PAGE_TITLE = re.compile(rf'^({"|".join(PAGES)}) · Manga(?= |$)')


def parse_title(window_title):
    """(manga, chapter) or (what you do, None) from a browser window title, None if it is neither."""
    if m := CHAPTER_TITLE.match(window_title):
        return m[1], m[2].replace('Ch.', 'Chapter')
    if m := PAGE_TITLE.match(window_title):
        return PAGES[m[1]], None
    return None


def cover(manga):
    """Public address of the manga's cover, None if the list does not have it or is out of reach."""
    try:
        with open(LIBRARY, encoding='utf-8') as f:
            return next((e['cover'] for e in json.load(f).values() if e['title'] == manga), None)
    except (OSError, ValueError, AttributeError):  # AttributeError: PHP writes an empty list as []
        return None


def build_activity(manga, chapter, start):
    """What Discord shows on the profile."""
    return {'name': 'Reading Manga', 'details': manga[:128], 'state': chapter, 'timestamps': {'start': start},
            'assets': {'large_image': cover(manga) or FALLBACK_IMAGE}}


def window_titles():
    """Titles of all visible windows, the front one first."""
    user32 = ctypes.windll.user32
    titles = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def each(hwnd, _):
        n = user32.GetWindowTextLengthW(hwnd)
        if n and user32.IsWindowVisible(hwnd):
            buffer = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buffer, n + 1)
            titles.append(buffer.value)
        return True

    user32.EnumWindows(each, 0)
    return titles


class Discord:
    """The Discord desktop app's local connection (named pipe discord-ipc-N)."""

    def __init__(self):
        self.pipe = None

    def _read_exactly(self, n):
        data = b''
        while len(data) < n:
            chunk = self.pipe.read(n - len(data))
            if not chunk:
                raise OSError('Discord closed the connection.')
            data += chunk
        return data

    def _send(self, op, message):
        raw = json.dumps(message).encode()
        self.pipe.write(struct.pack('<II', op, len(raw)) + raw)
        op, length = struct.unpack('<II', self._read_exactly(8))
        reply = json.loads(self._read_exactly(length))
        if op == 2 or reply.get('evt') == 'ERROR':  # 2: Discord closes, e.g. wrong CLIENT_ID
            raise OSError(reply.get('message') or reply.get('data', {}).get('message', reply))
        return reply

    def connect(self):
        for i in range(10):
            try:
                self.pipe = open(rf'\\?\pipe\discord-ipc-{i}', 'r+b', buffering=0)
            except OSError:
                continue
            self._send(0, {'v': 1, 'client_id': CLIENT_ID})
            return
        raise OSError('The Discord app is not running.')

    def set_activity(self, activity):
        """Show activity on your profile; None clears it."""
        try:
            if not self.pipe:
                self.connect()
            args = {'pid': os.getpid()} | ({'activity': activity} if activity else {})
            self._send(1, {'cmd': 'SET_ACTIVITY', 'args': args, 'nonce': str(uuid.uuid4())})
        except (OSError, ValueError, struct.error):
            self.close()  # connect again next time
            raise

    def close(self):
        if self.pipe:
            try:
                self.pipe.close()
            except OSError:
                pass
        self.pipe = None


def main():
    if not CLIENT_ID:
        sys.exit('First enter your CLIENT_ID at the top of manga_discord.py (see README.md).')
    discord = Discord()
    shown = None  # what parse_title() gave for the status Discord shows now
    start = 0
    last_error = None
    print('Running. Stop with Ctrl+C.')
    while True:
        current = next(filter(None, map(parse_title, window_titles())), None)
        # While reading, send every round: after a Discord restart the status shows up again.
        if current or current != shown:
            if current and (not shown or current[0] != shown[0]):
                start = int(time.time())  # the clock runs per manga or page, not per chapter
            try:
                discord.set_activity(current and build_activity(*current, start))
                if current != shown:
                    print(', '.join(filter(None, current)) if current else 'Not reading anything.')
                shown, last_error = current, None
            except (OSError, ValueError, struct.error) as e:
                if str(e) != last_error:
                    print('Discord:', e)
                last_error = str(e)
        time.sleep(INTERVAL)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
