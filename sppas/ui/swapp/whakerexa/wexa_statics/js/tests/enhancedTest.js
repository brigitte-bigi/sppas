/**
 * :filename: tests.js.enhancedTest.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: Test file of the enhanced mode: its manager and its button.
 *
 *  -------------------------------------------------------------------------
 *
 *  This file is part of Whakerexa: https://github.com/brigitte-bigi/Whakerexa
 *
 *  Copyright (C) 2023-2026 Brigitte Bigi, CNRS
 *  Laboratoire Parole et Langage, Aix-en-Provence, France
 *
 *  This program is free software: you can redistribute it and/or modify
 *  it under the terms of the GNU Affero General Public License as published by
 *  the Free Software Foundation, either version 3 of the License, or
 *  (at your option) any later version.
 *
 *  This program is distributed in the hope that it will be useful,
 *  but WITHOUT ANY WARRANTY; without even the implied warranty of
 *  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *  GNU Affero General Public License for more details.
 *
 *  You should have received a copy of the GNU Affero General Public License
 *  along with this program.  If not, see <https://www.gnu.org/licenses/>.
 *
 *  This banner notice must not be removed.
 *
 *  -------------------------------------------------------------------------
 */


'use strict';

let enhanced_tests = new UnitTest();


/**
 * Give a manager which keeps the events instead of sending them.
 *
 * @param {Array} sent - Where the events are kept.
 * @returns {AccessibilityManager}
 *
 */
function a_manager(sent) {
    const manager = new AccessibilityManager();
    manager.postEvents = async (events) => { sent.push(events); };
    return manager;
}


/**
 * Give the classes of the root element.
 *
 * @returns {Array} The classes, in the order they are written.
 *
 */
function root_classes() {
    return Array.from(document.documentElement.classList);
}


// -----------------------------------------------------------------------
// The mode is off by default.
// -----------------------------------------------------------------------

enhanced_tests.add_test(() => {
    const manager = a_manager([]);

    UnitTest.assert_values_equals("", manager.activatedEnhancedMode, "enhanced_default_test");
    UnitTest.assert_array_not_contains('enhanced', root_classes(), "enhanced_default_class_test");
});


// -----------------------------------------------------------------------
// The button of the bar switches the mode on, then off.
// -----------------------------------------------------------------------

enhanced_tests.add_test(async () => {
    const sent = [];
    const manager = a_manager(sent);
    const held = window.Wexa;
    window.Wexa = {accessibility: manager};

    const bar = new AccessibilityNav({theme: false, contrast: false, enhanced: true, dark: false});
    const nav = await bar.build();
    document.body.appendChild(nav);
    const button = document.getElementById('btn-enhanced');

    button.click();
    UnitTest.assert_values_equals('enhanced', manager.activatedEnhancedMode, "enhanced_on_test");
    UnitTest.assert_array_contains('enhanced', root_classes(), "enhanced_on_class_test");
    UnitTest.assert_values_equals('true', button.getAttribute('aria-pressed'), "enhanced_on_pressed_test");
    UnitTest.assert_object_equals([{accessibility_enhanced: 'enhanced'}], sent, "enhanced_on_event_test");
    UnitTest.assert_values_equals('enhanced',
        new URL(window.location.href).searchParams.get('wexa_enhanced'), "enhanced_on_url_test");
    UnitTest.assert_values_equals('enhanced',
        new URL(manager.setUrlWithParameters('other.html')).searchParams.get('wexa_enhanced'), "enhanced_link_test");

    button.click();
    UnitTest.assert_values_equals("", manager.activatedEnhancedMode, "enhanced_off_test");
    UnitTest.assert_array_not_contains('enhanced', root_classes(), "enhanced_off_class_test");
    UnitTest.assert_values_equals('false', button.getAttribute('aria-pressed'), "enhanced_off_pressed_test");
    UnitTest.assert_values_equals(null,
        new URL(window.location.href).searchParams.get('wexa_enhanced'), "enhanced_off_url_test");

    nav.remove();
    window.Wexa = held;
});


// -----------------------------------------------------------------------
// The three modes are independent.
// -----------------------------------------------------------------------

enhanced_tests.add_test(async () => {
    const manager = a_manager([]);

    await manager.switchContrastScheme();
    UnitTest.assert_values_equals("", manager.activatedEnhancedMode, "contrast_without_enhanced_test");

    await manager.switchEnhancedScheme();
    await manager.switchContrastScheme();
    UnitTest.assert_array_contains('enhanced', root_classes(), "enhanced_without_contrast_test");
    UnitTest.assert_array_not_contains('contrast', root_classes(), "contrast_off_test");

    await manager.switchEnhancedScheme();
});


// -----------------------------------------------------------------------
// The bar has the button only if it is asked for.
// -----------------------------------------------------------------------

enhanced_tests.add_test(async () => {
    const nav = await new AccessibilityNav().build();
    const names = Array.from(nav.children).map(button => button.id);

    UnitTest.assert_object_equals(['btn-css-theme', 'btn-dark', 'btn-contrast'], names, "bar_by_default_test");
});


// -----------------------------------------------------------------------
// The buttons of the modes which are on when the page is opened are pressed.
// -----------------------------------------------------------------------

enhanced_tests.add_test(async () => {
    const address = window.location.href;
    const opened = new URL(address);
    opened.searchParams.set('wexa_enhanced', 'enhanced');
    opened.searchParams.set('wexa_contrast', 'contrast');
    history.replaceState(null, '', opened.href);

    const bar = new AccessibilityNav({theme: false, enhanced: true});
    const nav = await bar.build();
    document.body.appendChild(nav);
    const manager = a_manager([]);
    const states = () => ['btn-contrast', 'btn-enhanced', 'btn-dark']
        .map(id => document.getElementById(id).getAttribute('aria-pressed'));
    UnitTest.assert_object_equals(['true', 'true', 'false'], states(), "opened_pressed_test");
    nav.remove();

    // The bar is built after the modes are on.
    const held = window.Wexa;
    window.Wexa = {accessibility: manager};
    const late = await bar.build();
    document.body.appendChild(late);
    UnitTest.assert_object_equals(['true', 'true', 'false'], states(), "opened_pressed_late_test");
    late.remove();
    window.Wexa = held;

    document.documentElement.classList.remove('enhanced');
    document.documentElement.classList.remove('contrast');
    history.replaceState(null, '', address);
});


enhanced_tests.launch_unit_test();
