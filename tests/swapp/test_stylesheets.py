# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_stylesheets.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the variables of the stylesheets of swapp.

.. _This file is part of SPPAS: https://sppas.org/
..
    -------------------------------------------------------------------------

     ######   ########   ########      ###      ######
    ##    ##  ##     ##  ##     ##    ## ##    ##    ##     the automatic
    ##        ##     ##  ##     ##   ##   ##   ##            annotation
     ######   ########   ########   ##     ##   ######        and
          ##  ##         ##         #########        ##        analysis
    ##    ##  ##         ##         ##     ##  ##    ##         of speech
     ######   ##         ##         ##     ##   ######

    Copyright (C) 2011-2026  Brigitte Bigi, CNRS
    Laboratoire Parole et Langage, Aix-en-Provence, France

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU Affero General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU Affero General Public License for more details.

    You should have received a copy of the GNU Affero General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.

    This banner notice must not be removed.

    -------------------------------------------------------------------------

"""

import os
import re
import unittest

from sppas.ui.swapp.nodes import swappPanelItem
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

# ---------------------------------------------------------------------------


# The colors Whakerexa asks a theme to answer together, in its page about the
# CSS variables: a theme defines all the ones of a group, or none of them.
THEME_GROUPS = (
    ("--body-bg-color", "--bg-color", "--bg-color-alt"),
    ("--fg-color", "--fg-color-alt"),
    ("--header-bg-color", "--header-fg-color"),
    ("--nav-bg-color", "--nav-fg-color"),
    ("--footer-bg-color", "--footer-fg-color"),
    ("--buttons-bg-color", "--buttons-bg-color-hover", "--buttons-fg-color"),
    ("--a-color", "--li-color"),
    ("--border-color", "--border-color-alt"),
    ("--h1-color", "--h2-color", "--h3-color", "--h4-color", "--h5-color", "--h6-color"),
    ("--blockquote-border-color", "--blockquote-footer-color",
     "--blockquote-bg-color", "--blockquote-fg-color"),
    ("--table-cell-bg-color", "--table-row-stripped-bg-color",
     "--table-head-bg-color", "--table-head-fg-color",
     "--table-caption-bg-color", "--table-caption-fg-color"),
    ("--card-bg-color", "--card-fg-color"),
    ("--dialog-bg-color", "--dialog-fg-color"),
    ("--progress-bg-color", "--progress-fg-color"),
    ("--mark-bg-color", "--mark-fg-color"),
    ("--switch-bg-color", "--switch-slider-on-color", "--switch-slider-off-color"),
    ("--custom-color1", "--custom-color2")
)

# The variables of a theme which hold its four pairs of colors, the color of
# its links and its border.
THEME_PAIRS = (
    "--bg-color-1", "--fg-color-1", "--bg-color-2", "--fg-color-2",
    "--bg-color-3", "--fg-color-3", "--bg-color-4", "--fg-color-4",
    "--link-color-1", "--border-color-1"
)

# The selector of the pairs, in each mode.
PAIRS_SELECTORS = (":root", ":root.dark")

# The selector of the gradients, for each selector of the pairs.
GRADIENTS_SELECTORS = {":root": ":root:not(.dark)", ":root.dark": ":root.dark"}

# The selector of what the pairs give to the variables, in the two modes.
COMMON_SELECTOR = ":root:not(.dark), :root.dark"

# What the sheets write and the gallery does not show: the modes, which its two
# buttons change, the menu of a page, which is on its edge, the state of a page
# which waits for the answer of the Desktop, and the panels which are children
# of the main content of a page.
NOT_IN_THE_GALLERY = {"dark", "contrast", "nav-wexa", "side", "nav-content", "exit-waiting", "panel-item"}

# The sheets of Whakerexa loaded by every page of swapp.
WEXA_SHEETS = ("wexa.css", "layout.css", "button.css", "menu.css", "dialog.css")

# ---------------------------------------------------------------------------


def read_sheet(path):
    """Return the content of a stylesheet, without its comments.

    :param path: (str) Path of the stylesheet, from the root which is served
    :return: (str) The rules of the stylesheet

    """
    root = os.path.abspath(__file__)
    for _ in range(3):
        root = os.path.dirname(root)
    with open(os.path.join(root, path), encoding="utf-8") as sheet:
        return re.sub(r"/\*.*?\*/", "", sheet.read(), flags=re.DOTALL)

# ---------------------------------------------------------------------------


def declared_in(rules):
    """Return the variables which are given a value.

    :param rules: (str) Rules of a stylesheet
    :return: (set) Names of variables

    """
    return set(re.findall(r"(?<![\w-])(--[\w-]+)\s*:", rules))

# ---------------------------------------------------------------------------


def required_by(rules):
    """Return the variables which are read without any fallback value.

    :param rules: (str) Rules of a stylesheet
    :return: (set) Names of variables

    """
    return set(re.findall(r"var\(\s*(--[\w-]+)\s*\)", rules))

# ---------------------------------------------------------------------------


def read_by(rules):
    """Return the variables which are read, with a fallback value or not.

    :param rules: (str) Rules of a stylesheet
    :return: (set) Names of variables

    """
    return set(re.findall(r"var\(\s*(--[\w-]+)", rules))

# ---------------------------------------------------------------------------


def declared_for(rules, selector):
    """Return the variables which are given a value by a selector.

    :param rules: (str) Rules of a stylesheet
    :param selector: (str) The whole selector of the rules to look at
    :return: (set) Names of variables

    """
    names = set()
    for found, body in re.findall(r"([^{}]+){([^{}]*)}", rules):
        if " ".join(found.split()) == selector:
            names |= declared_in(body)
    return names

# ---------------------------------------------------------------------------


def value_of(rules, selector, name):
    """Return the value a selector gives to a variable.

    :param rules: (str) Rules of a stylesheet
    :param selector: (str) The whole selector of the rules to look at
    :param name: (str) Name of the variable
    :return: (str) The last value which is given, or an empty string

    """
    value = ""
    for found, body in re.findall(r"([^{}]+){([^{}]*)}", rules):
        if " ".join(found.split()) == selector:
            for given in re.findall(re.escape(name) + r"\s*:([^;]*);", body):
                value = given.strip()
    return value

# ---------------------------------------------------------------------------


def colors_in(value):
    """Return the colors written in a value, a gradient for example.

    :param value: (str) Value of a variable
    :return: (list) Tuples of the red, green and blue components

    """
    found = re.findall(r"rgba?\((\d+), (\d+), (\d+)", value)
    return [tuple(int(component) for component in color) for color in found]

# ---------------------------------------------------------------------------


def opacity_of(value):
    """Return the opacity of a color.

    :param value: (str) Value of a variable, a single color
    :return: (float) A value from 0 to 1, 1 if the color is opaque

    """
    found = re.search(r"rgba\(\d+, \d+, \d+, ([\d.]+)\)", value)
    if found is None:
        return 1.
    return float(found.group(1))

# ---------------------------------------------------------------------------


def blended(color, opacity, behind):
    """Return the color which is seen when a translucent one is over another.

    :param color: (tuple) Red, green and blue components
    :param opacity: (float) Opacity of the color, from 0 to 1
    :param behind: (tuple) Red, green and blue components
    :return: (tuple) Red, green and blue components

    """
    return tuple(opacity * c + (1. - opacity) * b for c, b in zip(color, behind))

# ---------------------------------------------------------------------------


def contrast_ratio(color1, color2):
    """Return the contrast ratio of two colors, as WCAG defines it.

    :param color1: (tuple) Red, green and blue components
    :param color2: (tuple) Red, green and blue components
    :return: (float) A value from 1 to 21

    """
    luminances = list()
    for color in (color1, color2):
        linear = list()
        for component in color:
            level = component / 255.
            if level <= 0.04045:
                linear.append(level / 12.92)
            else:
                linear.append(((level + 0.055) / 1.055) ** 2.4)
        luminances.append(0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2])
    return (max(luminances) + 0.05) / (min(luminances) + 0.05)

# ---------------------------------------------------------------------------


class TestStylesheets(unittest.TestCase):
    """Each variable has a value where it is read, whatever the theme."""

    def setUp(self):
        self.wexa = set()
        self.wexa_reads = set()
        for name in WEXA_SHEETS:
            rules = read_sheet(swapp_settings.wexa_statics + "css/" + name)
            self.wexa |= declared_in(rules)
            self.wexa_reads |= read_by(rules)
        self.main = read_sheet(swapp_settings.css + "main_swapp.css")
        self.theme = read_sheet(swapp_settings.css + "main_swapp_theme.css")

    # -----------------------------------------------------------------------

    def test_gallery_declares_the_theme(self):
        """The dossier declares the theme of swapp to the loader, as its default one."""
        content = read_sheet(os.path.join(os.path.dirname(os.path.dirname(swapp_settings.css)), "swapp.html"))
        self.assertIn('data-themes="swapp:./css/main_swapp_theme.css"', content)
        self.assertIn('data-default="swapp"', content)

    # -----------------------------------------------------------------------

    def test_gallery_shows_what_the_sheets_write(self):
        """Each class and each identifier of the sheets the gallery loads is in one of its samples."""
        folder = os.path.dirname(os.path.dirname(swapp_settings.css))
        content = read_sheet(os.path.join(folder, "swapp.html"))
        start = content.index("<h1>The gallery</h1>")
        samples = content[start:content.index("<h1>The theme</h1>")]
        shown = set(re.findall(r'\sid="([^"]+)"', samples))
        for names in re.findall(r'\sclass="([^"]+)"', samples):
            shown |= set(names.split())

        sheets = re.findall(r'href="css/([\w.]+)"', content)
        for name in ("main_swapp.css", "main_swapp_identity.css", "app_annotate.css", "app_convert.css",
                     "app_dashboard.css", "app_plugins.css", "app_setup.css"):
            self.assertIn(name, sheets)
        for name in sheets:
            selectors = " ".join(re.findall(r"([^{};]+){", read_sheet(swapp_settings.css + name)))
            written = set(re.findall(r"[.#]([a-zA-Z][\w-]*)", selectors))
            self.assertEqual(set(), written - shown - NOT_IN_THE_GALLERY, name)

    # -----------------------------------------------------------------------

    def test_gallery_is_complete(self):
        """An identifier is there once, and the images of the samples exist."""
        folder = os.path.dirname(os.path.dirname(swapp_settings.css))
        content = read_sheet(os.path.join(folder, "swapp.html"))
        identifiers = re.findall(r'\sid="([^"]+)"', content)
        self.assertEqual(len(set(identifiers)), len(identifiers))
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        for name in set(re.findall(r'<img[^>]*\ssrc="([^"]+)"', content)):
            self.assertTrue(os.path.isfile(os.path.join(root, folder, name)), name)

    # -----------------------------------------------------------------------

    def test_gallery_shows_the_buttons_of_a_state(self):
        """The buttons which say the reach of their action are among the samples of buttons."""
        content = read_sheet(os.path.join(os.path.dirname(os.path.dirname(swapp_settings.css)), "swapp.html"))
        start = content.index("<h2>The buttons</h2>")
        samples = content[start:content.index("<h2>", start + 1)]
        for name in ("success-button", "warning-button", "danger-button"):
            self.assertIn('class="' + name + '"', samples)

    # -----------------------------------------------------------------------

    def test_rules_of_the_own_pages_are_in_the_identity(self):
        """The websites and the spin-off have none of them: main_swapp.css does not hold them."""
        identity = read_sheet(swapp_settings.css + "main_swapp_identity.css")
        for name in ("version-block", "filters-texts", "trash-type", "trash-size", "trash-date",
                     "log-debug", "log-info", "log-warning", "log-error", "log-critical"):
            with self.subTest(name=name):
                self.assertIn("." + name, identity)
                self.assertNotIn("." + name, self.main)
        for name in ("filters_relations", "trace_actions", "trace_panels"):
            with self.subTest(name=name):
                self.assertIn("#" + name, identity)
                self.assertNotIn("#" + name, self.main)

    # -----------------------------------------------------------------------

    def test_each_width_of_a_panel_has_its_rule(self):
        """The columns of a list of panels are aligned whatever the width the Python class gives them."""
        for width in swappPanelItem.WIDTHS:
            with self.subTest(width=width):
                self.assertIn(".panels-list > li > .flex-panel > .width_{:d} {{".format(width), self.main)

    # -----------------------------------------------------------------------

    def test_sizes_follow_the_text(self):
        """A rem is the same whatever the size of the text: only the variables of the layout have some."""
        for line in self.main.split("\n"):
            if re.search(r"\d+rem\b", line) is not None:
                with self.subTest(line=line.strip()):
                    self.assertIn("--size-divisor", line)

    # -----------------------------------------------------------------------

    def test_sizes_of_the_apps_follow_the_text(self):
        """The apps have no size in rem."""
        for name in ("app_annotate.css", "app_convert.css", "app_dashboard.css", "app_plugins.css",
                     "app_tailorphon.css", "main_swapp_identity.css"):
            with self.subTest(sheet=name):
                self.assertIsNone(re.search(r"\d+rem\b", read_sheet(swapp_settings.css + name)))

    # -----------------------------------------------------------------------

    def test_apps_keep_the_icon_of_a_button(self):
        """The space between an icon and its text is the one of main_swapp.css in all the apps."""
        annotate = read_sheet(swapp_settings.css + "app_annotate.css")
        self.assertNotIn("#annotate_panels", annotate)
        self.assertEqual("var(--typography-spacing-horizontal)",
                         value_of(annotate, ".annotate-steps button > [data-icon] > svg", "margin-right"))

    # -----------------------------------------------------------------------

    def test_rows_of_the_formats_are_not_striped(self):
        """The rule of Convert has the cells of the one of Whakerexa, which colors a row out of two."""
        rows = "tbody tr:nth-child(even) "
        table = "#convert_destination_section table[aria-labelledby=\"convert_formats_h\"] "
        selector = table + rows + "td, " + table + rows + "th"
        self.assertEqual("var(--table-cell-bg-color)",
                         value_of(read_sheet(swapp_settings.css + "app_convert.css"), selector, "background-color"))

    # -----------------------------------------------------------------------

    def test_main_needs_no_other_sheet(self):
        """The websites load main_swapp.css, neither the theme nor the identity."""
        known = self.wexa | declared_in(self.main)
        self.assertEqual(set(), required_by(self.main) - known)

    # -----------------------------------------------------------------------

    def test_icon_of_a_button_is_set_apart_from_its_text(self):
        """Any button with an icon and a text has a space between them."""
        selector = "button[data-icon]:not(.menuitem, .text-reveal-button, .icon-button, [name='menu-button']) > svg"
        self.assertEqual("var(--typography-spacing-horizontal)", value_of(self.main, selector, "margin-right"))

    # -----------------------------------------------------------------------

    def test_text_of_a_button_is_kept_away_from_its_border(self):
        """The buttons of all the pages have the same padding."""
        selector = ("button:where(:not(.menuitem, .text-reveal-button, .icon-button, "
                    "[name='menu-button'], [name='popup-close-btn']))")
        for name in ("padding-top", "padding-bottom"):
            self.assertEqual("calc(0.5 * var(--typography-spacing-vertical))", value_of(self.main, selector, name))

    # -----------------------------------------------------------------------

    def test_link_which_downloads_a_file(self):
        """It is high enough whatever the size of the text is, and its border replaces the underline."""
        selector = "a[download]:not(:has(> img))"
        self.assertEqual("max(24px, calc(var(--typography-spacing-vertical) + var(--font-size)))",
                         value_of(self.main, selector, "min-height"))
        self.assertEqual("var(--border-width) solid currentColor", value_of(self.main, selector, "border"))
        self.assertEqual("none", value_of(self.main, selector, "text-decoration"))

    # -----------------------------------------------------------------------

    def test_text_of_an_app_is_not_under_its_button(self):
        """With the high contrast, a card is as high as its text."""
        self.assertEqual("auto", re.search(r"\.contrast \.app-content {\s*height: (\w+);", self.main).group(1))
        self.assertEqual("", value_of(self.main, ".contrast .app-description", "max-height"))
        self.assertEqual("calc(23 * var(--font-size))",
                         re.search(r"\.contrast \.app {\s*height: ([^;]+);", self.main).group(1))

    # -----------------------------------------------------------------------

    def test_status_has_the_color_of_its_state(self):
        """The color of a status is the variable of its state, which a theme can redefine."""
        for status, state in (("ok", "success"), ("warning", "warning"), ("error", "error")):
            self.assertEqual("var(--{:s}-color)".format(state), value_of(self.main, ".file-status-" + status, "color"))

    # -----------------------------------------------------------------------

    def test_page_stays_behind_the_progress(self):
        """The progress is a modal dialog, over the page: no rule hides what is behind it."""
        for name in ("main_swapp.css", "app_convert.css"):
            self.assertNotIn("#progress_section", read_sheet(swapp_settings.css + name))

    # -----------------------------------------------------------------------

    def test_height_of_a_menu_has_a_unit(self):
        """menu.css compares it with a height: a number makes the result invalid."""
        self.assertEqual("0px", value_of(self.main, ":root", "--nav-min-height"))

    # -----------------------------------------------------------------------

    def test_items_of_a_toggle_group_hold_their_text(self):
        """Out of a menu, the size of an item is the one of its text."""
        group = ".toggle-group:not(nav *)"
        for name in ("margin-top", "margin-bottom"):
            self.assertEqual("var(--typography-spacing-vertical)", value_of(self.main, group, name))
        for name, expected in (("flex-basis", "auto"), ("max-width", "none"), ("max-height", "none"),
                               ("padding", "calc(0.5 * var(--typography-spacing-vertical)) calc(0.8 * var(--font-size))")):
            self.assertEqual(expected, value_of(self.main, group + " > .menuitem", name), name)

    # -----------------------------------------------------------------------

    def test_added_variables_are_in_the_layer_of_themes(self):
        """A theme redefines them, whatever its selector is."""
        layer = self.main.index("@layer theme {")
        end = self.main.index("@media", layer)
        in_layer = declared_in(self.main[layer:end])
        added = (declared_in(self.main) & required_by(self.main)) - self.wexa
        self.assertIn("--toc-outline-color", added)
        self.assertEqual(set(), added - in_layer)
        self.assertEqual(set(), added & declared_in(self.main[:layer] + self.main[end:]))

    # -----------------------------------------------------------------------

    def test_setup_has_the_colors_of_the_theme(self):
        """The Setup writes no color: it reads variables that all the themes know."""
        setup = read_sheet(swapp_settings.css + "app_setup.css")
        self.assertIsNone(re.search(r"rgba?\(|#[0-9a-fA-F]{3,8}\s*[;,)]", setup))
        self.assertEqual({"--header-height", "--breadcrumb-font-size", "--breadcrumb-height"}, declared_in(setup))
        self.assertEqual(set(), required_by(setup) - self.wexa - declared_in(setup))

    # -----------------------------------------------------------------------

    def test_setup_steps_are_readable(self):
        """The current step is a button with inverted colors: it differs from the next ones with any theme."""
        setup = read_sheet(swapp_settings.css + "app_setup.css")
        for selector, foreground, background in (
                (".breadcrumb li", "--buttons-fg-color", "--buttons-bg-color"),
                (".breadcrumb li.active", "--buttons-bg-color", "--buttons-fg-color"),
                (".breadcrumb li.visited", "--table-head-fg-color", "--table-head-bg-color")):
            self.assertEqual("var(" + foreground + ")", value_of(setup, selector, "color"))
            self.assertEqual("var(" + background + ")", value_of(setup, selector, "background"))
        self.assertEqual("var(--font-weight-bold)", value_of(setup, ".breadcrumb li.active", "font-weight"))

        # The light mode is written before the dark one.
        for sheet in ("wexa.css", "themes/wexa_theme_aurora.css", "themes/wexa_theme_desert.css",
                      "themes/wexa_theme_highcontrast.css"):
            rules = read_sheet(swapp_settings.wexa_statics + "css/" + sheet)
            for role in ("buttons", "table-head"):
                colors = list()
                for name in ("fg", "bg"):
                    colors.append(re.findall("--{:s}-{:s}-color:".format(role, name)
                                             + r"\s*rgb\((\d+),? (\d+),? (\d+)\)", rules))
                    self.assertEqual(2, len(colors[-1]), (sheet, role, name))
                for foreground, background in zip(colors[0], colors[1]):
                    ratio = contrast_ratio([int(c) for c in foreground], [int(c) for c in background])
                    self.assertGreaterEqual(ratio, 4.5, (sheet, role))

    # -----------------------------------------------------------------------

    def test_buttons_on_one_line_are_aligned(self):
        """A button with an icon is aligned on the ones without: the baseline of its drawing is not used."""
        selector = "button:where(:not(.menuitem, [name='menu-button'], [name='popup-close-btn']))"
        self.assertEqual("middle", value_of(self.main, selector, "vertical-align"))

    # -----------------------------------------------------------------------

    def test_text_over_the_color_of_a_state_is_readable(self):
        """Under the pointer, the background of a success-button is the color of the state."""
        state = ":enabled:is(:hover, :active, :focus)"
        selector = ", ".join("." + name + "-button" + state for name in ("danger", "warning", "success"))
        self.assertEqual("var(--dialog-icon-color)", value_of(self.main, selector, "color"))

        rules = read_sheet(swapp_settings.wexa_statics + "css/wexa.css")
        for mode, text in ((":root:not(.dark)", "light"), (".dark", "dark")):
            given = value_of(self.theme, mode if text == "light" else ":root.dark", "--success-color")
            for color in (given, value_of(rules, mode, "--success-color")):
                if len(color) > 0:
                    ratio = contrast_ratio(colors_in(color)[0],
                                           colors_in(value_of(rules, mode, "--dialog-icon-color"))[0])
                    self.assertGreaterEqual(ratio, 4.5, (text, color))

    # -----------------------------------------------------------------------

    def test_checkbox_of_the_nodes_is_in_the_common_sheet(self):
        """swappHTMLCheckboxNode can be used by any app."""
        self.assertEqual("flex", value_of(self.main, "label.focusable", "display"))
        self.assertNotIn("focusable", read_sheet(swapp_settings.css + "app_setup.css"))

    # -----------------------------------------------------------------------

    def test_theme_adds_nothing(self):
        """A theme defines variables which exist, its pairs, and nothing for the contrast mode."""
        known = self.wexa | self.wexa_reads | declared_in(self.main)
        self.assertEqual(set(THEME_PAIRS), declared_in(self.theme) - known)
        self.assertNotIn(".contrast", self.theme)

    # -----------------------------------------------------------------------

    def test_theme_answers_whole_groups(self):
        """A group of colors is defined entirely, in the two modes, or not at all."""
        common = declared_for(self.theme, COMMON_SELECTOR)
        light = common | declared_for(self.theme, ":root:not(.dark)")
        dark = common | declared_for(self.theme, ":root.dark")
        self.assertIn("--bg-color", light)
        self.assertIn("--bg-color", dark)
        for group in THEME_GROUPS:
            if len(declared_in(self.theme) & set(group)) > 0:
                self.assertEqual(set(), set(group) - light, "light mode")
                self.assertEqual(set(), set(group) - dark, "dark mode")

    # -----------------------------------------------------------------------

    def test_pairs_are_defined_in_the_two_modes(self):
        """A pair is a color, written in rgb."""
        for selector in PAIRS_SELECTORS:
            self.assertEqual(set(), set(THEME_PAIRS) - declared_for(self.theme, selector))
            for name in THEME_PAIRS:
                self.assertEqual(1, len(self._pair_colors(selector, name)), name)
        self.assertNotIn("#", self.theme)

    # -----------------------------------------------------------------------

    def test_pairs_are_read_by_the_theme_only(self):
        """The reader can choose another theme, in which the pairs do not exist."""
        folder = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        for name in sorted(os.listdir(os.path.join(folder, swapp_settings.css))):
            if name.endswith(".css") and name != "main_swapp_theme.css":
                rules = read_sheet(swapp_settings.css + name)
                self.assertEqual(set(), read_by(rules) & set(THEME_PAIRS), name)

    # -----------------------------------------------------------------------

    def test_texts_are_readable(self):
        """The texts and the links are read on the page, on the frame and on a card."""
        for selector in PAIRS_SELECTORS:
            for text in ("--fg-color-1", "--fg-color-2", "--fg-color-4", "--link-color-1"):
                for background in ("--bg-color-1", "--bg-color-2", "--bg-color-4"):
                    self._assert_contrast(selector, text, background, 4.5)
            self._assert_contrast(selector, "--fg-color-3", "--bg-color-3", 4.5)
            # The item of the current page in the menu
            self._assert_contrast(selector, "--bg-color-1", "--link-color-1", 4.5)

    # -----------------------------------------------------------------------

    def test_selected_buttons_are_readable(self):
        """The text of a button is read when it is selected or under the pointer."""
        self._assert_contrast(":root", "--fg-color-3", "--fg-color-2", 4.5)
        self.assertEqual("var(--link-color-1)", value_of(self.theme, ":root.dark", "--buttons-bg-color-hover"))
        self._assert_contrast(":root.dark", "--fg-color-3", "--link-color-1", 4.5)

    # -----------------------------------------------------------------------

    def test_legends_are_readable(self):
        """The legend of a fieldset is the text of the frame on its background."""
        legend = ":root:not(.dark) fieldset legend, :root.dark fieldset legend"
        self.assertEqual("var(--fg-color-2)", value_of(self.theme, legend, "--progress-fg-color"))
        self.assertEqual("var(--bg-color-2)", value_of(self.theme, COMMON_SELECTOR, "--progress-bg-color"))
        for selector in PAIRS_SELECTORS:
            self._assert_contrast(selector, "--fg-color-2", "--bg-color-2", 7.)

    # -----------------------------------------------------------------------

    def test_states_are_readable(self):
        """The colors of a state which the theme gives are read on the page and on a card."""
        given = {
            ":root": ("--info-color", "--warning-color", "--success-color"),
            ":root.dark": ("--error-color",)
        }
        for selector in PAIRS_SELECTORS:
            for name in given[selector]:
                color = colors_in(value_of(self.theme, GRADIENTS_SELECTORS[selector], name))
                self.assertEqual(1, len(color), name)
                for background in ("--bg-color-1", "--bg-color-4"):
                    for behind in self._seen_backgrounds(selector, background):
                        self.assertGreaterEqual(contrast_ratio(color[0], behind), 4.5, (selector, name, behind))

    # -----------------------------------------------------------------------

    def test_borders_are_seen(self):
        """The borders and the outline are seen on the page, on the frame and on a card."""
        for selector in PAIRS_SELECTORS:
            for line in ("--border-color-1", "--link-color-1"):
                for background in ("--bg-color-1", "--bg-color-2", "--bg-color-4"):
                    self._assert_contrast(selector, line, background, 3.)

    # -----------------------------------------------------------------------

    def test_current_page_in_the_menu(self):
        """The item of the current page has its background and its text."""
        found = False
        for selector, body in re.findall(r"([^{}]+){([^{}]*)}", self.main):
            if "--nav-item-bg-color-current)" in body:
                found = True
                self.assertIn("color: var(--nav-item-fg-color-current)", body)
        self.assertTrue(found)

    # -----------------------------------------------------------------------

    def _pair_colors(self, selector, name):
        """Return the colors a mode gives to a variable of the pairs."""
        return colors_in(value_of(self.theme, selector, name))

    # -----------------------------------------------------------------------

    def _assert_contrast(self, selector, name1, name2, expected):
        """Verify the contrast of two colors of the pairs, in a mode."""
        color = self._pair_colors(selector, name1)[0]
        for behind in self._seen_backgrounds(selector, name2):
            self.assertGreaterEqual(contrast_ratio(color, behind), expected, (selector, name1, name2, behind))

    # -----------------------------------------------------------------------

    def _seen_backgrounds(self, selector, name):
        """Return the colors which are seen where a background of the pairs is.

        A translucent background is seen over the gradients of the page, of
        the panel of the applications and of the one of the links.

        """
        background = self._pair_colors(selector, name)[0]
        opacity = opacity_of(value_of(self.theme, selector, name))
        seen = [background]
        if opacity < 1.:
            for variable in ("--body-bg-color", "--apps-panel-bg-image", "--links-panel-bg-image"):
                gradient = colors_in(value_of(self.theme, GRADIENTS_SELECTORS[selector], variable))
                self.assertGreater(len(gradient), 0, variable)
                seen.extend([blended(background, opacity, behind) for behind in gradient])
        return seen

# ---------------------------------------------------------------------------


if __name__ == "__main__":
    unittest.main()
