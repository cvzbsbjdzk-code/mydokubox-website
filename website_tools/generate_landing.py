#!/usr/bin/env python3
"""Generate crawlable localized landing pages with stdlib only. Run --check in CI."""
from pathlib import Path
import argparse, html, json, re

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'website_tools'
LANGUAGES = {'de': '', 'en': 'en/', 'tr': 'tr/'}
BASE = 'https://mydocubox.app/'


def outputs():
    template = (TOOLS / 'landing_template.html').read_text(encoding='utf-8')
    locales = json.loads((TOOLS / 'landing_locales.json').read_text(encoding='utf-8'))
    for lang, path in LANGUAGES.items():
        prefix = '../' if path else ''
        canonical = BASE + path
        data = {k: html.escape(v, quote=True) for k, v in locales[lang].items()}
        links = []
        for code, dest in LANGUAGES.items():
            href = prefix + (dest or './')
            label = {'de': 'Deutsch', 'en': 'English', 'tr': 'Türkçe'}[code]
            current = ' class="active" aria-current="page"' if lang == code else ''
            links.append(f'<a id="btn-{code}" data-site-lang="{code}" lang="{code}" hreflang="{code}" aria-label="{label}" href="{href}"{current}>{code.upper()}</a>')
        graph = {
            '@context': 'https://schema.org',
            '@type': 'WebPage',
            'name': locales[lang]['page_title'],
            'description': locales[lang]['meta_description'],
            'inLanguage': lang,
            'url': canonical,
            'mainEntity': {
                '@type': 'SoftwareApplication',
                'name': 'MyDocuBox',
                'description': locales[lang]['og_description'],
                'operatingSystem': 'iOS 16.0 or later',
                'applicationCategory': 'ProductivityApplication',
                'downloadUrl': 'https://apps.apple.com/app/id6760269404',
                'image': BASE + 'mydocubox.png',
                'url': BASE,
            }
        }
        data.update(lang=lang, canonical=canonical, prefix=prefix,
                    og_locale={'de': 'de_DE', 'en': 'en_US', 'tr': 'tr_TR'}[lang],
                    language_links='\n        '.join(links),
                    structured_data=json.dumps(graph, ensure_ascii=False, indent=2).replace('<', '\\u003c'))
        data.update({f'pressed_{code}': str(lang == code).lower() for code in LANGUAGES})
        page = re.sub(r'\{\{([A-Za-z_][A-Za-z0-9_]*)\}\}', lambda m: data[m.group(1)], template)
        yield ROOT / path / 'index.html', page
    # Generate shared dynamic video locale content from the exact same strings used in static pages.
    data = {lang: {k.removeprefix('preview_'): v for k,v in locales[lang].items() if k.startswith('preview_')} for lang in LANGUAGES}
    script = (TOOLS/'landing_video.js').read_text(encoding='utf-8').replace('{{video_translations}}', json.dumps(data, ensure_ascii=False, indent=2))
    yield ROOT / 'assets' / 'landing.js', script
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for path in LANGUAGES.values():
        sitemap += ['  <url>', f'    <loc>{BASE + path}</loc>']
        sitemap += [f'    <xhtml:link rel="alternate" hreflang="{lang}" href="{BASE + route}"/>' for lang,route in LANGUAGES.items()]
        sitemap += [f'    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE}"/>', '  </url>']
    sitemap += ['</urlset>','']
    yield ROOT / 'sitemap.xml', '\n'.join(sitemap)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='check generated assets without modifying files')
    args=parser.parse_args()
    stale=[]
    for path, content in outputs():
        if args.check:
            if not path.exists() or path.read_text(encoding='utf-8') != content: stale.append(path.relative_to(ROOT))
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(content,encoding='utf-8')
    if stale:
        print('Stale:',', '.join(map(str,stale)))
        raise SystemExit(1)
    print('Localized landing pages, video locale data and sitemap are current.')

if __name__ == '__main__':
    main()
