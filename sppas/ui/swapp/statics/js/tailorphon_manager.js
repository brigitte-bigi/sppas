const wexa_statics_js = window.WEXA_JS_PATH;
const { WexaLogger } = await import(`${wexa_statics_js}/logger.js`);
const { KeyPiano } = await import(`${wexa_statics_js}/extras/keypiano/keypiano.js`);
import SwappManager from './swapp_manager.js';
import SwappProcess from './swapp_process.js';

/**
 * :filename: sppas.ui.swapp.statics.js.tailorphon_manager.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: Controls the page of the Tailorphon application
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
// Class: TailorphonManager. Controls the page of tailorphon.html
// --------------------------------------------------------------------------

const FORM_ID = 'tailorphon_form';
const ID_ERROR_DIALOG = 'error_dialog';
const ID_INFO_DIALOG = 'info_dialog';
const ID_CONFIRMATION_DIALOG = 'tailorphon_confirmation_dialog';
const ID_RESULT_DIALOG = 'tailorphon_result_dialog';
const ID_ACTION_BAR = 'tailorphon_action_bar';
const ID_ACTION_FORM = 'tailorphon_action_form';
const ID_DICTIONARY = 'tailorphon_dictionary_table';
const ID_FOOTER = 'tailorphon_dictionary_footer';
const ID_PROGRESS = 'progress_section';
const ID_IMPORT_PANEL = 'tailorphon_import_panel';
const ID_IMPORT_SPPAS = 'tailorphon_import_choice_sppas';
const ID_IMPORT_NEW = 'tailorphon_import_choice_new';
const ID_IMPORT_LANGUAGE = 'tailorphon_import_language';
const ID_IMPORT_NAME = 'tailorphon_import_name';
const ID_IMPORT_CODE = 'tailorphon_import_code';
const PROCESS_FIELD = 'swapp_process';
const EVENT_NAME = 'event_name';
const DATA_DIALOG = 'dialog';
const DATA_FORM = 'form';
const DATA_ROWS = 'rows';
const DATA_RELEVANT = 'relevant';
const DATA_FOOTER = 'footer';

/**
 * This class says what the server refused or asks, shows what an action found, and follows the loading of a
 * dictionary.
 *
 * The page is written by the server, and an action of the user is sent by its
 * form, as a navigation. An action which leaves the page the same is sent
 * without reloading it: its button is named event_name, and what the server
 * answers is put in the page: the form of an action, in place of the former
 * one, a dialog, which is opened, or the rows of the tokens which changed, in
 * place of the former ones. A part of a form with the attribute data-asks has
 * this form asked for again: what the user wrote in it is kept, and so is the
 * focus. A second click on a button of the menu
 * hides what the first one showed, and sends nothing. A click on a functional
 * domain shows its actions, in place of the ones of another domain. In the action to import a dictionary, the
 * fields of the language which is not the one of the choice are disabled. What was refused, or what failed, is in the
 * dialog of the errors: it is opened when it was filled in. The dialog which
 * asks a question is opened when the server wrote it: its buttons send the
 * answer, and closing it answers nothing, so nothing is replaced. While a
 * dictionary is loading, where it stands is asked at regular intervals and
 * shown by the progress bar; once it has ended, the page is asked for with
 * the fields of its form, and the server writes the dictionary in it.
 *
 * handleTailorphonManagerOnLoad() has to be invoked **after** the DOM is loaded.
 *
 */
export default class TailorphonManager extends SwappManager {

    // ------------------------------------------------------------------------
    // Constructor
    // ------------------------------------------------------------------------

    #intervalMs;

    /**
     * @param {number} intervalMs - How often the page asks where a loading stands, in milliseconds.
     */
    constructor(intervalMs) {
        super();
        this.#intervalMs = intervalMs;
    }

    // ------------------------------------------------------------------------
    // Initialization
    // ------------------------------------------------------------------------

    /**
     * Open the dialog the server filled in and follow the loading once the DOM content is loaded.
     *
     * @returns {void}
     */
    handleTailorphonManagerOnLoad() {
        WexaLogger.debug('Start the manager of Tailorphon');
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.#start());
        } else {
            this.#start();
        }
    }

    // ------------------------------------------------------------------------
    // Private
    // ------------------------------------------------------------------------

    /**
     * Listen to the actions, open the dialog of the errors or the one of the information if it was filled in,
     * or the one of the question if there is one, and follow a loading which goes.
     *
     * @returns {void}
     */
    #start() {
        this.#attachDomains();
        this.#attachActions();
        this.#attachImport();

        for (const id of [ID_ERROR_DIALOG, ID_INFO_DIALOG]) {
            const dialog = document.getElementById(id);
            if (dialog instanceof HTMLDialogElement && dialog.textContent.trim().length > 0) {
                this._dialog.open(id, true);
            }
        }

        if (document.getElementById(ID_CONFIRMATION_DIALOG) !== null) {
            this._dialog.open(ID_CONFIRMATION_DIALOG, true);
        }

        if (document.getElementById(ID_PROGRESS) !== null) {
            this.#follow();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Attach the listeners to the buttons of the functional domains.
     *
     * @returns {void}
     */
    #attachDomains() {
        const bar = document.getElementById(ID_ACTION_BAR);
        if (bar === null) {
            WexaLogger.error('TailorphonManager: the actions on the dictionary were not found.');
            return;
        }
        const buttons = bar.querySelectorAll('button[aria-controls]');
        for (const button of buttons) {
            button.addEventListener('click', () => this.#toggleDomain(buttons, button));
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Show the actions of a domain in place of the ones of another, or hide them if they are shown.
     *
     * @param {NodeList} buttons - The buttons of the domains.
     * @param {HTMLButtonElement} clicked - The one which was clicked.
     * @returns {void}
     */
    #toggleDomain(buttons, clicked) {
        const wasShown = clicked.getAttribute('aria-expanded') === 'true';
        for (const button of buttons) {
            const isShown = button === clicked && wasShown === false;
            button.setAttribute('aria-expanded', String(isShown));
            const actions = document.getElementById(button.getAttribute('aria-controls'));
            if (actions !== null) {
                actions.hidden = isShown === false;
            }
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Attach the listeners to the form of the page, and to the one of the action asked for, if there is one.
     *
     * @returns {void}
     */
    #attachActions() {
        const form = document.getElementById(FORM_ID);
        if (form === null) {
            WexaLogger.error('TailorphonManager: the form was not found.');
            return;
        }
        form.addEventListener('submit', (event) => this.#onSubmitted(event, form));

        const action = document.getElementById(ID_ACTION_FORM);
        if (action !== null) {
            this.#attachForm(action);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Attach the listeners to the action to import a dictionary.
     *
     * The browser can put back the choice of the user when the page is
     * loaded again: the fields follow it at once.
     *
     * @returns {void}
     */
    #attachImport() {
        const panel = document.getElementById(ID_IMPORT_PANEL);
        if (panel === null) {
            WexaLogger.error('TailorphonManager: the action to import a dictionary was not found.');
            return;
        }
        this.#attachForm(panel);

        for (const id of [ID_IMPORT_SPPAS, ID_IMPORT_NEW]) {
            document.getElementById(id).addEventListener('change', () => this.#updateImport());
        }
        this.#updateImport();
    }

    // ------------------------------------------------------------------------

    /**
     * Enable the fields of the language which is the choice, one of SPPAS or a new one, and disable the others.
     *
     * @returns {void}
     */
    #updateImport() {
        const isNew = document.getElementById(ID_IMPORT_NEW).checked;
        document.getElementById(ID_IMPORT_LANGUAGE).disabled = isNew === true;
        document.getElementById(ID_IMPORT_NAME).disabled = isNew === false;
        document.getElementById(ID_IMPORT_CODE).disabled = isNew === false;
    }

    // ------------------------------------------------------------------------

    /**
     * Attach the listeners to the form of an action, and start its KeyPianos.
     *
     * A field which has the form asked for again does it once the user has
     * changed its value, and a button once it is clicked.
     *
     * The key Enter, in a field, presses the first button of the form of the
     * page: it would be one of the menu. It presses the one of the action
     * instead, or it has the form asked for again when the field does it.
     *
     * @param {HTMLElement} action - The form of the action.
     * @returns {void}
     */
    #attachForm(action) {
        action.addEventListener('keydown', (event) => {
            if (event.key === 'Enter' && event.target instanceof HTMLInputElement) {
                event.preventDefault();
                if (event.target.dataset.asks === undefined) {
                    action.querySelector('button[type="submit"]').click();
                } else {
                    this.#askAgain(event.target.dataset.asks);
                }
            }
        });

        for (const asking of action.querySelectorAll('[data-asks]')) {
            const type = asking instanceof HTMLButtonElement ? 'click' : 'change';
            asking.addEventListener(type, () => this.#askAgain(asking.dataset.asks));
        }

        for (const piano of action.querySelectorAll('.wexa-key-piano')) {
            new KeyPiano(piano);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Ask for the form of an action again, with what the user wrote in it.
     *
     * @param {string} task - The task which asks for the form.
     * @returns {Promise<void>}
     */
    async #askAgain(task) {
        const form = document.getElementById(FORM_ID);
        const answered = await this.#sendTask(form, task);
        if (answered !== undefined && DATA_FORM in answered) {
            this.#replaceForm(answered[DATA_FORM]);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Put the form of an action in place of the former one, with what the user wrote and the focus.
     *
     * @param {string} answered - The form, in HTML.
     * @returns {void}
     */
    #replaceForm(answered) {
        const former = document.getElementById(ID_ACTION_FORM);
        if (former === null) {
            return;
        }

        const shown = this.#createForm(answered);
        for (const field of former.querySelectorAll('input[id]')) {
            const next = shown.querySelector(`#${field.id}`);
            if (next !== null) {
                next.value = field.value;
            }
        }

        const focused = former.contains(document.activeElement) ? document.activeElement.id : '';
        former.replaceWith(shown);
        this.#attachForm(shown);
        if (focused.length > 0) {
            const next = document.getElementById(focused);
            if (next !== null) {
                next.focus();
            }
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Send a task with the fields of the page, and return what the server answers.
     *
     * @param {HTMLFormElement} form - The form which carries the record of Tailorphon.
     * @param {string} task - The task.
     * @returns {Promise<Object|undefined>} Nothing when the server does not answer.
     */
    async #sendTask(form, task) {
        const fields = Object.fromEntries(new FormData(form));
        fields[EVENT_NAME] = task;

        return this.postEvents(fields);
    }

    // ------------------------------------------------------------------------

    /**
     * Create a form the server answered.
     *
     * @param {string} answered - The form, in HTML.
     * @returns {HTMLElement} The form, which is not in the page yet.
     */
    #createForm(answered) {
        const template = document.createElement('template');
        template.innerHTML = answered.trim();

        return template.content.firstElementChild;
    }

    // ------------------------------------------------------------------------

    /**
     * Send an action which leaves the page the same, and show what the server answers.
     *
     * The button of a part of the page which is shown hides it, and sends
     * nothing. Any other action is a navigation, which the browser does.
     *
     * @param {SubmitEvent} event - The event of the form.
     * @param {HTMLFormElement} form - The form which carries the record of Tailorphon.
     * @returns {Promise<void>}
     */
    async #onSubmitted(event, form) {
        const button = event.submitter;
        if (button === null) {
            return;
        }
        if (button.getAttribute('aria-expanded') === 'true') {
            event.preventDefault();
            this.#hideForms(form);
            return;
        }
        if (button.name !== EVENT_NAME) {
            return;
        }
        event.preventDefault();

        const answered = await this.#sendTask(form, button.value);
        if (answered === undefined) {
            return;
        }
        if (DATA_ROWS in answered) {
            this.#showChanged(form, answered);
        } else if (DATA_FORM in answered) {
            this.#showForm(form, button, answered[DATA_FORM]);
        }
        if (DATA_DIALOG in answered) {
            this.#showResult(form, answered[DATA_DIALOG]);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Hide the forms the page shows, and what the buttons of the menu show.
     *
     * The form of an action on the dictionary is taken out of the page: it is
     * there only when the user asks for it.
     *
     * @param {HTMLFormElement} form - The form which holds the buttons of the menu.
     * @returns {void}
     */
    #hideForms(form) {
        for (const button of form.querySelectorAll('button[aria-controls]')) {
            button.setAttribute('aria-expanded', 'false');
            for (const id of button.getAttribute('aria-controls').split(' ')) {
                const part = document.getElementById(id);
                if (part !== null) {
                    part.hidden = true;
                }
            }
        }

        const action = document.getElementById(ID_ACTION_FORM);
        if (action !== null) {
            action.remove();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Put a form the server answered at its place in the page, in place of the former one.
     *
     * The form to open a dictionary and the one to create a dictionary have
     * their place in the page, hidden. The one of an action on the dictionary
     * stands just above these actions.
     *
     * @param {HTMLFormElement} form - The form which holds the buttons of the menu.
     * @param {HTMLButtonElement} button - The button which asked for the form.
     * @param {string} answered - The form, in HTML.
     * @returns {void}
     */
    #showForm(form, button, answered) {
        const shown = this.#createForm(answered);

        this.#hideForms(form);
        const former = document.getElementById(shown.id);
        if (former !== null) {
            former.replaceWith(shown);
        } else {
            document.getElementById(ID_ACTION_BAR).before(shown);
        }
        if (button.hasAttribute('aria-controls') === true) {
            button.setAttribute('aria-expanded', 'true');
        }
        this.#attachForm(shown);
    }

    // ------------------------------------------------------------------------

    /**
     * Put the dialog of a result in the page, in place of the former one, and open it.
     *
     * @param {HTMLFormElement} form - The form after which the dialog is put.
     * @param {string} answered - The dialog, in HTML.
     * @returns {void}
     */
    #showResult(form, answered) {
        const former = document.getElementById(ID_RESULT_DIALOG);
        if (former !== null) {
            former.remove();
        }
        form.insertAdjacentHTML('afterend', answered);
        this._dialog.open(ID_RESULT_DIALOG, true);
    }

    // ------------------------------------------------------------------------

    /**
     * Put the rows of the tokens which changed in place of the former ones, and nothing else.
     *
     * The server answers the rows of each token, none if it was removed, and
     * the token they come after, none if they are the first ones. It answers
     * the form too when what it proposes has changed, the actions which are
     * relevant, and the footer.
     *
     * @param {HTMLFormElement} form - The form which holds the buttons of the menu.
     * @param {Object} answered - The rows, the values of the buttons of the relevant actions, the footer, the form.
     * @returns {void}
     */
    #showChanged(form, answered) {
        const table = document.getElementById(ID_DICTIONARY);
        if (table === null) {
            WexaLogger.error('TailorphonManager: the table of the dictionary was not found.');
        } else {
            for (const changed of answered[DATA_ROWS]) {
                this.#replaceRows(table.tBodies[0], changed);
            }
        }

        for (const part of [form, document.getElementById(ID_ACTION_BAR)]) {
            for (const button of part.querySelectorAll('button[type="submit"]')) {
                button.disabled = answered[DATA_RELEVANT].includes(button.value) === false;
            }
        }

        const footer = document.getElementById(ID_FOOTER);
        if (footer !== null) {
            footer.outerHTML = answered[DATA_FOOTER].trim();
        }

        if (DATA_FORM in answered) {
            this.#replaceForm(answered[DATA_FORM]);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Put the rows of a token in place of the former ones.
     *
     * @param {HTMLTableSectionElement} body - The body of the table of the dictionary.
     * @param {Object} changed - The token, the one its rows come after, and its rows in HTML.
     * @returns {void}
     */
    #replaceRows(body, changed) {
        let previous = null;
        for (const row of Array.from(body.rows)) {
            const token = row.cells[0].textContent;
            if (token === changed.token) {
                row.remove();
            } else if (token === changed.after) {
                previous = row;
            }
        }

        const template = document.createElement('template');
        template.innerHTML = changed.rows;
        if (previous === null) {
            body.prepend(template.content);
        } else {
            previous.after(template.content);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Ask where the loading stands until it has ended, then ask for the page.
     *
     * The loading is a process of swapp: it is followed as every process is,
     * by the name the form transmits.
     *
     * @returns {void}
     */
    #follow() {
        const form = document.getElementById(FORM_ID);
        if (form === null) {
            WexaLogger.error('TailorphonManager: the form was not found.');
            return;
        }
        const process = form.elements.namedItem(PROCESS_FIELD);
        if (process === null) {
            WexaLogger.error('TailorphonManager: the name of the process of the loading was not found.');
            return;
        }
        const fields = Object.fromEntries(new FormData(form));
        new SwappProcess(this.#intervalMs).follow(process.value, async () => this.submitFields(fields));
    }
}
