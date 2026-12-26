# Swiss Knife

**English** | [Español](README.es.md)

**I don't want to depend on the cloud for simple tasks my own computer can do.**

Creating a QR code, counting the words in a text, or compressing a photo shouldn't require a page full of ads, loading times, and files uploaded to someone else's server.

I know each of these things can be solved with code or in the terminal. But writing that code or remembering those commands every time is more work than I'm willing to pay for.

That's why this small app exists: it makes my life easier in the things I need, and it grows when I need something more.

![Swiss Knife home screen](docs/inicio.png)

## What it does

**In a window, without internet** (the interface is in Spanish):

- Create QR codes
- Count words and check spelling in English and Spanish
- Edit and clean up text
- Encode and decode Base64, URL, and HTML, and read JWT
- Compress images and videos

**From the terminal, also:** convert files, edit PDF pages, trim audio and video, generate passwords, view or remove photo metadata, verify files, find duplicates, remove backgrounds, transcribe audio, and extract the text of a web page.

## Installation

You need Python 3.11 or later.

```bash
git clone https://github.com/maosuarez/swiss-knife.git
cd swiss-knife
pip install -e ".[gui,crypto]"
```

To open the app:

```bash
knife gui
```

### On WSL

If you installed it inside WSL 2, the window opens on your Windows desktop. To add it to the Windows Start menu as well:

```bash
knife gui --install
```

It asks for your `sudo` password because Windows only sees shortcuts stored in system folders. The app still runs inside WSL, with the tools you have there. Run the command again if you move or recreate your Python environment.

Some features use separate programs, such as ffmpeg for video. The **Componentes** section of the app shows what is missing and how to install it.

## In the terminal

```bash
knife qr "https://ejemplo.com" -o qr.png
knife texts ensayo.txt --count
knife compress foto.jpg --quality 70
```

`knife --list` shows every tool and `knife <tool> --help` explains each one. No command overwrites an existing file unless you add `--force`.

## With Claude

You can also ask Claude to use these tools with your files, from Claude Code or Claude Desktop. [How to set it up](MCP.md).

## What uses the internet

Almost everything works offline. The exceptions are:

- `fetch`, because it downloads web pages.
- `rembg` and `transcribe`, which download their model the first time.
- `transcribe --engine google`, which is optional and sends the audio to Google.
- Claude, which receives the text or images each tool returns.

## Adding a tool

Each tool is an independent file, so adding one doesn't affect the others. The [contributing guide](CONTRIBUTING.md) explains how.

## License

[MIT](LICENSE). Created by [Mao Suárez](https://github.com/maosuarez).
