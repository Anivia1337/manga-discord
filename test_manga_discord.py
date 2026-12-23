# Run: python test_manga_discord.py
import os
import tempfile

import manga_discord
from manga_discord import FALLBACK_IMAGE, build_activity, parse_title

assert parse_title('One Piece – Ch. 1100 · Manga - Google Chrome') == ('One Piece', 'Chapter 1100')
assert parse_title('Re:Zero – Chapter 2 – Ch. 12.5 · Manga und 3 weitere Seiten - Persönlich - Microsoft\u200b Edge') == ('Re:Zero – Chapter 2', 'Chapter 12.5')
assert parse_title('Solo Leveling – Oneshot · Manga — Mozilla Firefox') == ('Solo Leveling', 'Oneshot')
assert parse_title('Home · Manga - Brave') == ('On the home page', None)
assert parse_title('Browse · Manga - Brave') == ('Browsing', None)
assert parse_title('Isekai · Manga') == ('Browsing isekai', None)
assert parse_title('Isekai – Ch. 3 · Manga - Brave') == ('Isekai', 'Chapter 3')  # a manga with that name
assert parse_title('Home · Manga-Shop - Brave') is None  # another site
assert parse_title('Manga - Google Chrome') is None  # search, a manga page or the sign-in
assert parse_title('One Piece – Ch. 1100 - YouTube') is None  # another site
assert parse_title('One Piece – Ch. 1100 · Mangadex - Brave') is None  # another site

with tempfile.TemporaryDirectory() as folder:
    manga_discord.LIBRARY = os.path.join(folder, 'library.json')
    assert build_activity('One Piece', 'Chapter 1', 0)['assets'] == {'large_image': FALLBACK_IMAGE}  # list out of reach
    for content, image in [
        ('{"a": {"title": "One Piece", "cover": "https://x/1.jpg", "read": "1"}}', 'https://x/1.jpg'),
        ('{"a": {"title": "One Piece", "cover": null, "read": "1"}}', FALLBACK_IMAGE),  # manga without a cover
        ('{"a": {"title": "Naruto", "cover": "https://x/2.jpg", "read": "1"}}', FALLBACK_IMAGE),  # not on the list
        ('[]', FALLBACK_IMAGE),  # empty list, as PHP writes it
        ('{"a": {"ti', FALLBACK_IMAGE),  # the site is writing it right now
    ]:
        with open(manga_discord.LIBRARY, 'w', encoding='utf-8') as f:
            f.write(content)
        assert build_activity('One Piece', 'Chapter 1', 0)['assets'] == {'large_image': image}, content

print('OK')
