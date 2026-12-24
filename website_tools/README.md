# Localized landing pages

The German, English and Turkish marketing pages are actual static HTML files (`/`, `/en/`, `/tr/`). They share the original landing page's design and video player. To revise landing copy, edit `landing_locales.json`, then regenerate:

```sh
python3 website_tools/generate_landing.py
python3 website_tools/test_landing.py
node --check assets/landing.js
```

The generator updates all three HTML pages, video locale data and sitemap. Commit generated files together with their sources. No build step or external dependencies are required for deployment.

Feature statements describe the currently published app; its official listing can be checked at <https://apps.apple.com/de/app/id6760269404>. The 2.0 videos are explicitly marked as a forthcoming-version preview. Remove or change the preview disclaimer in the localized source only after the actual version becomes publicly available. Legal and support pages retain their existing German/English content (the Turkish landing page marks those links accordingly). No review, rating or price data is fabricated in structured metadata.
