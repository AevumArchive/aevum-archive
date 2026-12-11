"""NPC discovery preserves distinguished cards and keeps portraits inside dossiers."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DirectoryParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards, self.images, self.shelves, self.ids = [], [], [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if 'npc-card' in attrs.get('class', '').split():
            self.cards.append((tag, attrs))
        if tag == 'img':
            self.images.append(attrs['src'])
        if tag == 'a' and attrs.get('href', '').startswith('#'):
            self.shelves.append(attrs['href'][1:])


class NpcDirectoryTest(unittest.TestCase):
    def setUp(self):
        self.page = (ROOT / 'npcs/index.html').read_text(encoding='utf-8')
        self.parsed = DirectoryParser()
        self.parsed.feed(self.page)

    def test_all_entries_remain_public_without_script_and_have_no_portrait_elements(self):
        self.assertEqual(len(self.parsed.cards), 63)
        for tag, attrs in self.parsed.cards:
            self.assertNotIn('hidden', attrs)
            self.assertNotIn('style', attrs)
            if tag == 'a':
                self.assertTrue((ROOT / attrs['href'].removeprefix('/aevum-archive/')).is_file())
        self.assertEqual(self.parsed.images, ['/aevum-archive/assets/archive-mark.svg'])
        self.assertNotIn('assets/images/', self.page)
        self.assertNotIn('Enski', self.page)
        self.assertNotIn('Tenrei', self.page)

    def test_distinguished_cards_keep_two_artwork_exceptions(self):
        for special in ('npc-feature-lilith', 'npc-feature-veyr', 'npc-feature-izumi',
                        'npc-feature-bomir', 'npc-feature-peter', 'npc-feature-kaede', 'npc-feature-death'):
            self.assertEqual(sum(special in attrs['class'].split() for _, attrs in self.parsed.cards), 1)
        old_styles = (ROOT / 'assets/npc-index.css').read_text(encoding='utf-8')
        self.assertEqual(set(re.findall(r'assets/images/([^"\)]+)', old_styles)), {'lilith.png', 'veyr.png'})
        for color in ('rgba(109, 222, 145, .18)', 'rgba(231, 189, 89, .2)', 'rgba(132, 25, 38, .22)'):
            self.assertIn(color, old_styles)
        new_styles = (ROOT / 'assets/npc-directory.css').read_text(encoding='utf-8')
        self.assertNotIn('url(', new_styles)

    def test_shelves_and_count_are_consistent(self):
        expected = ['all-npcs', 'current-npcs', 'sovereigns', 'divine-alliance', 'servants',
                    'tengoku-clan', 'house-zenith', 'known-figures', 'contained-records', 'silver-monarch']
        self.assertEqual(self.parsed.shelves, expected)
        for shelf in expected:
            self.assertIn(shelf, self.parsed.ids)
            self.assertIn(f'href="#{shelf}"', self.page)
        self.assertEqual(len(self.parsed.ids), len(set(self.parsed.ids)))
        self.assertIn('<strong>Known Figures</strong><small>14 records</small>', self.page)
        self.assertIn('<strong>All NPCs</strong><small>9 shelves</small>', self.page)
        self.assertRegex(self.page, r'<strong>60</strong>\s*<span>NPCs discovered</span>')
        major_shelf = self.page.split('id="sovereigns"', 1)[1].split('</section>', 1)[0]
        kaede = 'href="/aevum-archive/npcs/kaede.html"'
        self.assertNotIn(kaede, major_shelf)
        self.assertIn('<strong>Major Presences</strong><small>4 records</small>', self.page)
        self.assertIn('<h2 id="sovereigns-title">Major Presences</h2>', major_shelf)
        self.assertIn('<span class="npc-count">4 records</span>', major_shelf)
        death = 'href="/aevum-archive/npcs/death.html"'
        self.assertIn(death, major_shelf)
        self.assertEqual(self.page.count(death), 1)
        major_grid = major_shelf.split('class="npc-compact-grid"', 1)[1].split('\n    </div>', 1)[0]
        self.assertEqual(re.findall(r'href="/aevum-archive/npcs/([^"]+)\.html"', major_grid),
                         ['lilith', 'veyr', 'death', 'sirus'])
        self.assertIn('<strong>Restricted</strong><small>7 records</small>', self.page)
        restricted = self.page.split('id="contained-records"', 1)[1].split('</section>', 1)[0]
        self.assertIn(kaede, restricted)
        self.assertEqual(self.page.count(kaede), 1)
        faceless = 'href="/aevum-archive/npcs/the-faceless.html"'
        self.assertIn(faceless, restricted)
        self.assertEqual(self.page.count(faceless), 1)
        self.assertIn("An entity that possessed the earlier Faaram", restricted)
        self.assertNotIn('broken loyalty', self.page)

    def test_nobody_is_counted_once_in_the_restricted_archive(self):
        shelf = self.page.split('id="contained-records"', 1)[1].split('</section>', 1)[0]
        parsed_shelf = DirectoryParser()
        parsed_shelf.feed(shelf)
        href = '/aevum-archive/npcs/nobody.html'
        self.assertEqual(len(parsed_shelf.cards), 7)
        self.assertIn('<span class="npc-count">7 records</span>', shelf)
        self.assertIn(href, [attrs.get('href') for _, attrs in parsed_shelf.cards])
        self.assertEqual(self.page.count(href), 1)

    def test_tengoku_has_all_six_profiles_once_in_its_own_shelf(self):
        clan_section = self.page.split('id="tengoku-clan"', 1)[1].split('</section>', 1)[0]
        clan = DirectoryParser()
        clan.feed(clan_section)
        self.assertEqual(len(clan.cards), 6)
        self.assertFalse(clan.images)
        for name, slug in [('zenith', 'zenith-kurogane'), ('kiyoko', 'kiyoko-kurogane'),
                           ('asakura', 'asakura-kurogane'), ('kenka', 'kenka'), ('kenji', 'kenji'), ('daiki', 'daiki')]:
            href = f'/aevum-archive/npcs/{slug}.html'
            self.assertEqual(sum(attrs.get('href') == href for _, attrs in self.parsed.cards), 1)
            self.assertTrue(any(attrs.get('href') == href and f'tengoku-card--{name}' in attrs['class'].split()
                                for _, attrs in clan.cards))

    def test_house_zenith_council_links_the_correct_dossiers(self):
        shelf = self.page.split('id="house-zenith"', 1)[1].split('</section>', 1)[0]
        house = (ROOT / 'lore/noble-houses/house-zenith.html').read_text(encoding='utf-8')
        astera = (ROOT / 'characters/astera-zenith.html').read_text(encoding='utf-8')
        legend = astera.split('<ul class="council-key"', 1)[1].split('</ul>', 1)[0]
        self.assertIn('<strong>House Zenith</strong><small>5 records</small>', self.page)
        expected = [('O', 'odran-velk'), ('A', 'aelvoss'), ('M', 'mara-daemmerhain'),
                    ('C', 'caelorn'), ('S', 'selene-dornveil')]
        self.assertEqual(re.findall(r'data-council-member="(.)" href="/aevum-archive/npcs/([^"]+)\.html"', legend),
                         expected)
        for initial, slug in expected:
            with self.subTest(slug=slug):
                href = f'href="/aevum-archive/npcs/{slug}.html"'
                self.assertEqual(self.page.count(href), 1)
                self.assertIn(f'data-council-member="{initial}" {href}', shelf)
                self.assertIn(href, house)
                dossier = (ROOT / f'npcs/{slug}.html').read_text(encoding='utf-8')
                self.assertIn('characters/astera-zenith.html#zenith-council', dossier)
                self.assertIn('lore/noble-houses/house-zenith.html', dossier)

    def test_new_portrait_dossiers_match_their_shelves_and_catalogue_entries(self):
        catalogue = (ROOT / 'world-items/index.html').read_text(encoding='utf-8')
        expected = [
            ('sirus', 'sovereigns', '1086', '1448', 'Unmeasured', None),
            ('eirene', 'known-figures', '1024', '1536', None, 'halo-of-mercy'),
            ('nemea', 'known-figures', '1199', '1312', 'Unmeasured', 'merchants-ledger'),
        ]
        for slug, shelf, width, height, power, relic in expected:
            with self.subTest(slug=slug):
                href = f'/aevum-archive/npcs/{slug}.html'
                art = f'/aevum-archive/assets/images/{slug}.webp'
                section = self.page.split(f'id="{shelf}"', 1)[1].split('</section>', 1)[0]
                dossier = (ROOT / f'npcs/{slug}.html').read_text(encoding='utf-8')
                self.assertIn(f'href="{href}"', section)
                self.assertNotIn(art, section)
                self.assertRegex(dossier, rf'src="{re.escape(art)}(?:\?v=[^"]+)?" width="{width}" height="{height}"')
                if power is None:
                    card = section.split(f'href="{href}"', 1)[1].split('</a>', 1)[0]
                    self.assertNotRegex(card + dossier, r'Power Level|\bPL\b')
                else:
                    self.assertIn(f'<dt>Power Level</dt><dd>{power}</dd>', dossier)
                if relic:
                    self.assertIn(f'id="{relic}"', catalogue)
                    self.assertIn(f'href="{href}#{relic}"', catalogue)
                    self.assertIn(f'href="/aevum-archive/world-items/#{relic}"', dossier)

    def test_death_has_a_symbolic_dossier_and_historical_links(self):
        dossier = (ROOT / 'npcs/death.html').read_text(encoding='utf-8')
        parsed = DirectoryParser()
        parsed.feed(dossier)
        self.assertEqual(parsed.images, ['/aevum-archive/assets/archive-mark.svg'])
        self.assertEqual(len(set(parsed.ids)), len(parsed.ids))
        self.assertTrue(set(parsed.shelves).issubset(parsed.ids))
        self.assertIn('<dt>Power Level</dt><dd>Unknown</dd>', dossier)
        self.assertIn('<svg class="death-clock"', dossier)
        self.assertIn('Peter went on to become OBAMA’s right hand.', dossier)
        self.assertNotIn('in Aevum', dossier)
        self.assertNotIn('unknowns', parsed.ids)
        self.assertNotIn('data-death-pause', dossier)
        for role, path in [('Former Student', 'characters/obama.html'),
                           ('Historical Connection', 'npcs/peter.html')]:
            self.assertRegex(dossier, rf'href="/aevum-archive/{re.escape(path)}">\s*<small>{role}</small>')
            related = (ROOT / path).read_text(encoding='utf-8')
            self.assertIn('href="/aevum-archive/npcs/death.html#threads-of-fate"', related)
        bonds = (ROOT / 'characters/bonds.html').read_text(encoding='utf-8')
        self.assertIn('class="tree-node death-bond" href="/aevum-archive/npcs/death.html"', bonds)

    def test_servants_are_grouped_under_their_existing_affiliations(self):
        shelf = self.page.split('id="servants"', 1)[1].split('</section>', 1)[0]
        groups = re.findall(r'data-npc-affiliation="([^"]+)">(.*?)(?=class="npc-ledger-group|$)', shelf, re.S)
        expected = [
            ('Faaram', ['uwu', 'jiro', 'ichiro', 'keanu', 'timeo', 'arisu']),
            ('Faaram', ['nox', 'nyx', 'rapax', 'poison', 'yori', 'kimiko']),
            ('OBAMA', ['peter', 'hans', 'fritz']),
        ]
        self.assertEqual([(affiliation, re.findall(r'/npcs/([^"]+)\.html"', group))
                          for affiliation, group in groups], expected)

    def test_search_is_local_accessible_and_enhancement_only(self):
        self.assertIn('role="search"', self.page)
        self.assertIn('aria-live="polite"', self.page)
        self.assertIn('data-npc-tools role="search" aria-label="Search NPC records" hidden', self.page)
        script = (ROOT / 'assets/npc-directory.js').read_text(encoding='utf-8')
        self.assertIn("text.normalize('NFKD')", script)
        self.assertNotIn('fetch(', script)
        self.assertNotIn('createElement', script)
        self.assertNotIn('innerHTML', script)
        styles = (ROOT / 'assets/npc-directory.css').read_text(encoding='utf-8')
        self.assertIn('.npc-directory [hidden] { display: none !important; }', styles)
        self.assertIn('prefers-reduced-motion: reduce', styles)
        self.assertIn(':focus-visible', styles)
