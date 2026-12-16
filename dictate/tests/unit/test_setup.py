"""The merge rules of `dictate setup`, without a desktop."""

from dataclasses import replace

import pytest
from hamcrest import assert_that, equal_to, is_

from dictate import config
from dictate.gnome import setup

BASE = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/"


def test_gsettings_lists_read_back() -> None:
    assert_that(setup.parse_variant("@a(ss) []"), is_(equal_to([])))
    assert_that(setup.parse_variant("@as []"), is_(equal_to([])))
    assert_that(
        setup.parse_variant("[('xkb', 'us+intl'), ('ibus', 'dictate')]"),
        is_(equal_to([("xkb", "us+intl"), ("ibus", "dictate")])),
    )


def test_sources_and_paths_format_for_gsettings() -> None:
    assert_that(
        setup.format_sources([("ibus", "dictate"), ("xkb", "us")]),
        is_(equal_to("[('ibus', 'dictate'), ('xkb', 'us')]")),
    )
    assert_that(setup.format_sources([]), is_(equal_to("@a(ss) []")))
    assert_that(setup.format_paths([]), is_(equal_to("@as []")))


def test_auto_takes_the_users_first_plain_layout() -> None:
    sources = [("ibus", "mozc-jp"), ("xkb", "es"), ("xkb", "us")]
    assert_that(setup.pick_layout(sources, "auto"), is_(equal_to("es")))


def test_auto_without_a_plain_layout_is_us() -> None:
    assert_that(setup.pick_layout([], "auto"), is_(equal_to("us")))


def test_a_given_layout_wins() -> None:
    assert_that(setup.pick_layout([("xkb", "es")], "us+intl"), is_(equal_to("us+intl")))


def test_the_engine_goes_first_and_the_users_sources_stay() -> None:
    sources = [("xkb", "es"), ("ibus", "mozc-jp")]
    assert_that(
        setup.merge_sources(sources, "es"),
        is_(equal_to([("ibus", "dictate"), ("xkb", "es"), ("ibus", "mozc-jp")])),
    )


def test_the_layout_is_added_when_the_user_lacks_it() -> None:
    assert_that(
        setup.merge_sources([("xkb", "us")], "us+intl"),
        is_(equal_to([("ibus", "dictate"), ("xkb", "us+intl"), ("xkb", "us")])),
    )


def test_merging_sources_twice_changes_nothing() -> None:
    once = setup.merge_sources([("xkb", "us+intl")], "us+intl")
    assert_that(setup.merge_sources(once, "us+intl"), is_(equal_to(once)))


SIMPLE_XML = """<component><engines>
<engine><name>xkb:us::eng</name><layout>us</layout></engine>
<engine><name>xkb:us:intl:eng</name><layout>us</layout><layout_variant>intl</layout_variant></engine>
<engine><name>xkb:us:intl:fra</name><layout>us</layout><layout_variant>intl</layout_variant></engine>
<engine><name>xkb:es::spa</name><layout>es</layout></engine>
</engines></component>"""


def test_layout_engines_reads_each_layouts_first_engine() -> None:
    assert_that(
        setup.layout_engines(SIMPLE_XML),
        is_(
            equal_to(
                {"us": "xkb:us::eng", "us+intl": "xkb:us:intl:eng", "es": "xkb:es::spa"}
            )
        ),
    )


def test_plain_layouts_become_ibus_engines_so_no_source_is_xkb() -> None:
    engines = setup.layout_engines(SIMPLE_XML)
    assert_that(
        setup.merge_sources(
            [("xkb", "us+intl"), ("ibus", "mozc-jp")], "us+intl", engines
        ),
        is_(
            equal_to(
                [("ibus", "dictate"), ("ibus", "xkb:us:intl:eng"), ("ibus", "mozc-jp")]
            )
        ),
    )


def test_a_layout_ibus_lacks_stays_xkb() -> None:
    assert_that(
        setup.merge_sources([], "fr+bepo", setup.layout_engines(SIMPLE_XML)),
        is_(equal_to([("ibus", "dictate"), ("xkb", "fr+bepo")])),
    )


def test_converting_twice_changes_nothing() -> None:
    engines = setup.layout_engines(SIMPLE_XML)
    once = setup.merge_sources([("xkb", "us+intl")], "us+intl", engines)
    assert_that(setup.merge_sources(once, "us+intl", engines), is_(equal_to(once)))


def test_other_shortcuts_are_kept_and_stale_ones_found() -> None:
    paths = [f"{BASE}custom0/", f"{BASE}dictate/", f"{BASE}dictate-fr/"]
    wanted, stale = setup.merge_paths(paths, ["en", "es"])
    assert_that(
        wanted,
        is_(equal_to([f"{BASE}custom0/", f"{BASE}dictate-en/", f"{BASE}dictate-es/"])),
    )
    assert_that(stale, is_(equal_to([f"{BASE}dictate/", f"{BASE}dictate-fr/"])))


def test_shortcuts_default_and_can_be_given() -> None:
    assert_that(
        setup.shortcuts(["en", "es"], ["es=<Super>s"]),
        is_(equal_to({"en": "<Super>i", "es": "<Super>s"})),
    )


def test_a_language_without_a_default_needs_a_shortcut() -> None:
    with pytest.raises(setup.SetupError):
        setup.shortcuts(["fr"], [])


def test_a_shortcut_for_an_unknown_language_is_refused() -> None:
    with pytest.raises(setup.SetupError):
        setup.shortcuts(["en"], ["fr=<Super>f"])


def test_the_config_is_sorted_and_quoted() -> None:
    text = setup.render_config({"DICTATE_METHOD": "ime", "DICTATE_LAYOUT": "us"})
    assert_that(
        text.splitlines()[-2:],
        is_(equal_to(['DICTATE_LAYOUT="us"', 'DICTATE_METHOD="ime"'])),
    )


def test_a_dry_run_removes_no_stale_shortcut(monkeypatch) -> None:  # noqa: ANN001
    ran: list[tuple[str, ...]] = []
    s = setup.Session(dry_run=True, out=lambda _line: None)
    paths = f"['{BASE}dictate/']"
    values = {
        "custom-keybindings": paths,
        "name": "''",
        "command": "''",
        "binding": "''",
    }

    def fake_run(*argv: str, check: bool = True) -> object:  # noqa: ARG001
        ran.append(argv)

        class Done:
            returncode = 0
            stdout = values.get(argv[-1], "''")
            stderr = ""

        return Done()

    monkeypatch.setattr(s, "run", fake_run)
    setup._shortcuts(s, {"en": "<Super>i"}, "/usr/bin/dictate")  # noqa: SLF001
    assert_that([a for a in ran if a[1] != "get"], is_(equal_to([])))
    assert_that(any("removed" in c for c in s.changes), is_(True))


def test_saved_shortcuts_are_kept() -> None:
    saved = {"DICTATE_SHORTCUT_FR": "<Super>f"}
    assert_that(
        setup.shortcuts(["en", "fr"], [], saved),
        is_(equal_to({"en": "<Super>i", "fr": "<Super>f"})),
    )


def test_a_language_code_is_checked() -> None:
    with pytest.raises(setup.SetupError):
        setup.shortcuts(["en/../x"], ["en/../x=<Super>x"])


def test_the_machines_defaults_survive_a_plain_run(tmp_path, monkeypatch) -> None:  # noqa: ANN001
    system = tmp_path / "etc"
    system.write_text('DICTATE_LANGUAGES="en fr"\nDICTATE_METHOD="paste"\n')
    monkeypatch.setenv("DICTATE_SYSTEM_CONFIG", str(system))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "cfg"))
    args = setup.parser().parse_args([])
    user = setup._user_values(args, None)  # noqa: SLF001
    merged = setup._effective(user)  # noqa: SLF001
    assert_that("DICTATE_LANGUAGES" in user, is_(False))
    assert_that(merged["DICTATE_LANGUAGES"], is_(equal_to("en fr")))
    assert_that(merged["DICTATE_METHOD"], is_(equal_to("paste")))


def test_the_units_follow_the_method_and_the_transcriber_url() -> None:
    base = config.Config()
    assert_that(
        setup.wanted_units(base),
        is_(equal_to(["dictate-indicator.service", "dictate-whisper.service"])),
    )
    assert_that(
        setup.wanted_units(replace(base, method="paste")),
        is_(
            equal_to(
                [
                    "dictate-indicator.service",
                    "ydotool.service",
                    "dictate-whisper.service",
                ]
            )
        ),
    )


def test_another_transcriber_leaves_dictate_whisper_off() -> None:
    elsewhere = replace(config.Config(), url="http://127.0.0.1:9000")
    remote = replace(config.Config(), backend="openai", url="https://api.example.com")
    for cfg in (elsewhere, remote):
        assert_that(
            setup.wanted_units(cfg), is_(equal_to(["dictate-indicator.service"]))
        )


def test_a_hosted_backend_with_the_local_fallback_keeps_dictate_whisper() -> None:
    cfg = config.Config(
        backend="openai", url="https://x.example", fallback_url=config.Config.url
    )
    assert_that(
        setup.wanted_units(cfg),
        is_(equal_to(["dictate-indicator.service", "dictate-whisper.service"])),
    )
