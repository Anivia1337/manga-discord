# manga-discord

Shows on your Discord profile which manga and chapter you are reading on anivia.ch/manga:

```
Reading Manga
One Piece
Chapter 1100
00:12 elapsed
```

## How it works

- While you read, the browser tab is titled "One Piece – Ch. 1100 · Manga". `Y:\manga\app.js` does that: `kapitel()` supplies the title and `route()` sets it. The home, browse and isekai pages get titles like "Browse · Manga", and Discord then shows "Browsing". On search and on a manga's own page the tab is just "Manga", and Discord shows nothing.
- Every 15 seconds `manga_discord.py` looks for a browser window with such a title and passes it on to the Discord app. When none is open anymore, the status disappears.
- The cover comes from `Y:\manga\data\library.json`: for every manga you open, the site stores the cover's address on MangaDex there, and Discord loads the image from MangaDex. If there is no cover (home, browse, isekai) or Y: is not connected, the kingfisher is shown: `Y:\manga\kingfisher.jpg`, a smaller copy of `Z:\coding\kingifsher.jpg`.
- The manga tab has to be the front tab of its browser window, because Windows only knows the front tab's title.
- It needs the Discord desktop app. It does not work with Discord in the browser.

## One-time setup

1. Open https://discord.com/developers/applications and click **New Application**. Name it **Manga**, for example. What Discord shows is "Reading Manga", set as `name` in `manga_discord.py`.
2. On the **General Information** page, copy the **Application ID** and enter it as `CLIENT_ID` at the top of `manga_discord.py`.
3. In Discord, check under **Settings → Activity Privacy** that sharing your activity is turned on.

## Start

With a window that shows what is being sent:

```
python Z:\coding\manga-discord\manga_discord.py
```

Without a window (stop it in Task Manager, process "pythonw"):

```
pythonw Z:\coding\manga-discord\manga_discord.py
```

## Autostart

The program starts by itself after you sign in to Windows, without a window. The file `manga-discord.pyw` in the `shell:startup` folder does that (Win+R, then `shell:startup`): it waits until the network drive Z: is connected, then runs `manga_discord.py`. To turn it off, delete that file.

## Test

```
python Z:\coding\manga-discord\test_manga_discord.py
```

## License

MIT
