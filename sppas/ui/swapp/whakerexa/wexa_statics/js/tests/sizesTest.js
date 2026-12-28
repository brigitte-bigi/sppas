/**
:filename: tests.js.sizesTest.js
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test file of the sizes which follow the text.

.. _This file is part of Whakerexa: https://github.com/brigitte-bigi/Whakerexa ,
.. on 2026-12-27.
    -------------------------------------------------------------------------

    Copyright (C) 2026 Brigitte Bigi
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

*/

// instantiate unit tests class
let sizes_tests = new UnitTest();


/**
 * What holds a text, or is drawn beside it: the sheet, the selector as it is
 * written, and the property whose size follows the size of the text.
 */
const SIZES_OF_TEXT = [
    ['wexa.css', ':is(nav.nav-wexa, aside.appmenu nav)', 'min-height'],
    ['wexa.css', 'input[name=search]', 'background-size'],
    ['wexa.css', 'input:not([type=checkbox],[type=radio],[type=range])', 'height'],
    ['layout.css', '.card .card-header', 'min-height'],
    ['layout.css', '.card .card-header', 'max-height'],
    ['layout.css', '.card .card-footer', 'min-height'],
    ['layout.css', '.card .card-footer', 'max-height'],
    ['dialog.css', 'dialog[role=alertdialog]', 'min-width'],
    ['dialog.css', 'dialog[role=alertdialog] > div', 'flex'],
    ['extras/keypiano.css', '.wexa-key-piano-control svg', 'height'],
    ['extras/keypiano.css', '.wexa-key-piano-control svg', 'width'],
    ['extras/sortatable.css', '.sortatable', 'min-height'],
    ['extras/sortatable.css', '.sortatable::after', 'width'],
    ['extras/sortatable.css', '.sortatable::after', 'height'],
    ['extras/sortatable.css', '.sortatable:not(.sort-asc):not(.sort-desc)::after', 'width'],
    ['extras/sortatable.css', '.sortatable:not(.sort-asc):not(.sort-desc)::after', 'border-top'],
    ['extras/sortatable.css', '.sort-asc::after', 'border-width'],
    ['extras/sortatable.css', '.sort-desc::after', 'border-width']
];


/**
 * Give the values a sheet declares for a property of a selector.
 *
 * The text of the sheet is read, and not what a browser computes: a computed
 * size is in pixels, and no longer says what it was written with.
 *
 * @param text {String} The content of the stylesheet.
 * @param selector {String} The end of the list of selectors of the rule.
 * @param property {String} The name of the property.
 * @returns {String[]} The declared values, in the order they are written.
 */
function sizes_declared(text, selector, property) {
    const values = [];
    const rules = text.replace(/\/\*[\s\S]*?\*\//g, '').matchAll(/([^{};]+)\{([^{}]*)\}/g);

    for (const rule of rules) {
        const written = rule[1].trim();
        const last = written.split('\n').pop().trim();
        if (written !== selector && last !== selector) {
            continue;
        }

        for (const declaration of rule[2].split(';')) {
            const colon = declaration.indexOf(':');
            if (declaration.slice(0, colon).trim() === property) {
                values.push(declaration.slice(colon + 1).trim());
            }
        }
    }

    return values;
}


// -----------------------------------------------------------------------
// The mode "contrast" enlarges the text with --font-size, which a size in
// rem ignores: what holds a text is measured with --font-size.
// -----------------------------------------------------------------------

sizes_tests.add_test(async () => {
    for (const [sheet, selector, property] of SIZES_OF_TEXT) {
        const response = await fetch('../../css/' + sheet, { cache: 'no-store' });
        const values = sizes_declared(await response.text(), selector, property);
        const following = values.filter(value => value.includes('var(--font-size)') === true
            && /\drem\b/.test(value) === false);

        const name = (sheet + '_' + selector + '_' + property).replace(/[^a-z]+/g, '_');
        UnitTest.assert_values_equals(true, values.length > 0, 'sizes_declared_' + name + '_test');
        UnitTest.assert_values_equals(values.length, following.length, 'sizes_follow_' + name + '_test');
    }
});


// -----------------------------------------------------------------------
// The classes of width all declare the same property: an element has the
// proportion its class says, and not a minimum its content goes beyond.
// -----------------------------------------------------------------------

sizes_tests.add_test(async () => {
    const response = await fetch('../../css/layout.css', { cache: 'no-store' });
    const text = await response.text();

    for (const size of ['10', '20', '30', '40', '50', '60', '70', '80', '90', '95', 'full']) {
        const selector = '.width_' + size;
        UnitTest.assert_values_equals(1, sizes_declared(text, selector, 'width').length,
            'sizes_width_' + size + '_test');
        UnitTest.assert_values_equals(0, sizes_declared(text, selector, 'min-width').length,
            'sizes_width_' + size + '_no_minimum_test');
    }
});

// -----------------------------------------------------------------------
// The items of a flex-panel stay on one line: the ones of a wrap-panel are
// those which go to the next line.
// -----------------------------------------------------------------------

sizes_tests.add_test(async () => {
    const response = await fetch('../../css/layout.css', { cache: 'no-store' });
    const text = await response.text();

    UnitTest.assert_values_equals(0, sizes_declared(text, '.flex-panel', 'flex-wrap').length,
        'sizes_flex_panel_is_one_line_test');
    UnitTest.assert_values_equals('wrap', sizes_declared(text, '.wrap-panel', 'flex-wrap').join(),
        'sizes_wrap_panel_wraps_test');
});

// -----------------------------------------------------------------------
// WCAG 2.4.11: a fixed bar does not hide what has the focus. The page keeps
// the height of the bar, and the scroll stops before it.
// -----------------------------------------------------------------------

sizes_tests.add_test(async () => {
    const response = await fetch('../../css/menu.css', { cache: 'no-store' });
    const text = await response.text();

    for (const side of ['top', 'bottom']) {
        const bar = ':has(nav.nav-wexa.' + side + ')';

        UnitTest.assert_values_equals('var(--nav-height)',
            sizes_declared(text, 'body' + bar, 'padding-' + side).join(),
            'sizes_room_of_the_bar_' + side + '_test');
        UnitTest.assert_values_equals('calc(var(--nav-height) + 2 * var(--outline-size))',
            sizes_declared(text, ':root' + bar, 'scroll-padding-' + side).join(),
            'sizes_scroll_stops_before_the_bar_' + side + '_test');
    }
});

// -----------------------------------------------------------------------
// WCAG 2.5.8: what is clicked is at least 24 pixels, in all the modes.
// -----------------------------------------------------------------------

/** The sheet, the selector as it is written, and the property. */
const SIZES_OF_TARGETS = [
    ['wexa.css', 'summary', 'min-height'],
    ['wexa.css', 'select', 'min-height'],
    ['wexa.css', 'input:not([type=checkbox],[type=radio],[type=range])', 'height'],
    ['wexa.css', '.menuitem', 'min-height'],
    ['wexa.css', '.menuitem', 'min-width'],
    ['wexa.css', '[type=checkbox]~label, [type=radio]~label', 'min-height'],
    ['wexa.css', ':where(.contrast) input[type=range]', 'height'],
    ['wexa.css', 'input[type=range]::-webkit-slider-thumb', 'width'],
    ['wexa.css', 'input[type=range]::-webkit-slider-thumb', 'height'],
    ['wexa.css', 'input[type=range]::-moz-range-thumb', 'width'],
    ['wexa.css', 'input[type=range]::-moz-range-thumb', 'height'],
    ['menu.css', ':root', '--nav-item-min-height'],
    ['menu.css', ':root', '--nav-item-height'],
    ['menu.css', ':root', '--nav-item-max-height'],
    ['menu.css', ':root', '--menu-button-size'],
    ['toggleselect.css', '.toggleselect-action', 'height'],
    ['button.css', ':root', '--switch-height'],
    ['button.css', ':root', '--text-reveal-width'],
    ['button.css', ':root', '--text-reveal-height'],
    ['button.css', ':root', '--icon-button-size'],
    ['extras/sortatable.css', '.sortatable', 'min-height'],
    ['extras/keypiano.css', '.wexa-key-piano-key', 'min-height'],
    ['extras/keypiano.css', '.wexa-key-piano-key', 'min-width'],
    ['extras/slides.css', ':root', '--slides-button-size'],
    ['themes/wexa_theme_aurora.css', 'label.switch', '--switch-height'],
    ['themes/wexa_theme_desert.css', 'label.switch', '--switch-height']
];

/** What is drawn in a label: the label is the target, not the box alone. */
const SIZES_OF_BOXES = [
    ['wexa.css', '[type=checkbox], [type=radio]', 'width'],
    ['wexa.css', '[type=checkbox], [type=radio]', 'height'],
    ['toggleselect.css', 'li.check-item svg', 'width'],
    ['toggleselect.css', 'li.check-item svg', 'height']
];

// The minimum is 24 pixels, and 44 pixels in contrast mode: WCAG 2.5.5.

sizes_tests.add_test(async () => {
    const response = await fetch('../../css/wexa.css', { cache: 'no-store' });
    const text = await response.text();

    UnitTest.assert_values_equals('24px',
        sizes_declared(text, ':root:not(.contrast)', '--target-min-size').join(''),
        'sizes_target_minimum_test');
    UnitTest.assert_values_equals('44px',
        sizes_declared(text, '.contrast', '--target-min-size').join(''),
        'sizes_target_minimum_in_contrast_test');
});

sizes_tests.add_test(async () => {
    const minimum = 'var(--target-min-size)';

    for (const [sheet, selector, property] of SIZES_OF_TARGETS) {
        const response = await fetch('../../css/' + sheet, { cache: 'no-store' });
        const value = sizes_declared(await response.text(), selector, property).join('');

        const name = (sheet + '_' + selector + '_' + property).replace(/[^a-z]+/g, '_');
        UnitTest.assert_values_equals(true, value === minimum || value.startsWith('max(' + minimum + ', '),
            'sizes_target_' + name + '_test');
    }
});

sizes_tests.add_test(async () => {
    for (const [sheet, selector, property] of SIZES_OF_BOXES) {
        const response = await fetch('../../css/' + sheet, { cache: 'no-store' });
        const value = sizes_declared(await response.text(), selector, property).join('');

        const name = (sheet + '_' + selector + '_' + property).replace(/[^a-z]+/g, '_');
        UnitTest.assert_values_equals(true, value.startsWith('max(24px, '),
            'sizes_target_' + name + '_test');
    }
});

// A page of the documentation which gives a size to its menu keeps the minimum.

sizes_tests.add_test(async () => {
    const pages = {
        'index.html': 4,
        'docs/menu-side.html': 1,
        'docs/menu-bottom.html': 6
    };

    for (const [page, expected] of Object.entries(pages)) {
        const response = await fetch('../../../' + page, { cache: 'no-store' });
        const text = await response.text();
        const declared = text.match(/--nav-(min-width|item-(min-|max-)?height): *[^;]+;/g);
        const kept = declared.filter(value => value.includes('var(--target-min-size)'));

        const name = page.replace(/[^a-z]+/g, '_');
        UnitTest.assert_values_equals(expected, declared.length, 'sizes_menu_' + name + '_declared_test');
        UnitTest.assert_values_equals(expected, kept.length, 'sizes_menu_' + name + '_minimum_test');
    }
});

// What a message dialog holds has a maximum height: without it, what is taller
// than the box is cut instead of scrolling.

sizes_tests.add_test(async () => {
    const response = await fetch('../../css/dialog.css', { cache: 'no-store' });
    const text = await response.text();
    const held = 'dialog[role=alertdialog] > div';

    UnitTest.assert_values_equals('hidden auto',
        sizes_declared(text, 'dialog[role=alertdialog]', 'overflow').join(''), 'sizes_dialog_scrolls_test');
    UnitTest.assert_values_equals('auto',
        sizes_declared(text, held, 'overflow-y').join(''), 'sizes_dialog_content_scrolls_test');
    UnitTest.assert_values_equals(true,
        sizes_declared(text, held, 'max-height').join('').startsWith('calc(80vh - '),
        'sizes_dialog_content_maximum_test');
});

// The help of the slides has the size of a page, which is read on the root: the
// body changes --font-size for the slides.

sizes_tests.add_test(async () => {
    const response = await fetch('../../css/extras/slides.css', { cache: 'no-store' });
    const text = await response.text();

    UnitTest.assert_values_equals('var(--font-size)',
        sizes_declared(text, ':root', '--slides-page-font-size').join(''), 'sizes_slides_page_test');
    for (const property of ['--font-size', 'font-size']) {
        UnitTest.assert_values_equals('var(--slides-page-font-size)',
            sizes_declared(text, '#slides-help-dialog', property).join(''),
            'sizes_slides_help_' + property.replace(/[^a-z]+/g, '_') + '_test');
    }
    UnitTest.assert_values_equals('min(calc(40 * var(--font-size)), 90vw)',
        sizes_declared(text, '#slides-help-dialog', 'min-width').join(''), 'sizes_slides_help_width_test');
});

// The thumb of a range is larger under the pointer than it is without it.

sizes_tests.add_test(async () => {
    const response = await fetch('../../css/wexa.css', { cache: 'no-store' });
    const text = await response.text();

    for (const thumb of ['::-webkit-slider-thumb', '::-moz-range-thumb']) {
        const under = ':where(:root:not(.motionless)) input[type=range]' + thumb + ':hover';
        UnitTest.assert_values_equals('max(calc(1.25 * var(--target-min-size)), calc(1.5 * var(--font-size)))',
            sizes_declared(text, under, 'height').join(''),
            'sizes_target_under_the_pointer' + thumb.replace(/[^a-z]+/g, '_') + '_test');
    }
});


// launch all unit tests added
sizes_tests.launch_unit_test();
