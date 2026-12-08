# Webfuse for ElevenLabs — FDE guide

Source for the **Webfuse for ElevenLabs** implementation guide: connect an ElevenLabs Conversational AI agent to a live Webfuse browser session, where it sees, clicks, types and navigates on the page the customer is watching — and talks them through it out loud.

**Live guide:** https://vipin-surfly.github.io/webfuse-for-elevenlabs/

## What's in the repo

| Path | What |
|---|---|
| `guide/_source/` | Guide HTML source + screenshots |
| `guide/build.py` | Builds `guide/dist/`: the hosted page, the self-contained single-file version, the practice page and the downloads folder (starter-kit ZIP, widget extension ZIP, prompt, API script, tool reference) |
| `guide/validate.py` | Link, anchor, ZIP, checksum and secret-pattern checks — run after every build |
| `starter-kit/` | The agent prompt, the 8 ElevenLabs client-tool JSONs, the delivery-address practice page, `add_webfuse_tools.py` and the widget extension |

## Build locally

```
python3 guide/build.py && python3 guide/validate.py
```

Then open `guide/dist/index.html`.

## Deploy

GitHub Pages, rebuilt from source on every push to `main` by `.github/workflows/deploy-pages.yml` (build → validate → deploy `guide/dist`). Build output is not committed; the deployment is always reproducible from source.

## Widget extension

`starter-kit/widget-extension/` is vendored from [webfuse-com/extension-elevenlabs-widget](https://github.com/webfuse-com/extension-elevenlabs-widget) with two local fixes on top of upstream v1.0:

- added the `wss://*.elevenlabs.io/*` host permission — without it the widget's websocket silently fails to connect, and
- `navigate` now calls `browser.webfuseSession.relocate(url)` from the widget instead of routing through the page's content script, which unloads during navigation and made ElevenLabs report a navigate timeout even though the page opened.

Both changes belong upstream; this vendored copy is a stopgap.

## Questions

Webfuse support: support@webfuse.com · developer docs: https://dev.webfuse.com
