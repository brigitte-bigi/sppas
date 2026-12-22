const wexa_statics_js = window.WEXA_JS_PATH;
const { WexaLogger } = await import(`${wexa_statics_js}/logger.js`);
import SwappManager from './swapp_manager.js';

/**
 * :filename: sppas.ui.swapp.statics.js.swapp_deposit.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: Show a person until when her files stay on the server.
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

'use strict';

// --------------------------------------------------------------------------
// What the server wrote in the page
// --------------------------------------------------------------------------

const NODE_SELECTOR = '[data-deposit-folder]';
const STATUS_SELECTOR = '[role="status"]';
const LASTS_SELECTOR = '.deposit-lasts';
const UNTIL_SELECTOR = '.deposit-until';
const DELETED_SELECTOR = '.deposit-deleted';
const DELETED_AT_SELECTOR = '.deposit-deleted-at';
const WARNING_SELECTOR = '.deposit-warning';
const NOT_DONE_SELECTOR = '.deposit-not-done';
const KEEP_SELECTOR = 'button[name="deposit_keep"]';
const CLOSE_SELECTOR = 'button[name="deposit_close"]';
const HIDDEN_DIALOG_CLASS = 'hidden-alert';
const OPEN_DIALOG_CLASS = 'hidden-alert-open';

// --------------------------------------------------------------------------
// What the page sends, and what is answered
// --------------------------------------------------------------------------

const TASK_TIME_LEFT = 'deposit_time_left';
const TASK_KEEP = 'deposit_keep';
const FIELD_TASK = 'task';
const FIELD_FOLDER = 'deposit_folder';
const DATA_TIME_LEFT = 'time_left';

/** The event which says that the files of a deposit folder were deleted. */
export const EVENT_OUT_OF_DATE = 'deposit_out_of_date';

const SECOND = 1000;
const LONGEST_DELAY = 60 * SECOND;

// --------------------------------------------------------------------------
// Class: DepositEnd. The end of one deposit folder
// --------------------------------------------------------------------------

/**
 * This class shows a person until when the files of one folder stay.
 *
 * It holds the end, and not what is left: a moment of the clock of the
 * machine, made from the moment the question was sent, so that it is never
 * later than the truth. The end is compared to the clock, and nothing is
 * counted: a timer is slowed down in a page nobody looks at, and stops while
 * the computer sleeps.
 *
 * It writes no sentence: it shows one of those the server wrote, and puts
 * an hour in it.
 *
 */
class DepositEnd {

    /** Name of the deposit folder. */
    #folder;

    /** What sends a request, and gives what was answered. */
    #post;

    /** The node which is shown, and its dialog. */
    #node;
    #dialog;

    /** The end, and how long before it the person is warned, in milliseconds. */
    #end;
    #warnedBefore;

    /** The moment the last question which was answered was sent. */
    #answeredSince;

    #isAsking;
    #isTold;
    #isOver;
    #timer;

    // ------------------------------------------------------------------------

    /**
     * Create what follows the end of a deposit folder, which shows nothing yet.
     *
     * @param {string} folder - Name of the deposit folder.
     * @param {function(Object): Promise<Object|undefined>} post - What sends a request.
     */
    constructor(folder, post) {
        this.#folder = folder;
        this.#post = post;
        this.#node = null;
        this.#dialog = null;
        this.#end = 0;
        this.#warnedBefore = 0;
        this.#answeredSince = 0;
        this.#isAsking = false;
        this.#isTold = false;
        this.#isOver = false;
        this.#timer = 0;
    }

    // ------------------------------------------------------------------------

    /**
     * Show the end in a node the server built, in place of the one before.
     *
     * A dialog which is open stays open: the one of the new node is not used.
     *
     * @param {HTMLElement} node - What the server built for this folder.
     * @param {number} since - The moment before which the server had not answered.
     * @returns {void}
     */
    showIn(node, since) {
        if (node === this.#node) {
            return;
        }
        this.#node = node;
        this.#warnedBefore = Number(node.dataset.warnedBefore) * SECOND;

        const dialog = node.querySelector('dialog');
        if (this.#dialog !== null && this.#dialog.open === true) {
            dialog.remove();
        } else {
            this.#dialog = dialog;
            this.#attachListeners();
        }

        this.#takeIn(Number(node.dataset.timeLeft), since);
        this.compare();
    }

    // ------------------------------------------------------------------------

    /**
     * Ask the server how long the folder has left, then compare.
     *
     * @returns {Promise<void>}
     */
    async ask() {
        if (this.#isOver === false && this.#isAsking === false) {
            await this.#send(TASK_TIME_LEFT);
            await this.compare();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Compare the end to the clock, and do what has to be done now.
     *
     * The server is asked before the person is warned, as long as the warning
     * is open, and before she is said that her files were deleted: the folder
     * may have been used since, or kept by another page.
     * A question which gets no answer changes nothing: she is warned with
     * what is known, and is never said that her files were deleted.
     *
     * @returns {Promise<void>}
     */
    async compare() {
        if (this.#isOver === true || this.#isAsking === true) {
            return;
        }

        if (this.#left() <= 0 || this.#hasToWarn() === true || this.#dialog.open === true) {
            await this.#send(TASK_TIME_LEFT);
        }
        if (this.#isOver === true) {
            return;
        }
        if (this.#left() > 0 && this.#hasToWarn() === true) {
            this.#warn();
        }

        clearTimeout(this.#timer);
        this.#timer = setTimeout(() => this.compare(), this.#delay());
    }

    // ------------------------------------------------------------------------

    /**
     * Follow the end no more: the page does not show this folder any longer.
     *
     * @returns {void}
     */
    stop() {
        if (this.#isOver === false) {
            this.#isOver = true;
            this.#dialog.close();
        }
        clearTimeout(this.#timer);
    }

    // ------------------------------------------------------------------------
    // Private
    // ------------------------------------------------------------------------

    /**
     * Return how long the folder has left, in milliseconds.
     *
     * @returns {number} Zero or less when the end is over.
     */
    #left() {
        return this.#end - Date.now();
    }

    // ------------------------------------------------------------------------

    /**
     * Return true if the person has to be warned, and was not told yet.
     *
     * @returns {boolean}
     */
    #hasToWarn() {
        return this.#isTold === false && this.#left() <= this.#warnedBefore;
    }

    // ------------------------------------------------------------------------

    /**
     * Return how long to wait before the next comparison, in milliseconds.
     *
     * @returns {number} One minute at most, whatever is left.
     */
    #delay() {
        let next = this.#left();
        if (this.#isTold === false) {
            next = next - this.#warnedBefore;
        }
        if (next <= 0 || next > LONGEST_DELAY) {
            return LONGEST_DELAY;
        }
        return next;
    }

    // ------------------------------------------------------------------------

    /**
     * Send one of the two requests, and take in how long the folder has left.
     *
     * @param {string} task - What is asked.
     * @returns {Promise<boolean>} False when nothing was answered.
     */
    async #send(task) {
        const posted = {};
        posted[FIELD_TASK] = task;
        posted[FIELD_FOLDER] = this.#folder;

        const since = Date.now();
        this.#isAsking = true;
        const answered = await this.#post(posted);
        this.#isAsking = false;

        if (answered === null || answered === undefined || typeof answered[DATA_TIME_LEFT] !== 'number') {
            return false;
        }
        this.#takeIn(answered[DATA_TIME_LEFT], since);
        return true;
    }

    // ------------------------------------------------------------------------

    /**
     * Take in how long the folder has left, as the server said it, and show it.
     *
     * What was asked before the last question which was answered is older than
     * it: it is shown as it was. When the folder has nothing left, the rest of
     * the page is told.
     *
     * @param {number} timeLeft - What the server answered, in seconds.
     * @param {number} since - The moment before which the server had not answered.
     * @returns {void}
     */
    #takeIn(timeLeft, since) {
        if (this.#isOver === true) {
            this.#showDeleted();
            return;
        }

        if (since >= this.#answeredSince) {
            this.#answeredSince = since;
            if (timeLeft <= 0) {
                this.#isOver = true;
                clearTimeout(this.#timer);
                this.#showDeleted();
                document.dispatchEvent(new CustomEvent(EVENT_OUT_OF_DATE, {detail: {folder: this.#folder}}));
                return;
            }
            this.#end = since + timeLeft * SECOND;
        }
        this.#showEnd();
    }

    // ------------------------------------------------------------------------

    /**
     * Show until when the files stay, and close the dialog when there is time again.
     *
     * @returns {void}
     */
    #showEnd() {
        this.#showOne(UNTIL_SELECTOR);
        this.#writeHour(this.#node.querySelector(UNTIL_SELECTOR));
        this.#writeHour(this.#dialog.querySelector(WARNING_SELECTOR));
        if (this.#left() > this.#warnedBefore) {
            this.#isTold = false;
            this.#dialog.close();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Show that the files were deleted.
     *
     * The hour is said when it is known: a browser may give a page it kept,
     * whose end is not the one of the folder any more. A dialog which is open
     * says it as well, and only Close still answers.
     *
     * @returns {void}
     */
    #showDeleted() {
        const deleted = this.#node.querySelector(DELETED_SELECTOR);
        if (this.#end > 0 && this.#left() <= 0) {
            this.#writeHour(deleted);
            deleted.querySelector(DELETED_AT_SELECTOR).hidden = false;
        }
        this.#showOne(DELETED_SELECTOR);

        if (this.#dialog.open === true) {
            this.#dialog.querySelector(WARNING_SELECTOR).innerHTML = deleted.innerHTML;
            this.#dialog.querySelector(NOT_DONE_SELECTOR).hidden = true;
            this.#dialog.querySelector(CLOSE_SELECTOR).focus();
            this.#dialog.querySelector(KEEP_SELECTOR).disabled = true;
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Show one sentence of the node, and hide the others.
     *
     * @param {string} selector - What the sentence is found with.
     * @returns {void}
     */
    #showOne(selector) {
        for (const sentence of this.#node.querySelector(STATUS_SELECTOR).children) {
            sentence.hidden = (sentence.matches(selector) === false);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Write the hour of the end in a sentence, when it is not there already.
     *
     * It is the hour of the machine of the person, in the language of the
     * page, with the day when it is not today. The minute is the one which is
     * begun, never the next one.
     *
     * @param {HTMLElement} sentence - The sentence, with the room of an hour.
     * @returns {void}
     */
    #writeHour(sentence) {
        const end = new Date(this.#end);
        const parts = {timeStyle: 'short'};
        if (end.toDateString() !== new Date().toDateString()) {
            parts.dateStyle = 'long';
        }
        const said = new Intl.DateTimeFormat(document.documentElement.lang || undefined, parts).format(end);

        const time = sentence.querySelector('time');
        if (time.textContent !== said) {
            time.dateTime = DepositEnd.#dateTimeOf(end);
            time.textContent = said;
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Return a moment as the attribute of an hour is written.
     *
     * @param {Date} moment - The moment.
     * @returns {string} The day and the hour of the machine, like 2026-09-14T15:42.
     */
    static #dateTimeOf(moment) {
        const two = (number) => String(number).padStart(2, '0');
        const day = [moment.getFullYear(), two(moment.getMonth() + 1), two(moment.getDate())].join('-');
        return day + 'T' + two(moment.getHours()) + ':' + two(moment.getMinutes());
    }

    // ------------------------------------------------------------------------
    // Private: the dialog which warns
    // ------------------------------------------------------------------------

    /**
     * Attach what a person does in the dialog.
     *
     * @returns {void}
     */
    #attachListeners() {
        const dialog = this.#dialog;
        dialog.querySelector(KEEP_SELECTOR).addEventListener('click', () => this.#onKept());
        dialog.querySelector(CLOSE_SELECTOR).addEventListener('click', () => dialog.close());
        dialog.addEventListener('close', () => this.#onClosed(dialog));
    }

    // ------------------------------------------------------------------------

    /**
     * Open the dialog which warns the person: she is told once for this end.
     *
     * It is put out of the node meanwhile: a node the server replaces would
     * close it. The browser gives the focus back where it was when it is closed.
     *
     * @returns {void}
     */
    #warn() {
        this.#isTold = true;
        document.body.appendChild(this.#dialog);
        this.#dialog.classList.replace(HIDDEN_DIALOG_CLASS, OPEN_DIALOG_CLASS);
        this.#dialog.showModal();
        this.#dialog.querySelector(KEEP_SELECTOR).focus();
    }

    // ------------------------------------------------------------------------

    /**
     * Have the files kept, because the person asked it.
     *
     * The dialog closes once the server answered that they are. When nothing
     * is answered, it says so and stays open: she can ask again.
     *
     * @returns {Promise<void>}
     */
    async #onKept() {
        const notDone = this.#dialog.querySelector(NOT_DONE_SELECTOR);
        notDone.hidden = true;
        const isAnswered = await this.#send(TASK_KEEP);
        if (isAnswered === false) {
            notDone.hidden = false;
        }
        await this.compare();
    }

    // ------------------------------------------------------------------------

    /**
     * Put the dialog which was closed back in the node, or drop it.
     *
     * @param {HTMLDialogElement} dialog - The dialog which was closed.
     * @returns {void}
     */
    #onClosed(dialog) {
        dialog.classList.replace(OPEN_DIALOG_CLASS, HIDDEN_DIALOG_CLASS);
        dialog.querySelector(NOT_DONE_SELECTOR).hidden = true;
        dialog.remove();
        if (this.#isOver === false && dialog === this.#dialog) {
            this.#node.appendChild(dialog);
        }
    }

}

// --------------------------------------------------------------------------
// Class: SwappDeposit. The end of the deposit folders of the page
// --------------------------------------------------------------------------

/**
 * This class tells a person until when her files stay on the server.
 *
 * The page may show several deposit folders: each one has its node, which the
 * server built, and its end. When the files of one were deleted, the event
 * EVENT_OUT_OF_DATE is dispatched on the document, with the name of the folder
 * in its detail: whoever shows the files says what became of them.
 *
 * The provision of files starts this class: an app which uses it has nothing
 * to do. An app which holds a deposit folder without it has to invoke
 * handleSwappDepositOnLoad().
 *
 */
export default class SwappDeposit extends SwappManager {

    /** What is shown of each deposit folder, by the name of the folder. */
    #ends;

    /** The sentence which says that files were deleted, null when there is none. */
    #deleted;

    // ------------------------------------------------------------------------
    // Constructor
    // ------------------------------------------------------------------------

    constructor() {
        super();
        this.#ends = new Map();
        this.#deleted = null;
    }

    // ------------------------------------------------------------------------
    // Initialization
    // ------------------------------------------------------------------------

    /**
     * Show the end of the deposit folders once the DOM content is loaded.
     *
     * @returns {void}
     */
    handleSwappDepositOnLoad() {
        WexaLogger.debug('Show until when the files stay on the server');
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.#onLoaded());
        } else {
            this.#onLoaded();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Show the end in the nodes the server has just answered.
     *
     * It has to be invoked when a container which holds one was replaced. What
     * the node carries was just answered, so nothing is asked.
     *
     * @param {number} since - The moment the request was sent, in milliseconds.
     * @returns {void}
     */
    showInPage(since) {
        const shown = new Map();
        for (const node of document.querySelectorAll(NODE_SELECTOR)) {
            const folder = node.dataset.depositFolder;
            if (folder.length === 0) {
                this.#showDeletedIn(node);
                continue;
            }
            let end = this.#ends.get(folder);
            if (end === undefined) {
                this.#deleted = null;
                end = new DepositEnd(folder, (posted) => this.postEvents(posted));
            }
            shown.set(folder, end);
            end.showIn(node, since);
        }

        for (const [folder, end] of this.#ends) {
            if (shown.has(folder) === false) {
                end.stop();
            }
        }
        this.#ends = shown;
    }

    // ------------------------------------------------------------------------
    // Private
    // ------------------------------------------------------------------------

    /**
     * Show the end of the folders of the page, and ask for it.
     *
     * A browser gives back at times a page it kept: what the page carries is
     * then no longer true, and the server is asked.
     *
     * @returns {void}
     */
    #onLoaded() {
        document.addEventListener(EVENT_OUT_OF_DATE, (event) => this.#onOutOfDate(event));
        document.addEventListener('visibilitychange', () => this.#onVisibilityChanged());
        window.addEventListener('pageshow', (event) => this.#onPageShown(event));

        this.showInPage(performance.timeOrigin);
        this.#askForEach();
    }

    // ------------------------------------------------------------------------

    /**
     * Ask the server how long each folder has left.
     *
     * @returns {void}
     */
    #askForEach() {
        for (const end of this.#ends.values()) {
            end.ask();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Ask again when the browser gives back a page it kept as it was.
     *
     * @param {PageTransitionEvent} event - The page is shown.
     * @returns {void}
     */
    #onPageShown(event) {
        if (event.persisted === true) {
            this.#askForEach();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Compare again as soon as the page is seen: the timers may have stopped.
     *
     * @returns {void}
     */
    #onVisibilityChanged() {
        if (document.visibilityState === 'visible') {
            for (const end of this.#ends.values()) {
                end.compare();
            }
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Hold the sentence which says that the files of a folder were deleted.
     *
     * @param {CustomEvent} event - The files of a folder were deleted.
     * @returns {void}
     */
    #onOutOfDate(event) {
        for (const node of document.querySelectorAll(NODE_SELECTOR)) {
            if (node.dataset.depositFolder === event.detail.folder) {
                this.#deleted = node.querySelector(DELETED_SELECTOR).cloneNode(true);
            }
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Say in a node with no folder that the files were deleted, when they were.
     *
     * It is said until the person sends files again.
     *
     * @param {HTMLElement} node - What the server built with no deposit folder.
     * @returns {void}
     */
    #showDeletedIn(node) {
        if (this.#deleted === null || node.querySelector(DELETED_SELECTOR) !== null) {
            return;
        }
        node.querySelector(LASTS_SELECTOR).hidden = true;
        node.querySelector(STATUS_SELECTOR).appendChild(this.#deleted.cloneNode(true));
    }

}
