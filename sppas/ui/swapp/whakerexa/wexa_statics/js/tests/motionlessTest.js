/**
 * :filename: tests.js.motionlessTest.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: Test file of the motionless mode: its manager and its button.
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

let motionless_tests = new UnitTest();


/**
 * Give a manager which keeps the events instead of sending them.
 *
 * @param {Array} sent - Where the events are kept.
 * @returns {AccessibilityManager}
 *
 */
function a_motionless_manager(sent) {
    const manager = new AccessibilityManager();
    manager.postEvents = async (events) => { sent.push(events); };
    return manager;
}


/**
 * Tell if the root element has the class of the mode.
 *
 * @returns {boolean}
 *
 */
function is_motionless() {
    return document.documentElement.classList.contains('motionless');
}


// -----------------------------------------------------------------------
// The mode is off by default.
// -----------------------------------------------------------------------

motionless_tests.add_test(() => {
    const manager = a_motionless_manager([]);

    UnitTest.assert_values_equals("", manager.activatedMotionlessMode, "motionless_default_test");
    UnitTest.assert_values_equals(false, is_motionless(), "motionless_default_class_test");
});


// -----------------------------------------------------------------------
// The button of the bar switches the mode on, then off.
// -----------------------------------------------------------------------

motionless_tests.add_test(async () => {
    const sent = [];
    const manager = a_motionless_manager(sent);
    const held = window.Wexa;
    window.Wexa = {accessibility: manager};

    const bar = new AccessibilityNav({theme: false, contrast: false, dark: false, motionless: true});
    const nav = await bar.build();
    document.body.appendChild(nav);
    const button = document.getElementById('btn-motionless');
    UnitTest.assert_values_equals('Reduce motion', button.getAttribute('aria-label'), "motionless_label_test");

    button.click();
    UnitTest.assert_values_equals('motionless', manager.activatedMotionlessMode, "motionless_on_test");
    UnitTest.assert_values_equals(true, is_motionless(), "motionless_on_class_test");
    UnitTest.assert_values_equals('true', button.getAttribute('aria-pressed'), "motionless_on_pressed_test");
    UnitTest.assert_object_equals([{accessibility_motionless: 'motionless'}], sent, "motionless_on_event_test");
    UnitTest.assert_values_equals('motionless',
        new URL(window.location.href).searchParams.get('wexa_motionless'), "motionless_on_url_test");
    UnitTest.assert_values_equals('motionless',
        new URL(manager.setUrlWithParameters('other.html')).searchParams.get('wexa_motionless'), "motionless_link_test");

    button.click();
    UnitTest.assert_values_equals("", manager.activatedMotionlessMode, "motionless_off_test");
    UnitTest.assert_values_equals(false, is_motionless(), "motionless_off_class_test");
    UnitTest.assert_values_equals('false', button.getAttribute('aria-pressed'), "motionless_off_pressed_test");
    UnitTest.assert_values_equals(null,
        new URL(window.location.href).searchParams.get('wexa_motionless'), "motionless_off_url_test");

    nav.remove();
    window.Wexa = held;
});


// -----------------------------------------------------------------------
// The contrast mode does not switch the motionless one.
// -----------------------------------------------------------------------

motionless_tests.add_test(async () => {
    const manager = a_motionless_manager([]);

    await manager.switchContrastScheme();
    UnitTest.assert_values_equals(false, is_motionless(), "contrast_without_motionless_test");

    await manager.switchMotionlessScheme();
    await manager.switchContrastScheme();
    UnitTest.assert_values_equals(true, is_motionless(), "motionless_without_contrast_test");

    await manager.switchMotionlessScheme();
});


// -----------------------------------------------------------------------
// The mode is on when the address of the opened page says it.
// -----------------------------------------------------------------------

motionless_tests.add_test(async () => {
    const address = window.location.href;
    const opened = new URL(address);
    opened.searchParams.set('wexa_motionless', 'motionless');
    history.replaceState(null, '', opened.href);

    const bar = new AccessibilityNav({theme: false, motionless: true});
    const nav = await bar.build();
    document.body.appendChild(nav);
    const manager = a_motionless_manager([]);
    UnitTest.assert_values_equals('motionless', manager.activatedMotionlessMode, "motionless_opened_test");
    UnitTest.assert_values_equals(true, is_motionless(), "motionless_opened_class_test");
    UnitTest.assert_values_equals('true',
        document.getElementById('btn-motionless').getAttribute('aria-pressed'), "motionless_opened_pressed_test");
    nav.remove();

    document.documentElement.classList.remove('motionless');
    history.replaceState(null, '', address);
});


// -----------------------------------------------------------------------
// The buttons of the bar are always in the same order.
// -----------------------------------------------------------------------

motionless_tests.add_test(async () => {
    const nav = await new AccessibilityNav({enhanced: true, motionless: true}).build();
    const names = Array.from(nav.children).map(button => button.id);

    UnitTest.assert_object_equals(
        ['btn-css-theme', 'btn-dark', 'btn-enhanced', 'btn-motionless', 'btn-contrast'], names, "bar_order_test");
});


motionless_tests.launch_unit_test();
