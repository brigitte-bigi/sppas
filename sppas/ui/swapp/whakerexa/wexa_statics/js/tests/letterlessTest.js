/**
 * :filename: tests.js.letterlessTest.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: Test file of the letterless mode: its manager and its button.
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

let letterless_tests = new UnitTest();


/**
 * Give a manager which keeps the events instead of sending them.
 *
 * @param {Array} sent - Where the events are kept.
 * @returns {AccessibilityManager}
 *
 */
function a_letterless_manager(sent) {
    const manager = new AccessibilityManager();
    manager.postEvents = async (events) => { sent.push(events); };
    return manager;
}


/**
 * Press each key once, and give the ones which were answered.
 *
 * @param {string[]} keys - The keys, as KeyboardEvent.key writes them.
 * @returns {string[]} The answered keys, in the order they were pressed.
 *
 */
function letterless_answered(keys) {
    const keyboard = new KeyboardController();
    const answered = [];

    keyboard.register({keys: keys, action: event => answered.push(event.key)});
    keyboard.init();
    keys.forEach(key => {
        document.body.dispatchEvent(new KeyboardEvent('keydown', {key: key, bubbles: true, cancelable: true}));
    });
    keyboard.destroy();

    return answered;
}


const LETTERLESS_CHARACTERS = ['f', 'F', '?', '1'];
const LETTERLESS_OTHERS = ['ArrowRight', 'ArrowLeft', 'ArrowUp', 'ArrowDown',
    'Home', 'End', 'PageUp', 'PageDown', 'Escape'];


// -----------------------------------------------------------------------
// The mode is off by default: every key is answered.
// -----------------------------------------------------------------------

letterless_tests.add_test(() => {
    const manager = a_letterless_manager([]);
    const keys = LETTERLESS_CHARACTERS.concat(LETTERLESS_OTHERS);

    UnitTest.assert_values_equals("", manager.activatedLetterlessMode, "letterless_default_test");
    UnitTest.assert_object_equals(keys, letterless_answered(keys), "letterless_default_keys_test");
});


// -----------------------------------------------------------------------
// The button of the bar turns the letters off, then on. The other keys are
// always answered.
// -----------------------------------------------------------------------

letterless_tests.add_test(async () => {
    const sent = [];
    const manager = a_letterless_manager(sent);
    const keys = LETTERLESS_CHARACTERS.concat(LETTERLESS_OTHERS);
    const held = window.Wexa;
    window.Wexa = {accessibility: manager};

    const bar = new AccessibilityNav({theme: false, contrast: false, dark: false, letterless: true});
    const nav = await bar.build();
    document.body.appendChild(nav);
    const button = document.getElementById('btn-letterless');

    button.click();
    UnitTest.assert_values_equals('letterless', manager.activatedLetterlessMode, "letterless_on_test");
    UnitTest.assert_object_equals(LETTERLESS_OTHERS, letterless_answered(keys), "letterless_on_keys_test");
    UnitTest.assert_values_equals('true', button.getAttribute('aria-pressed'), "letterless_on_pressed_test");
    UnitTest.assert_object_equals([{accessibility_letterless: 'letterless'}], sent, "letterless_on_event_test");
    UnitTest.assert_values_equals('letterless',
        new URL(window.location.href).searchParams.get('wexa_letterless'), "letterless_on_url_test");
    UnitTest.assert_values_equals('letterless',
        new URL(manager.setUrlWithParameters('other.html')).searchParams.get('wexa_letterless'), "letterless_link_test");

    button.click();
    UnitTest.assert_values_equals("", manager.activatedLetterlessMode, "letterless_off_test");
    UnitTest.assert_object_equals(keys, letterless_answered(keys), "letterless_off_keys_test");
    UnitTest.assert_values_equals('false', button.getAttribute('aria-pressed'), "letterless_off_pressed_test");
    UnitTest.assert_values_equals(null,
        new URL(window.location.href).searchParams.get('wexa_letterless'), "letterless_off_url_test");

    nav.remove();
    window.Wexa = held;
});


// -----------------------------------------------------------------------
// The button is the last one of the bar, and only when it is asked for.
// -----------------------------------------------------------------------

letterless_tests.add_test(async () => {
    const nav = await new AccessibilityNav({enhanced: true, motionless: true, letterless: true}).build();
    UnitTest.assert_object_equals(
        ['btn-css-theme', 'btn-dark', 'btn-enhanced', 'btn-motionless', 'btn-contrast', 'btn-letterless'],
        Array.from(nav.children).map(button => button.id), "letterless_order_test");

    const other = await new AccessibilityNav().build();
    UnitTest.assert_object_equals(['btn-css-theme', 'btn-dark', 'btn-contrast'],
        Array.from(other.children).map(button => button.id), "letterless_not_asked_test");
});


letterless_tests.launch_unit_test();
