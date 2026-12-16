# Changelog

## 0.3.4

The first release with the change below: 0.3.3 was tagged, but Docker Hub refused GitHub's
build machines and no package was built. The package checks now pull Ubuntu from Amazon's
public mirror of Docker's images.

- `dictate setup` lists your plain layouts as IBus's own engines for them, `xkb:us:intl:eng`
  rather than `us+intl`. GNOME Shell switches input sources on every password field unless all
  of them are IBus engines, and on its lock screen that switch loops: on a machine left locked
  for weeks IBus's simple engine reached 6 GB and the dictate engine stopped answering. A layout
  IBus has no engine for stays as it was.

## 0.3.2

- No change to what the packages install. They are now built outside the source tree, and every
  package passes the full deb battery before a release: install, upgrade, reinstall, purge, and
  each maintainer script failing on purpose.

## 0.3.1

- A recording no transcriber could take is kept instead of deleted: `dictate retry` transcribes
  it later and puts the text on the clipboard. Only the last one is kept, readable by you alone.
- Dictation does not record while a password or PIN field has focus. Before, the text a password
  field refused could be left on the clipboard.

## 0.3.0

- A hosted transcriber, with the local one as fallback: `DICTATE_BACKEND="openai"` sends to any
  OpenAI-compatible service, such as whisper-large-v3-turbo on DeepInfra, and
  `DICTATE_FALLBACK_URL` names a whisper server for when it fails or is slow. A notification says
  when the fallback was used, and why. Streaming works with either; after one failure the rest of
  a recording's pieces go straight to the fallback.
- `DICTATE_URL` for `openai` is the API's base URL, as OpenAI's own clients take it:
  `https://api.openai.com/v1`, `https://api.deepinfra.com/v1/openai`. A bare host still gets `/v1`.
- Silence before and after speech is cut before sending: whisper no longer turns it into a closing
  "Gracias.".
- The typed text is the whole recording, transcribed at the second press: whisper punctuates it
  as one stream. The pieces still show while you speak, and stand in only if that transcription
  fails. In 0.2.0 the pieces were typed, each ended as a sentence of its own.
- A short pause no longer becomes an ellipsis: "porque... no" is typed "porque no".
- `dictate setup --fallback-url`.

## 0.2.0

- Text while you speak: the recording is transcribed at each pause, so the text is ready about
  one piece after the second press, however long you spoke. `DICTATE_STREAM="false"` sends the
  whole recording at the end instead. The local backend only.
- With the `ime` method each piece shows in the input, underlined, before it is typed. A key or a
  focus change takes it off; the final text is what gets typed.
- A transcript log, off by default: `DICTATE_LOG="true"` keeps every dictated text in
  `~/.local/state/dictate/log`, for `DICTATE_LOG_DAYS` days, 30 by default. `dictate log` prints
  the last entries. Only the final text of each dictation is logged, never the pieces. Nothing
  from a password or PIN field is logged or shown.
- When the dictate input source is not the one selected, the press and the delivery say so, as
  a failure notification: switch to it with Super+Space. `DICTATE_NOTIFY="none"` silences it.
- `dictate-whisper` serves with a 15 s audio window and Silero's voice activity model: about half
  the wait for the same text.
- `dictate setup --stream`, `--log` and `--log-days`.

## 0.1.6

- An upgrade restarts what runs, for every user: IBus where it runs the dictate engine, the tray
  icon, the `dictate-whisper` server. Nothing stopped is started. `DICTATE_RESTART="false"` in
  `/etc/dictate/config` turns it off.

## 0.1.5

- `dictate-whisper`, a local transcriber for Ubuntu 26.04 and later: whisper.cpp's server with
  the multilingual base model, as a user service `dictate setup` enables. dictate suggests it, so
  apt installs it only when named.
- The install is one line with the transcriber, or one without it for Ubuntu 24.04.

## 0.1.4

- The install is one line, with a copy button on the site.
- A screenshot of the tray icon while recording, in the README and on the site.

## 0.1.3

- A tmux plugin: `set -g @plugin 'jvrsantacruz/dictate'` with TPM, or
  `run-shell /usr/share/dictate/dictate.tmux`, turns `#{dictate_status}` into the segment.
  `@dictate-rec-style` and `@dictate-busy-style` set its colours.

## 0.1.2

- Install with one file: `dictate.sources` on the site names the apt repository and holds its
  key. Existing installs keep working; the old keyring file and sources stay valid.

## 0.1.1

- The apt repository is signed by a new key,
  `0236 18A8 42F3 2549 E1A7  A820 2AB0 8318 A522 3B11`. 0.1.0 was never served from it.

## 0.1.0

First public release.

- Dictation into the focused input on GNOME on Wayland, through an IBus engine.
- Four delivery methods: `ime`, `paste`, `type`, `clipboard`; text goes to the clipboard when
  focus moved since the press.
- `dictate setup` sets up a user: config, input source, shortcuts, tray icon.
- A tray icon that blinks while recording, and a tmux status segment.
- Packages for Ubuntu 24.04 and later: `dictate`, `dictate-indicator`, `dictate-uinput`.
