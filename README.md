# manga-discord

Shows on your Discord profile which manga and chapter you are reading on anivia.ch/manga:

```
Reading Manga
One Piece
Chapter 1100
00:12 elapsed
```

## How it works

- While you read, the browser tab is titled "One Piece – Ch. 1100 · Manga". The site's `app.js` sets that title. The home, browse and isekai pages get titles like "Browse · Manga", and Discord then shows "Browsing". On search and on a manga's own page the tab is just "Manga", and Discord shows nothing.
- Every 15 seconds `manga_discord.py` looks for a browser window with such a title and passes it on to the Discord app. When none is open anymore, the status disappears.
- The cover comes from the site's reading list, the file set as `LIBRARY` at the top of `manga_discord.py`: for every manga you open, the site stores the cover's address on MangaDex there, and Discord loads the image from MangaDex. If there is no cover (home, browse, isekai) or the file is out of reach, the image at `FALLBACK_IMAGE` is shown instead.
- The manga tab has to be the front tab of its browser window, because Windows only knows the front tab's title.
- It needs the Discord desktop app. It does not work with Discord in the browser.

## One-time setup

1. Open https://discord.com/developers/applications and click **New Application**. Name it **Manga**, for example. What Discord shows is "Reading Manga", set as `name` in `manga_discord.py`.
2. On the **General Information** page, copy the **Application ID** and enter it as `CLIENT_ID` at the top of `manga_discord.py`.
3. In Discord, check under **Settings → Activity Privacy** that sharing your activity is turned on.

## Start

In the project folder, with a window that shows what is being sent:

```
python manga_discord.py
```

Without a window (stop it in Task Manager, process "pythonw"):

```
pythonw manga_discord.py
```

## Autostart

To have it start without a window whenever you sign in to Windows, open the `shell:startup` folder (Win+R, then `shell:startup`) and create a shortcut there to `pythonw "<project folder>\manga_discord.py"`. To turn it off, delete the shortcut.

## Test

```
python test_manga_discord.py
```

## License

MIT
