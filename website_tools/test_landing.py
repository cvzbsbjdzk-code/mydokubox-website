#!/usr/bin/env python3
"""Check reproducibility, real static locale URLs, assets, semantics and truthful preview labels."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote
import json, re, subprocess, sys, unittest, xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
BASE='https://mydocubox.app/'
ROUTES={'de':'','en':'en/','tr':'tr/'}

class Landing(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.tags=[];self.h1_count=0;self.sections=[];self.ids=[];self.jsonld=None;self._script=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs);self.tags.append((tag,a))
        if 'id' in a:self.ids.append(a['id'])
        if tag=='h1':self.h1_count+=1
        if tag=='script' and a.get('type')=='application/ld+json':self._script=True
    def handle_data(self,data):
        if self._script:self.jsonld=json.loads(data)
    def handle_endtag(self,tag):
        if tag=='script':self._script=False
    def find(self,tag,**attrs):
        return [a for t,a in self.tags if t==tag and all(a.get(k)==v for k,v in attrs.items())]

class SiteTests(unittest.TestCase):
    def test_generated_sources_match(self):
        subprocess.run([sys.executable,str(ROOT/'website_tools/generate_landing.py'),'--check'],check=True)
    def test_static_pages(self):
        headlines=set();descriptions=set()
        for lang,route in ROUTES.items():
            with self.subTest(lang=lang):
                path=ROOT/route/'index.html';source=path.read_text(encoding='utf-8');doc=Landing();doc.feed(source)
                self.assertNotRegex(source,r'\{\{[A-Za-z_]+\}\}')
                self.assertEqual(doc.find('html')[0]['lang'],lang)
                self.assertEqual(doc.h1_count,1)
                self.assertEqual(len(doc.ids),len(set(doc.ids)))
                self.assertIn('features-title',doc.ids); self.assertIn('security-title',doc.ids);self.assertIn('demo',doc.ids)
                canonical=doc.find('link',rel='canonical');self.assertEqual(len(canonical),1);self.assertEqual(canonical[0]['href'],BASE+route)
                alternates={a['hreflang']:a['href'] for a in doc.find('link',rel='alternate')}
                self.assertEqual(alternates,{**{l:BASE+r for l,r in ROUTES.items()},'x-default':BASE})
                headline=re.search(r'<title>(.*?)</title>',source).group(1);headlines.add(headline)
                descriptions.add(doc.find('meta',name='description')[0]['content'])
                self.assertIn('OCR',source);self.assertIn('PDF',source)
                self.assertIn({'de':'noch nicht im App Store verfügbar','en':'not yet available on the App Store','tr':'henüz App Store’da sunulmayan'}[lang],source)
                video=doc.find('video')[0];self.assertEqual(video['lang'],lang);self.assertIn('controls',video);self.assertNotIn('autoplay',video);self.assertEqual(video['preload'],'none')
                for t,a in doc.tags:
                    for key in ('href','src','poster'):
                        if key not in a:continue
                        link=urlparse(a[key]);
                        if link.scheme or link.netloc or not link.path:continue
                        dest=(path.parent/unquote(link.path)).resolve()
                        if dest.is_dir():dest=dest/'index.html'
                        self.assertTrue(dest.is_file(),f'{lang} broken {a[key]}')
                graph=doc.jsonld;self.assertEqual(graph['inLanguage'],lang);self.assertEqual(graph['url'],BASE+route)
                app=graph['mainEntity'];self.assertEqual(app['downloadUrl'],'https://apps.apple.com/app/id6760269404');self.assertEqual(app['operatingSystem'],'iOS 16.0 or later')
                self.assertNotIn('aggregateRating',app);self.assertNotIn('offers',app);self.assertNotIn('review',app)
        self.assertEqual(len(headlines),3);self.assertEqual(len(descriptions),3)
    def test_sitemap_and_robots(self):
        ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9','x':'http://www.w3.org/1999/xhtml'}
        nodes=ET.parse(ROOT/'sitemap.xml').getroot().findall('s:url',ns)
        self.assertEqual({n.find('s:loc',ns).text for n in nodes},{BASE+r for r in ROUTES.values()})
        for n in nodes:
            self.assertEqual({a.attrib['hreflang']:a.attrib['href'] for a in n.findall('x:link',ns)},{**{l:BASE+r for l,r in ROUTES.items()},'x-default':BASE})
        self.assertIn('Sitemap: '+BASE+'sitemap.xml',(ROOT/'robots.txt').read_text())

if __name__=='__main__':unittest.main(verbosity=2)
