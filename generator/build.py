"""Render every plate in every variant.

RENDERERS is the list of plates: file stem -> function of the data snapshot,
the config, a theme, the mobile flag and the motion flag. Tests iterate over
it, so a new plate gets the whole contract battery by being listed here.
"""

from __future__ import annotations

from generator import model
from generator.plates import VARIANTS, contributions, featured, galaxy, languages
from generator.themes import get_theme

RENDERERS = {
    "galaxy-header": lambda snap, config, theme, mobile, motion:
        galaxy.render(model.galaxy(snap, config), config["profile"], theme, mobile, motion, seed=snap.login),
    "stats-card": lambda snap, config, theme, mobile, motion:
        contributions.render(model.weekly_series(snap), snap.counters, config["stats"]["metrics"], theme, mobile,
                             motion),
    "tech-stack": lambda snap, config, theme, mobile, motion:
        languages.render(model.language_shares(snap, config["languages"]["exclude"],
                                               config["languages"]["max_display"]),
                         config["galaxy_arms"], theme, mobile, motion),
    "projects-constellation": lambda snap, config, theme, mobile, motion:
        featured.render(model.featured(snap, config), theme, mobile, motion),
}


def render_all(config: dict, snap) -> dict:
    """{file name: SVG} for each plate in dark, light, mobile and mobile-light.

    A transparent palette draws the same image whatever the mode, so when both configured
    palettes are transparent the -light twins are left out: two files per plate, not four."""
    themes = config["themes"]
    dark_theme = get_theme(themes["dark"], "dark", themes["overrides"])
    light_theme = get_theme(themes["light"], "light", themes["overrides"])
    collapse = dark_theme.transparent and dark_theme == light_theme
    variants = [v for v in VARIANTS if not (collapse and v[0].endswith("-light"))]
    files = {}
    for stem, render in RENDERERS.items():
        for suffix, mode, mobile in variants:
            theme = get_theme(themes[mode], mode, themes["overrides"])
            files[f"{stem}{suffix}.svg"] = render(snap, config, theme, mobile, config["motion"])
    return files
