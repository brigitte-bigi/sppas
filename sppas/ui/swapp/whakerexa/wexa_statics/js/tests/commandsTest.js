/**
 * :filename: tests.js.commandsTest.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: Test file of the way to the commands of the slides.
 *
 *  -------------------------------------------------------------------------
 *
 *  This file is part of Whakerexa: https://github.com/brigitte-bigi/Whakerexa
 *
 *  Copyright (C) 2026 Brigitte Bigi, CNRS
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

let commands_tests = new UnitTest();

// A presentation listens to the whole document: the tests share only one.
let commands_built = null;


/**
 * Give a presentation of two slides, with its button and its two bars closed.
 *
 * @returns {Object} The elements of the presentation.
 *
 */
function commands_page() {
    if (commands_built !== null) {
        return commands_built;
    }

    const place = (tag, id) => {
        const element = document.createElement(tag);
        element.id = id;
        document.body.appendChild(element);
        return element;
    };

    const page = {
        menu: place('button', 'btn-menu'),
        modes: place('nav', 'accessibility-controls'),
        controls: place('nav', 'nav-content'),
        slides: [place('section', 'commands-slide-1'), place('section', 'commands-slide-2')]
    };
    page.help = document.createElement('button');
    page.help.id = 'btn-help';
    page.controls.appendChild(page.help);
    page.modes.style.display = 'none';
    page.controls.style.display = 'none';

    new SlidesAssembler({
        slides: page.slides,
        controls: page.controls,
        accessibility: page.modes,
        menuButton: page.menu
    });

    page.dialog = document.getElementById('slides-help-dialog');
    commands_built = page;
    return page;
}


/**
 * Say which bars are shown, and what the button says.
 *
 * @param {Object} page - What commands_page() gives.
 * @returns {Array} The bar of the modes, the bar at the bottom, the button.
 *
 */
function commands_state(page) {
    return [
        page.modes.style.display !== 'none',
        page.controls.style.display !== 'none',
        page.menu.getAttribute('aria-expanded')
    ];
}


/**
 * Ask for a bar as its letter does.
 *
 * @param {string} name - 'accessibility' or 'controls'.
 * @returns {void}
 *
 */
function commands_letter(name) {
    document.dispatchEvent(new CustomEvent('slides:visibility', {detail: {name: name, action: 'toggle'}}));
}


// -----------------------------------------------------------------------
// A finger put on a button belongs to it, and is the start of no swipe. No
// presentation is built yet: a swipe would move its slides.
// -----------------------------------------------------------------------

commands_tests.add_test(() => {
    const button = document.createElement('button');
    const slide = document.createElement('section');
    document.body.appendChild(button);
    document.body.appendChild(slide);
    const touch = new TouchController();
    const asked = [];
    const listener = event => asked.push(event.detail.action);
    const finger = (type, target, x) => {
        const event = new CustomEvent(type, {bubbles: true, cancelable: true});
        event.changedTouches = [{pageX: x}];
        target.dispatchEvent(event);
        return event.defaultPrevented;
    };
    document.addEventListener('slides:navigate', listener);
    touch.init();

    UnitTest.assert_values_equals(false, finger('touchstart', button, 500), "commands_finger_on_the_button_test");
    finger('touchmove', button, 100);
    UnitTest.assert_object_equals([], asked, "commands_finger_no_swipe_test");

    UnitTest.assert_values_equals(true, finger('touchstart', slide, 500), "commands_finger_on_a_slide_test");
    finger('touchmove', slide, 100);
    UnitTest.assert_object_equals(['next'], asked, "commands_finger_swipe_test");

    touch.destroy();
    document.removeEventListener('slides:navigate', listener);
    button.remove();
    slide.remove();
});


// -----------------------------------------------------------------------
// The button opens the two bars, and closes them.
// -----------------------------------------------------------------------

commands_tests.add_test(() => {
    const page = commands_page();

    page.menu.click();
    UnitTest.assert_object_equals([true, true, 'true'], commands_state(page), "commands_open_test");

    page.menu.click();
    UnitTest.assert_object_equals([false, false, 'false'], commands_state(page), "commands_close_test");
});


// -----------------------------------------------------------------------
// A letter opens one bar: the button says it, and closes what is open.
// -----------------------------------------------------------------------

commands_tests.add_test(() => {
    for (const name of ['accessibility', 'controls']) {
        const page = commands_page();
        const modes = name === 'accessibility';

        commands_letter(name);
        UnitTest.assert_object_equals([modes, modes === false, 'true'], commands_state(page),
            "commands_one_bar_" + name + "_test");

        page.menu.click();
        UnitTest.assert_object_equals([false, false, 'false'], commands_state(page),
            "commands_one_bar_closed_" + name + "_test");

        commands_letter(name);
        commands_letter(name);
        UnitTest.assert_object_equals([false, false, 'false'], commands_state(page),
            "commands_letter_twice_" + name + "_test");
    }
});


// -----------------------------------------------------------------------
// The list of the shortcuts says what is answered, letters or not.
// -----------------------------------------------------------------------

commands_tests.add_test(() => {
    const page = commands_page();
    const asked = [];
    const listener = () => asked.push('help');
    document.addEventListener('slides:help', listener);

    const said = () => {
        const dialog = new HelpDialog();
        const rows = [];
        dialog._table = document.createElement('table');
        dialog._fillTable();
        for (const row of dialog._table.children) {
            rows.push(row.children[0].textContent);
        }
        return rows;
    };

    UnitTest.assert_values_equals(14, said().length, "commands_help_with_letters_test");

    document.documentElement.classList.add('letterless');
    UnitTest.assert_object_equals(['→ / ↓ / PgDn', '← / ↑ / PgUp', 'Home', 'End', 'Esc'], said(),
        "commands_help_without_letters_test");

    // The dialog of the page is written again when it opens.
    page.help.click();
    UnitTest.assert_values_equals(true, page.dialog.open, "commands_help_opened_test");
    const table = page.dialog.children[0].children[1];
    UnitTest.assert_values_equals(5, table.children.length, "commands_help_opened_without_letters_test");
    UnitTest.assert_object_equals(['help'], asked, "commands_help_button_test");

    page.help.click();
    UnitTest.assert_values_equals(false, page.dialog.open, "commands_help_closed_test");

    document.documentElement.classList.remove('letterless');
    document.removeEventListener('slides:help', listener);
});


// -----------------------------------------------------------------------
// The pointer: said when it moves, and until the delay after the last move.
// -----------------------------------------------------------------------

commands_tests.add_test(async () => {
    const wait = delay => new Promise(resolve => setTimeout(resolve, delay));
    const button = document.createElement('button');
    const held = SlidesPointerController.DELAY;
    SlidesPointerController.DELAY = 200;

    const pointer = new SlidesPointerController(button);
    pointer.init();
    UnitTest.assert_values_equals(false, button.classList.contains('pointer-moves'), "commands_pointer_still_test");

    document.dispatchEvent(new CustomEvent('pointermove'));
    UnitTest.assert_values_equals(true, button.classList.contains('pointer-moves'), "commands_pointer_moves_test");

    await wait(120);
    document.dispatchEvent(new CustomEvent('pointermove'));
    await wait(120);
    UnitTest.assert_values_equals(true, button.classList.contains('pointer-moves'),
        "commands_pointer_moves_again_test");

    await wait(200);
    UnitTest.assert_values_equals(false, button.classList.contains('pointer-moves'), "commands_pointer_stops_test");

    pointer.destroy();
    document.dispatchEvent(new CustomEvent('pointermove'));
    UnitTest.assert_values_equals(false, button.classList.contains('pointer-moves'),
        "commands_pointer_destroyed_test");

    SlidesPointerController.DELAY = held;
});


// -----------------------------------------------------------------------
// The slide which is left gives the focus up, and the shown one keeps it.
// -----------------------------------------------------------------------

commands_tests.add_test(() => {
    const page = commands_page();
    const button = document.createElement('button');
    page.slides[0].appendChild(button);
    const focus = new SlidesFocusController();

    button.focus();
    focus.updateFocus(page.slides, 1);
    UnitTest.assert_values_equals(true, document.activeElement === button, "commands_focus_kept_test");

    focus.updateFocus(page.slides, 2);
    UnitTest.assert_values_equals(false, document.activeElement === button, "commands_focus_given_up_test");

    // The focus on a command is not in a slide: it stays there.
    page.menu.focus();
    focus.updateFocus(page.slides, 1);
    UnitTest.assert_values_equals(true, document.activeElement === page.menu, "commands_focus_on_the_button_test");
});


// -----------------------------------------------------------------------
// The presentation leaves the page of the tests.
// -----------------------------------------------------------------------

commands_tests.add_test(() => {
    const page = commands_page();
    [page.menu, page.modes, page.controls, page.dialog, ...page.slides].forEach(element => element.remove());
    UnitTest.assert_values_equals(null, document.getElementById('btn-menu'), "commands_page_is_left_test");
});


commands_tests.launch_unit_test();
