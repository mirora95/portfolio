# Orasta Mirdadoeva — Portfolio

Personal portfolio of **Orasta Mirdadoeva**, Software Developer & C# Specialist.

**Live site:** https://mirora95.github.io/portfolio/

## What's inside

- Hero with portrait and floating code cards
- "Why me" stats and About section
- Moments: a 3D photo carousel (EuroPython, Django Girls, TechWomen, DevFest, .NET Conf, GDG Khujand, DevCon)
- What I build: interactive demos (invoice reconciliation, SQL Server queries, Python automation)
- Skills as draggable physics bubbles
- Career timeline dial, community highlights, photo gallery with a viewer, and contact

## Tech

A single `index.html` with plain HTML, CSS and JavaScript, no build step and no dependencies.
Images live in `img/` as AVIF with a WebP fallback, in several widths. The browser picks the smallest one that fits,
shows a tiny blurred preview first, and loads photos only when they are about to be seen.

## Photos

`python tools/images.py <folder with originals> [name ...]` crops, resizes and compresses photos into `img/`
and removes EXIF/GPS data. The list of photos is at the top of the script. Needs Pillow 11.3 or newer.
The hero portrait, `devfest` and `techwomen` were prepared by hand and are not in that list.

## Update

Edit `index.html`, commit and push to `main`. GitHub Pages republishes in about a minute.
