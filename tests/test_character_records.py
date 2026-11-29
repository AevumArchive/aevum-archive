"""Focused regression checks for the character archive's public record state."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def page(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


class CharacterRecordsTest(unittest.TestCase):
    def test_obama_is_active_across_public_entries(self) -> None:
        detail = page("characters/obama.html")
        hall = page("characters/all.html")
        shelf = page("characters/index.html")
        old_road = page("playthroughs/aizen-ended-road.html")

        self.assertIn("<dt>Status</dt><dd>ACTIVE</dd>", detail)
        self.assertIn('data-status="active" data-name="OBAMA"', hall)
        self.assertIn("Active <span>5</span>", hall)
        self.assertIn("Sealed <span>6</span>", hall)
        self.assertIn("Three current names", shelf)
        self.assertIn('status-card active golden-status" href="/aevum-archive/characters/obama.html"', old_road)

    def test_guts_is_fallen_not_on_the_active_shelf(self) -> None:
        detail = page("characters/guts.html")
        hall = page("characters/all.html")
        shelf = page("characters/index.html")
        playthrough = page("playthroughs/fantasy-medieval.html")

        self.assertIn("<dt>Status</dt><dd>FALLEN</dd>", detail)
        self.assertIn('data-status="fallen" data-name="Guts"', hall)
        self.assertIn("Fallen <span>8</span>", hall)
        self.assertIn("Three current names", shelf)
        self.assertNotIn('href="/aevum-archive/characters/guts.html"', shelf)
        self.assertNotIn('href="/aevum-archive/characters/guts.html"', playthrough)

    def test_tony_reincarnations_have_separate_fallen_records(self) -> None:
        hall = page("characters/all.html")
        tony = page("characters/tony.html")
        current = page("characters/index.html")
        for name in ("Miles", "Josef", "Johann", "Jackson"):
            with self.subTest(name=name):
                profile = f"characters/{name.lower()}.html"
                href = f'href="/aevum-archive/{profile}"'
                detail = page(profile)
                self.assertIn(f'data-status="fallen" data-name="{name}" {href}', hall)
                self.assertIn(f'{href}>{name} · Fallen</a>', tony)
                self.assertNotIn(href, current)
                self.assertIn('class="dossier-state-word">FALLEN</strong>', detail)
                self.assertIn('<dt>Reincarnation of</dt><dd><a href="/aevum-archive/characters/tony.html#incarnations">Tony</a>', detail)
                self.assertIn('class="dossier-portrait dossier-seal"', detail)

    def test_astera_is_active_and_faaram_is_sealed(self) -> None:
        astera = page("characters/astera-zenith.html")
        faaram = page("characters/faaram.html")
        hall = page("characters/all.html")
        shelf = page("characters/index.html")
        old_road = page("playthroughs/aizen-ended-road.html")

        self.assertIn('<span class="astral-status">Active / Alive</span>', astera)
        self.assertIn('Astera returned to the Zenith Estate', astera)
        self.assertIn('<dt>Status</dt><dd>SEALED</dd>', faaram)
        self.assertIn('data-status="active" data-name="Astera Zenith"', hall)
        self.assertIn('data-status="sealed" data-name="Faaram Tempest"', hall)
        self.assertIn('Active <span>5</span>', hall)
        self.assertIn('Sealed <span>6</span>', hall)
        self.assertIn('Lost / Unknown <span>3</span>', hall)
        self.assertIn('Faaram Tempest, Lythariel and William', shelf)
        self.assertIn('01 / Ascended</span><span class="record-state">Sealed</span>', shelf)
        self.assertIn('House Zenith · 5,000 PL.', hall)
        self.assertIn('status-card sealed" href="/aevum-archive/characters/faaram.html"', old_road)

    def test_faaram_origin_timeline_has_a_separate_lost_record(self) -> None:
        hall = page("characters/all.html")
        origin = page("characters/faaram-tempest-origin.html")
        origin_href = 'href="/aevum-archive/characters/faaram-tempest-origin.html"'
        self.assertIn(f'data-status="lost" data-name="Faaram Tempest (Origin Timeline)" {origin_href}', hall)
        self.assertIn('<dt>Origin timeline status</dt><dd>LOST / UNKNOWN</dd>', origin)
        self.assertIn('href="/aevum-archive/characters/faaram.html">Read his current record', origin)
        self.assertIn(origin_href, page("characters/faaram.html"))
        self.assertNotIn(origin_href, page("characters/index.html"))
        self.assertIn('src="/aevum-archive/assets/images/faaram-tempest-origin-empty.png"', origin)
        self.assertNotIn('assets/images/faaram-tempest.png', origin)
        self.assertIn('href="#everthorn">Everthorn</a>', origin)
        marker = '<section class="tempest-section tempest-everthorn" id="everthorn"'
        active_trait = page("characters/faaram.html").split(marker, 1)[1].split("</section>", 1)[0]
        origin_trait = origin.split(marker, 1)[1].split("</section>", 1)[0]
        self.assertEqual(origin_trait, active_trait)
        self.assertNotIn('data-weapon="Icewhisper"', origin)

    def test_kazz_is_active_with_an_enduring_soul(self) -> None:
        hall = page("characters/all.html")
        detail = page("characters/kazz.html")
        href = 'href="/aevum-archive/characters/kazz.html"'
        self.assertIn(f'data-status="active" data-name="Kazz" {href}', hall)
        self.assertIn('<span class="dossier-status">ACTIVE / ALIVE</span>', detail)
        self.assertNotIn(href, page("characters/index.html"))
        self.assertIn("<dt>Whereabouts</dt><dd>Spirit Realm</dd>", detail)
        self.assertIn("<dt>Past bodily death</dt><dd>Killed by the Faceless</dd>", detail)
        self.assertIn("<dt>Soul</dt><dd>Enduring</dd>", detail)
        self.assertIn("Estimated Power Level</span><strong>≈ 4,000", detail)

    def test_portraits_are_not_repeated_below_the_hero(self) -> None:
        for name in (
            "astera-zenith", "beru", "faaram", "guts", "jango", "jonathan",
            "lythariel", "obama", "william-carter", "zeke",
        ):
            with self.subTest(character=name):
                detail = page(f"characters/{name}.html")
                if name == "faaram":
                    self.assertIn('class="tempest-hero"', detail)
                    self.assertEqual(detail.count('src="/aevum-archive/assets/images/faaram-tempest.png"'), 1)
                    self.assertNotIn('class="card portrait-card', detail)
                    continue
                if name == "astera-zenith":
                    self.assertIn('class="astral-hero"', detail)
                    self.assertIn('class="astral-portrait"', detail)
                    self.assertNotIn('class="card portrait-card', detail)
                    continue
                self.assertIn('class="record-hero"', detail)
                self.assertNotIn('class="card portrait-card', detail)
                self.assertIn('role="img" aria-label="Portrait of ', detail)

    def test_gray_orb_visual_does_not_claim_a_canonical_likeness(self) -> None:
        detail = page("characters/faaram.html")
        self.assertIn('class="orb-archive-diagram"', detail)
        self.assertIn("Archive visualization · likeness unknown", detail)
        self.assertIn('/world-items/#gray-orb', detail)

    def test_overlords_grace_keeps_its_signature_layout_and_motion(self) -> None:
        detail = page("characters/faaram.html")
        styles = page("assets/archive-record-refresh.css")
        self.assertIn('class="section grace-section"', detail)
        self.assertIn('class="grace-emblem" aria-hidden="true"', detail)
        self.assertIn("8th recorded bearer", detail)
        self.assertIn("page-detail.route-characters-faaram main.page > .grace-section > .overlord-grace-card", styles)
        self.assertIn("animation: graceOrbit 36s linear infinite", styles)
        self.assertIn("@media (prefers-reduced-motion: reduce)", styles)

    def test_hero_art_uses_uncropped_source_ratio(self) -> None:
        styles = page("assets/archive-record-refresh.css")
        self.assertIn("aspect-ratio: var(--portrait-ratio, 2 / 3)", styles)
        self.assertIn("background-size: cover, contain", styles)
        self.assertIn('images/astera-dark-astral-complete.webp', styles)
        self.assertNotIn('images/astera-zenith.png', styles)
        self.assertTrue((ROOT / "assets/images/astera-dark-astral-complete.webp").is_file())
        for name in ("guts", "jonathan", "obama"):
            self.assertIn(f"body.route-characters-{name} {{ --portrait-ratio:", styles)

    def test_jonathan_landscape_portrait_keeps_full_art_without_letterbox(self) -> None:
        detail = page("characters/jonathan.html")
        styles = page("assets/archive-record-refresh.css")
        self.assertIn('archive-record-refresh.css?v=20261008-jonathan2', detail)
        self.assertIn("route-characters-jonathan .record-hero {\n    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr)", styles)
        self.assertIn("background-size: cover, contain, cover", styles)

    def test_astera_portrait_fits_and_beru_is_sealed(self) -> None:
        astera = page("characters/astera-zenith.html")
        beru = page("characters/beru.html")
        hall = page("characters/all.html")
        shelf = page("characters/index.html")
        styles = page("assets/archive-record-refresh.css")

        self.assertIn("astera-dossier.css?v=20261125-council", astera)
        dossier_styles = page("assets/astera-dossier.css")
        self.assertRegex(dossier_styles, r"\.astral-portrait > img\s*\{\s*display: block;\s*width: 100%;\s*height: auto;\s*mask-image: linear-gradient\(to bottom,")
        self.assertIn("<dt>Current Status</dt><dd>SEALED</dd>", beru)
        self.assertIn('data-status="sealed" data-name="Beru"', hall)
        self.assertIn('Sealed <span>6</span>', hall)
        self.assertNotIn('data-filter="unknown"', hall)
        self.assertNotIn('href="/aevum-archive/characters/beru.html"', shelf)
        self.assertNotIn('href="/aevum-archive/characters/obama.html"', shelf)

    def test_obama_is_separate_from_current_playthrough_shelf(self) -> None:
        shelf = page("characters/index.html")
        hall = page("characters/all.html")
        self.assertIn("Current playthrough", shelf)
        self.assertIn("Three current names", shelf)
        self.assertNotIn('href="/aevum-archive/characters/obama.html"', shelf)
        self.assertIn('data-status="active" data-name="OBAMA"', hall)


if __name__ == "__main__":
    unittest.main()
