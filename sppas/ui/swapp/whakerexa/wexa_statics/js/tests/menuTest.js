/**
 * :filename: tests.js.menuTest.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: Test file of the submenus: the Escape key closes the open one.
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

let menu_tests = new UnitTest();


/**
 * Add to the page a menu with two submenus, and register them.
 *
 * @returns {HTMLElement} The nav which holds them.
 *
 */
function a_menu() {
    const nav = document.createElement('nav');
    nav.id = 'nav-test';

    ['first', 'second'].forEach(name => {
        const toggle = document.createElement('button');
        toggle.id = 'toggle-' + name;
        nav.appendChild(toggle);

        const aside = document.createElement('aside');
        aside.id = 'aside-' + name;
        aside.appendChild(document.createElement('button'));
        nav.appendChild(aside);
    });
    document.body.appendChild(nav);

    const manager = new MenuManager('nav-test');
    manager.registerSubmenu('aside-first', 'toggle-first');
    manager.registerSubmenu('aside-second', 'toggle-second');
    return nav;
}


/**
 * Press a key in the page.
 *
 * @param {string} key - The name of the key.
 * @returns {void}
 *
 */
function press(key) {
    document.dispatchEvent(new KeyboardEvent('keydown', {key: key}));
}


// -----------------------------------------------------------------------
// Escape closes the open submenu, and gives the focus back to its button.
// -----------------------------------------------------------------------

menu_tests.add_test(() => {
    const nav = a_menu();
    const toggle = document.getElementById('toggle-second');
    const aside = document.getElementById('aside-second');

    toggle.click();
    UnitTest.assert_values_equals(true, aside.classList.contains('open'), "submenu_open_test");
    UnitTest.assert_values_equals('true', toggle.getAttribute('aria-expanded'), "submenu_open_state_test");

    press('a');
    UnitTest.assert_values_equals(true, aside.classList.contains('open'), "submenu_other_key_test");

    press('Escape');
    UnitTest.assert_values_equals(false, aside.classList.contains('open'), "submenu_escape_test");
    UnitTest.assert_values_equals('false', toggle.getAttribute('aria-expanded'), "submenu_escape_state_test");
    UnitTest.assert_values_equals('toggle-second', document.activeElement.id, "submenu_escape_focus_test");

    nav.remove();
});


// -----------------------------------------------------------------------
// Escape does nothing if no submenu is open.
// -----------------------------------------------------------------------

menu_tests.add_test(() => {
    const nav = a_menu();
    const before = document.activeElement;

    press('Escape');
    UnitTest.assert_values_equals(true, before === document.activeElement, "escape_without_submenu_test");

    nav.remove();
});


// -----------------------------------------------------------------------
// A submenu closed during its transition does not take the focus.
// -----------------------------------------------------------------------

menu_tests.add_test(() => {
    const nav = a_menu();
    const aside = document.getElementById('aside-first');
    aside.getAnimations = () => [{transitionProperty: 'left'}];

    document.getElementById('toggle-first').click();
    press('Escape');
    const end = new Event('transitionend');
    end.propertyName = 'left';
    aside.dispatchEvent(end);
    UnitTest.assert_values_equals('toggle-first', document.activeElement.id, "submenu_closed_early_test");

    nav.remove();
});


// -----------------------------------------------------------------------
// A submenu which slides receives the focus at the end of its transition.
// -----------------------------------------------------------------------

menu_tests.add_test(() => {
    const nav = a_menu();
    const aside = document.getElementById('aside-first');
    const link = aside.children[0];
    aside.getAnimations = () => [{transitionProperty: 'left'}];

    document.getElementById('toggle-first').click();
    UnitTest.assert_values_equals(false, link === document.activeElement, "submenu_sliding_focus_test");

    const end = new Event('transitionend');
    end.propertyName = 'left';
    aside.dispatchEvent(end);
    UnitTest.assert_values_equals(true, link === document.activeElement, "submenu_in_place_focus_test");

    press('Escape');
    nav.remove();
});


// -----------------------------------------------------------------------
// A submenu which does not slide receives the focus as soon as it is open.
// -----------------------------------------------------------------------

menu_tests.add_test(() => {
    const nav = a_menu();
    const aside = document.getElementById('aside-first');
    const link = aside.children[0];
    aside.getAnimations = () => [{transitionProperty: 'opacity'}];

    document.getElementById('toggle-first').click();
    UnitTest.assert_values_equals(true, link === document.activeElement, "submenu_motionless_focus_test");

    press('Escape');
    nav.remove();
});


menu_tests.launch_unit_test();
