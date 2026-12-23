const wexa_statics_js = window.WEXA_JS_PATH;
import SwappManager from './swapp_manager.js';
const { WexaLogger } = await import(`${wexa_statics_js}/logger.js`);
const { ProgressBar } = await import(`${wexa_statics_js}/progressbar.js`);

const ID_MAIN = 'main-content';
const ID_DIALOG = 'progress_dialog';
const ID_ERROR_DIALOG = 'error_dialog';
const EVENT_NAME = 'event_name';
const PROGRESS_EVENT = 'swapp_progress';
const PROCESS_FIELD = 'swapp_process';
const INTERRUPTED_SELECTOR = '.process-interrupted';
const NOT_ANSWERING_SELECTOR = '.process-not-answering';
const REACHED_END = '';
const KEY_EVENTS = ['keydown', 'keyup', 'keypress'];
const KEY_ESCAPE = 'Escape';
const SECOND = 1000;

/**
 * :filename: sppas.ui.swapp.statics.js.swapp_progress_dialog.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: JS of the modal dialog of the progress of a long process, for any app of swapp
 *
 * .. _This file is part of SPPAS: https://sppas.org/
 * ..
 *     -------------------------------------------------------------------------
 *
 *      ######   ########   ########      ###      ######
 *     ##    ##  ##     ##  ##     ##    ## ##    ##    ##     the automatic
 *     ##        ##     ##  ##     ##   ##   ##   ##            annotation
 *      ######   ########   ########   ##     ##   ######        and
 *           ##  ##         ##         #########        ##        analysis
 *     ##    ##  ##         ##         ##     ##  ##    ##         of speech
 *      ######   ##         ##         ##     ##   ######
 *
 *     Copyright (C) 2011-2026  Brigitte Bigi, CNRS
 *     Laboratoire Parole et Langage, Aix-en-Provence, France
 *
 *     This program is free software: you can redistribute it and/or modify
 *     it under the terms of the GNU Affero General Public License as published by
 *     the Free Software Foundation, either version 3 of the License, or
 *     (at your option) any later version.
 *
 *     This program is distributed in the hope that it will be useful,
 *     but WITHOUT ANY WARRANTY; without even the implied warranty of
 *     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *     GNU Affero General Public License for more details.
 *
 *     You should have received a copy of the GNU Affero General Public License
 *     along with this program.  If not, see <https://www.gnu.org/licenses/>.
 *
 *     This banner notice must not be removed.
 *
 *     -------------------------------------------------------------------------
 */

/**
 * This class shows the dialog of the progress of a long process, and closes it.
 *
 * The dialog is written by the server, closed, with how often the page asks
 * where the process stands, and the interruption delay. It is shown
 * over the page, which does not answer as long as the process goes. Once the
 * process has ended, what the app does next is the app's: it is given as a
 * function.
 *
 */
export default class SwappProgressDialog extends SwappManager {

    /** The dialog while it is shown, null otherwise. */
    #shown;

    /** What refuses to close the dialog, and what keeps the keys from the page. */
    #onCancel;
    #onClose;
    #onPageKey;
    #onDialogKey;

    // ------------------------------------------------------------------------
    // Constructor
    // ------------------------------------------------------------------------

    constructor() {
        super();
        this.#shown = null;
        this.#onCancel = (event) => event.preventDefault();
        this.#onClose = () => this.#shown.showModal();
        this.#onPageKey = (event) => this.#keepFromPage(event);
        this.#onDialogKey = (event) => event.stopPropagation();
    }

    // ------------------------------------------------------------------------
    // Public
    // ------------------------------------------------------------------------

    /**
     * Put the dialog the server answered at the end of the main content.
     *
     * @param {string} answered - The HTML the server answered to the request of the app.
     * @returns {boolean} False if it holds no dialog of a progress: the page is then unchanged.
     */
    place(answered) {
        const main = document.getElementById(ID_MAIN);
        if (main === null) {
            WexaLogger.error(`SwappProgressDialog: the element ${ID_MAIN} was not found.`);
            return false;
        }
        const template = document.createElement('template');
        template.innerHTML = answered;
        const dialog = template.content.querySelector(`#${ID_DIALOG}`);
        if (dialog === null) {
            return false;
        }
        const former = document.getElementById(ID_DIALOG);
        if (former !== null) {
            former.remove();
        }
        main.appendChild(dialog);

        return true;
    }

    // ------------------------------------------------------------------------

    /**
     * Say whether the page holds the dialog of a progress.
     *
     * @returns {boolean} True if a process is to be followed.
     */
    isShown() {
        return document.getElementById(ID_DIALOG) instanceof HTMLDialogElement;
    }

    // ------------------------------------------------------------------------

    /**
     * Show the dialog, and follow the process until it has ended.
     *
     * The function of the end gives true once what the process gave is in the
     * page, or could not be obtained: the dialog is then closed. It gives
     * false when it asked for the whole page: the dialog goes with the former
     * page. It is not called when the process was interrupted, nor when the
     * server does not answer any more: the person is told it. When the
     * process was interrupted, the server answers: the app can ask for what
     * is already done.
     *
     * @param {Function} ended - What the app does once the process has ended.
     * @param {Function|null} refreshed - What the app does at each answer, if anything.
     * @param {Function|null} interrupted - What the app does when the process was interrupted, if anything.
     * @returns {Promise<boolean>} True if the process has ended.
     */
    async follow(ended, refreshed = null, interrupted = null) {
        if (this.isShown() === false) {
            WexaLogger.error(`SwappProgressDialog: the dialog ${ID_DIALOG} was not found.`);
            return false;
        }
        const dialog = document.getElementById(ID_DIALOG);
        this.#show(dialog);

        const reached = await this.#waitForTheEnd(dialog, refreshed);
        if (reached !== REACHED_END) {
            this.#close();
            this._say(ID_ERROR_DIALOG, dialog.querySelector(reached).textContent.trim());
            if (reached === INTERRUPTED_SELECTOR && interrupted !== null) {
                await interrupted();
            }
            return false;
        }

        let isInPage = true;
        try {
            isInPage = await ended();
        } catch (error) {
            WexaLogger.error(`SwappProgressDialog: what the process gave is not in the page. ${error}`);
        }
        if (isInPage === true) {
            this.#close();
        }

        return true;
    }

    // ------------------------------------------------------------------------
    // Private
    // ------------------------------------------------------------------------

    /**
     * Ask where the process stands until it has ended, and show it.
     *
     * The next question is asked once the previous one was answered. A
     * question which was not answered is asked again until the
     * interruption delay is over.
     *
     * @param {HTMLDialogElement} dialog - The dialog of the progress.
     * @param {Function|null} refreshed - What the app does at each answer, if anything.
     * @returns {Promise<string>} REACHED_END, or the selector of the sentence which says why the process did not end.
     */
    async #waitForTheEnd(dialog, refreshed) {
        const asked = {};
        asked[EVENT_NAME] = PROGRESS_EVENT;
        asked[PROCESS_FIELD] = dialog.querySelector(`input[name="${PROCESS_FIELD}"]`).value;
        const interval = Number(dialog.dataset.questionInterval) * SECOND;
        const delay = Number(dialog.dataset.interruptedAfter) * SECOND;
        const progressBar = new ProgressBar();

        let answeredAt = performance.now();
        while (performance.now() - answeredAt <= delay) {
            await new Promise((resolve) => setTimeout(resolve, interval));
            const answered = await this.#ask(asked, delay - (performance.now() - answeredAt));
            if (answered === null) {
                continue;
            }
            answeredAt = performance.now();
            if (answered.interrupted === true) {
                return INTERRUPTED_SELECTOR;
            }
            SwappProgressDialog.#showAnswer(progressBar, answered);
            if (answered.finished === true) {
                return REACHED_END;
            }
            await SwappProgressDialog.#refresh(refreshed);
        }

        return NOT_ANSWERING_SELECTOR;
    }

    // ------------------------------------------------------------------------

    /**
     * Ask the server where the process stands.
     *
     * A request the server received and never answers would be waited for
     * without an end: it is given up once the interruption delay is over.
     *
     * @param {Object} asked - The events which are sent.
     * @param {number} remaining - How long the answer is waited for, in milliseconds.
     * @returns {Promise<Object|null>} What was answered, null if nothing says where the process stands.
     */
    async #ask(asked, remaining) {
        let timer = null;
        const givenUp = new Promise((resolve) => {
            timer = setTimeout(() => resolve(null), Math.max(remaining, 0));
        });
        const answered = await Promise.race([this.postEvents(asked), givenUp]);
        clearTimeout(timer);
        if (answered === null || answered === undefined || typeof answered.finished !== 'boolean') {
            return null;
        }

        return answered;
    }

    // ------------------------------------------------------------------------

    /**
     * Show what was answered. An empty header leaves the one before: it names the dialog.
     *
     * @param {ProgressBar} progressBar - The bar of Whakerexa, which only displays.
     * @param {Object} answered - Where the process stands.
     * @returns {void}
     */
    static #showAnswer(progressBar, answered) {
        let header = answered.header;
        if (header.length === 0) {
            header = document.getElementById('progress_header').textContent.trim();
        }
        progressBar.update(answered.percent, answered.text, header);
    }

    // ------------------------------------------------------------------------

    /**
     * Have the app do what it does at each answer. If it fails, the process is still followed.
     *
     * @param {Function|null} refreshed - What the app does at each answer, if anything.
     * @returns {Promise<void>}
     */
    static async #refresh(refreshed) {
        if (refreshed === null) {
            return;
        }
        try {
            await refreshed();
        } catch (error) {
            WexaLogger.error(`SwappProgressDialog: what is followed could not be refreshed. ${error}`);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Show the dialog as modal: the page does not answer, and nothing closes it.
     *
     * It is shown by the element itself: the DialogManager adds a closing
     * cross to what it opens.
     *
     * @param {HTMLDialogElement} dialog - The dialog of the progress.
     * @returns {void}
     */
    #show(dialog) {
        this.#shown = dialog;
        dialog.addEventListener('cancel', this.#onCancel);
        dialog.addEventListener('close', this.#onClose);
        for (const name of KEY_EVENTS) {
            window.addEventListener(name, this.#onPageKey, true);
            dialog.addEventListener(name, this.#onDialogKey);
        }
        if (dialog.open === false) {
            dialog.showModal();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Close the dialog, and take it out of the page. The browser gives the focus back.
     *
     * @returns {void}
     */
    #close() {
        const dialog = this.#shown;
        dialog.removeEventListener('cancel', this.#onCancel);
        dialog.removeEventListener('close', this.#onClose);
        for (const name of KEY_EVENTS) {
            window.removeEventListener(name, this.#onPageKey, true);
            dialog.removeEventListener(name, this.#onDialogKey);
        }
        dialog.close();
        dialog.remove();
        this.#shown = null;
    }

    // ------------------------------------------------------------------------

    /**
     * Keep a key from the shortcuts of the page, and Escape from closing the dialog.
     *
     * A key pressed in the dialog goes on: what is in the place of the app is
     * operated with the keyboard. The dialog stops it afterwards.
     *
     * @param {KeyboardEvent} event - The event of a key.
     * @returns {void}
     */
    #keepFromPage(event) {
        if (event.key === KEY_ESCAPE) {
            event.preventDefault();
        }
        if (this.#shown.contains(event.target) === false) {
            event.stopImmediatePropagation();
        }
    }
}
