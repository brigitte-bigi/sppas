/**
 :filename: statics.js.slides.pointer.js
 :author: Brigitte Bigi
 :contact: contact@sppas.org
 :summary: Says on the button of the commands that the pointer moves.

 -------------------------------------------------------------------------

 This file is part of Whakerexa: https://github.com/brigitte-bigi/Whakerexa

 Copyright (C) 2023-2026 Brigitte Bigi, CNRS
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

'use strict';

/**
 * Say on the button of the commands that the pointer moves.
 *
 * The button wears the class 'pointer-moves' from a move of the pointer until
 * three seconds after the last one. In fullscreen, the stylesheet draws the
 * button only then: a slide shown to an audience is not covered by it.
 *
 * A finger which touches the screen counts as a move.
 */
export default class SlidesPointerController {

    // CONSTANTS
    static MOVES_CLASS = 'pointer-moves';
    static DELAY = 3000;

    // FIELDS
    #button;
    #timer;
    #boundHandler;

    // CONSTRUCTOR
    /**
     * @param {HTMLElement|null} button - The button of the commands, if the page has one.
     */
    constructor(button) {
        this.#button = button instanceof HTMLElement ? button : null;
        this.#timer = null;
        this.#boundHandler = this.#onMove.bind(this);
    }

    // PUBLIC METHODS
    /**
     * Start watching the pointer.
     *
     * @returns {void}
     */
    init() {
        if (this.#button === null) {
            return;
        }
        document.addEventListener('pointermove', this.#boundHandler);
        document.addEventListener('pointerdown', this.#boundHandler);
    }

    // -----------------------------------------------------------------------

    /**
     * Stop watching it.
     *
     * @returns {void}
     */
    destroy() {
        document.removeEventListener('pointermove', this.#boundHandler);
        document.removeEventListener('pointerdown', this.#boundHandler);
        this.#stop();
    }

    // PRIVATE METHODS
    /**
     * Say that the pointer moves, and start the delay again.
     *
     * @returns {void}
     */
    #onMove() {
        this.#button.classList.add(SlidesPointerController.MOVES_CLASS);
        clearTimeout(this.#timer);
        this.#timer = setTimeout(() => this.#stop(), SlidesPointerController.DELAY);
    }

    // -----------------------------------------------------------------------

    /**
     * Say that the pointer no longer moves.
     *
     * @returns {void}
     */
    #stop() {
        clearTimeout(this.#timer);
        if (this.#button !== null) {
            this.#button.classList.remove(SlidesPointerController.MOVES_CLASS);
        }
    }
}
