/**
 * :filename: statics.js.accessibility_nav.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: The bar that switches the theme, the contrast, the enhanced colors, the dark mode
 * and the motionless mode.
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

import { icons } from './customize/icons.js';

/**
 * What each button is called when the document says nothing.
 *
 * A document that knows better says so: the wording is proposed here, and
 * never imposed on the page that shows the bar.
 *
 * @type {Object}
 */
export const NAV_WORDING = {
    theme: { label: 'Next theme', title: 'Next theme' },
    contrast: { label: 'Switch contrast', title: 'Switch contrast' },
    enhanced: { label: 'Switch enhanced colors', title: 'Switch enhanced colors' },
    dark: { label: 'Switch dark', title: 'Switch dark' },
    motionless: { label: 'Reduce motion', title: 'Reduce motion' },
    letterless: { label: 'Turn off the letter shortcuts', title: 'Turn off the letter shortcuts' }
};

/**
 * The bar a document shows to whoever reads it, and what it switches.
 *
 * It holds three buttons and nothing else: the theme, the dark mode and
 * the contrast. A document says which of the three it offers — a document with
 * one theme has nothing to switch, and says so — and the bar is built with
 * those alone. Three others, for the enhanced colors, the motionless mode and
 * the letterless one, are added to a document which asks for them. The order
 * is always the same: theme, dark, enhanced, motionless, contrast, letterless.
 *
 * It belongs here and not to a presentation: what it commands is the
 * accessibility of a document, whatever the shape that document takes. A
 * presentation asks for it, a poster asks for it, a page asks for it.
 *
 * @example
 * const nav = new AccessibilityNav({ theme: true, contrast: true, dark: true });
 * document.body.appendChild(await nav.build());
 */
export class AccessibilityNav {

    /** @type {Object} */
    #shown;

    /**
     * @param {Object} [shown] - Which buttons the bar holds. Each one is on
     *                           unless it is said to be off, except enhanced,
     *                           motionless and letterless.
     * @param {boolean} [shown.theme] - The button that cycles the themes.
     * @param {boolean} [shown.contrast] - The one that switches the contrast.
     * @param {boolean} [shown.enhanced] - The one that switches the enhanced
     *                           colors. It is off unless it is said to be on.
     * @param {boolean} [shown.dark] - The one that switches light and dark.
     * @param {boolean} [shown.motionless] - The one that stops what moves.
     *                           It is off unless it is said to be on.
     * @param {boolean} [shown.letterless] - The one that turns off the shortcuts
     *                           made of one letter or one sign. It is off
     *                           unless it is said to be on.
     */
    constructor(shown = {}) {
        this.#shown = {
            theme: shown.theme !== false,
            contrast: shown.contrast !== false,
            enhanced: shown.enhanced === true,
            dark: shown.dark !== false,
            motionless: shown.motionless === true,
            letterless: shown.letterless === true
        };
    }

    // -----------------------------------------------------------------------

    /**
     * Build the bar.
     *
     * @param {Object} [options] - How the bar is written in the document.
     * @param {string} [options.id] - The identifier it carries.
     * @param {string} [options.className] - The classes it carries.
     * @param {string} [options.label] - What it is called for a screen reader.
     * @param {Object} [options.wording] - What each button is called: an entry
     *                 'theme', 'contrast', 'enhanced', 'dark', 'motionless' or 'letterless',
     *                 each one taking a label and a title. What is left out keeps NAV_WORDING.
     * @returns {Promise<HTMLElement>} The nav, to be added where it belongs.
     */
    async build(options = {}) {
        const nav = document.createElement('nav');
        nav.id = options.id !== undefined ? options.id : 'accessibility-controls';
        nav.className = options.className !== undefined
            ? options.className
            : 'nav-wexa';
        nav.setAttribute('aria-label', options.label !== undefined
            ? options.label
            : 'Accessibility controls');

        if (this.#shown.theme === true) {
            const wording = this.#wordingOf(options, 'theme');
            nav.appendChild(await this.#button(
                'btn-css-theme', 'menuitem', 'theme', wording.label,
                () => {
                    if (window.themes !== null && window.themes !== undefined) {
                        window.themes.next();
                    }
                },
                { title: wording.title }));
        }

        if (this.#shown.dark === true) {
            const wording = this.#wordingOf(options, 'dark');
            nav.appendChild(await this.#button(
                'btn-dark', 'menuitem accessibility', 'dark', wording.label,
                () => this.#accessibility('switchDarkScheme'),
                { ariaPressed: this.#pressed('activatedDarkMode'), title: wording.title }));
        }

        if (this.#shown.enhanced === true) {
            const wording = this.#wordingOf(options, 'enhanced');
            nav.appendChild(await this.#button(
                'btn-enhanced', 'menuitem accessibility', 'enhanced', wording.label,
                () => this.#accessibility('switchEnhancedScheme'),
                { ariaPressed: this.#pressed('activatedEnhancedMode'), title: wording.title }));
        }

        if (this.#shown.motionless === true) {
            const wording = this.#wordingOf(options, 'motionless');
            nav.appendChild(await this.#button(
                'btn-motionless', 'menuitem accessibility', 'motionless', wording.label,
                () => this.#accessibility('switchMotionlessScheme'),
                { ariaPressed: this.#pressed('activatedMotionlessMode'), title: wording.title }));
        }

        if (this.#shown.contrast === true) {
            const wording = this.#wordingOf(options, 'contrast');
            nav.appendChild(await this.#button(
                'btn-contrast', 'menuitem accessibility', 'contrast', wording.label,
                () => this.#accessibility('switchContrastScheme'),
                { ariaPressed: this.#pressed('activatedContrastMode'), title: wording.title }));
        }

        if (this.#shown.letterless === true) {
            const wording = this.#wordingOf(options, 'letterless');
            nav.appendChild(await this.#button(
                'btn-letterless', 'menuitem accessibility', 'letterless', wording.label,
                () => this.#accessibility('switchLetterlessScheme'),
                { ariaPressed: this.#pressed('activatedLetterlessMode'), title: wording.title }));
        }

        return nav;
    }

    // -----------------------------------------------------------------------
    // PRIVATE
    // -----------------------------------------------------------------------

    /**
     * Say how one button is called.
     *
     * What the document gives is taken, what it leaves out keeps the wording
     * the bar proposes: a page names the buttons in its own language without
     * having to name all of them.
     *
     * @private
     * @param {Object} options - What build() was given.
     * @param {string} which - 'theme', 'contrast', 'enhanced', 'dark', 'motionless' or 'letterless'.
     * @returns {Object} The label and the title to write.
     */
    #wordingOf(options, which) {
        const proposed = NAV_WORDING[which];
        const said = options.wording !== undefined ? options.wording[which] : undefined;

        if (said === undefined || said === null) {
            return { label: proposed.label, title: proposed.title };
        }

        const label = said.label !== undefined ? said.label : proposed.label;
        const title = said.title !== undefined ? said.title : proposed.title;
        return { label: label, title: title };
    }

    // -----------------------------------------------------------------------

    /**
     * Build one button of the bar.
     *
     * @private
     * @param {string} id - What it is named.
     * @param {string} className - What it wears.
     * @param {string} iconName - The icon it shows.
     * @param {string} ariaLabel - What it stands for.
     * @param {Function} onClick - What it does.
     * @param {Object} [extras] - ariaPressed, title.
     * @returns {Promise<HTMLButtonElement>}
     */
    async #button(id, className, iconName, ariaLabel, onClick, extras = {}) {
        const button = document.createElement('button');
        button.type = 'button';
        button.id = id;
        button.className = className;
        button.setAttribute('aria-label', ariaLabel);

        if (extras.ariaPressed !== undefined) {
            button.setAttribute('aria-pressed', extras.ariaPressed);
        }
        if (extras.title !== undefined) {
            button.title = extras.title;
        }

        button.innerHTML = await icons.get(iconName);
        button.addEventListener('click', onClick);
        return button;
    }

    // -----------------------------------------------------------------------

    /**
     * Give the state of the button of a mode: a mode may be on already when
     * the bar is built.
     *
     * @private
     * @param {string} which - The name of the getter of the mode.
     * @returns {string} 'true' or 'false'.
     */
    #pressed(which) {
        const manager = window.Wexa !== undefined && window.Wexa !== null
            ? window.Wexa.accessibility
            : null;

        if (manager === null || manager === undefined) {
            return 'false';
        }
        return String(manager[which] !== undefined && manager[which] !== '');
    }

    // -----------------------------------------------------------------------

    /**
     * Ask the accessibility manager for one of its switches.
     *
     * @private
     * @param {string} what - The name of the switch.
     * @returns {void}
     */
    #accessibility(what) {
        const manager = window.Wexa !== undefined && window.Wexa !== null
            ? window.Wexa.accessibility
            : null;

        if (manager !== null && manager !== undefined) {
            manager[what]();
        }
    }
}
