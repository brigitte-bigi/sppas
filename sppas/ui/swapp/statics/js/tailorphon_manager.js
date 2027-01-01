const wexa_statics_js = window.WEXA_JS_PATH;
const { WexaLogger } = await import(`${wexa_statics_js}/logger.js`);
const { KeyPiano } = await import(`${wexa_statics_js}/extras/keypiano/keypiano.js`);
import SwappManager from './swapp_manager.js';
import SwappProgressDialog from './swapp_progress_dialog.js';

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
 *     Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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
const ID_CRITERIA = 'tailorphon_criteria';
const ID_DICTIONARY = 'tailorphon_dictionary_table';
const ID_FOOTER = 'tailorphon_dictionary_footer';
const ID_FILES_PANEL = 'tailorphon_files_panel';
const ID_IMPORT_PANEL = 'tailorphon_import_panel';
const ID_IMPORT_SOURCE = 'tailorphon_import_source';
const ID_IMPORT_SPPAS = 'tailorphon_import_choice_sppas';
const ID_IMPORT_NEW = 'tailorphon_import_choice_new';
const ID_IMPORT_LANGUAGE = 'tailorphon_import_language';
const ID_IMPORT_CODE = 'tailorphon_import_code';
const ID_IMPORT_STATE = 'tailorphon_import_state';
const ID_IMPORT_BUTTON = 'tailorphon_import_button';
const ID_CREATE_PANEL = 'tailorphon_create_panel';
const ID_CREATE_CHOICE = 'tailorphon_create_choice';
const ID_CREATE_LANGUAGE_FIELD = 'tailorphon_create_language_field';
const ID_CREATE_SECOND_LANGUAGE_FIELD = 'tailorphon_create_second_language_field';
const SOURCE_CORPUS = 'corpus';
const SOURCE_LANGUAGE = 'language';
const SOURCE_TWO_LANGUAGES = 'two_languages';
const TASK_SAVE = 'save';
const TASK_SAVE_AS = 'save_as';
const EVENT_NAME = 'event_name';
const EVENT_BAKE = 'event_bake';
const DATA_DIALOG = 'dialog';
const DATA_FORM = 'form';
const DATA_ROWS = 'rows';
const DATA_RELEVANT = 'relevant';
const DATA_FOOTER = 'footer';
const DATA_PROGRESS = 'progress';
const DATA_TABLE = 'table';
const DATA_RECORD = 'record';
const DATA_PAGE = 'page';
const FIELD_ASKING_TASK = 'tailorphon_asking_task';

/**
 * This class says what the server refused or asks, shows what an action found, and follows a long
 * process.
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
 * field of the language which is not the one of the choice is disabled, and so is the button until a language is
 * given. What was refused, or what failed, is in the
 * dialog of the errors: it is opened when it was filled in. The dialog which
 * asks a question is opened when the server wrote it: its buttons send the
 * answer, and closing it answers nothing, so nothing is replaced. When the
 * question was answered without the page, so is its answer. An action which
 * is a long process is answered with its progress, which is shown in the
 * modal dialog of the long processes of swapp; once the process has ended,
 * what it gave is asked for with the fields of the form, among them the event
 * this dialog holds: it is put in the page, or it is the page. When a file
 * is to be downloaded, the server says to ask for the whole page: it holds
 * the link to the file, and the dialog of the result which was saved, if any.
 *
 * handleTailorphonManagerOnLoad() has to be invoked **after** the DOM is loaded.
 *
 */
export default class TailorphonManager extends SwappManager {

    // ------------------------------------------------------------------------
    // Initialization
    // ------------------------------------------------------------------------

    /**
     * Open the dialog the server filled in and follow the process once the DOM content is loaded.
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
     * Listen to the actions, open the dialog of a result if there is one, the one of the errors or the one of
     * the information if it was filled in, and follow a process which goes.
     *
     * @returns {void}
     */
    #start() {
        this.#attachDomains();
        this.#attachActions();
        this.#attachImport();

        const result = document.getElementById(ID_RESULT_DIALOG);
        if (result !== null) {
            this.#attachResult(result);
            this._dialog.open(ID_RESULT_DIALOG, true);
        }
        for (const id of [ID_ERROR_DIALOG, ID_INFO_DIALOG]) {
            const dialog = document.getElementById(id);
            if (dialog instanceof HTMLDialogElement && dialog.textContent.trim().length > 0) {
                this._dialog.open(id, true);
            }
        }

        // A page asked for while a process goes follows it.
        const progress = new SwappProgressDialog();
        if (progress.isShown() === true) {
            this.#follow(document.getElementById(FORM_ID), progress);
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
     * Attach the listeners to the form of the page, to the action to create a dictionary, and to the form of the
     * action asked for, if there is one.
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

        for (const id of [ID_CREATE_PANEL, ID_CRITERIA, ID_ACTION_FORM]) {
            const action = document.getElementById(id);
            if (action !== null) {
                this.#attachForm(action);
            }
        }
        this.#attachCreate();
    }

    // ------------------------------------------------------------------------

    /**
     * Attach the listener to the choice of what a dictionary is created from.
     *
     * @returns {void}
     */
    #attachCreate() {
        const choice = document.getElementById(ID_CREATE_CHOICE);
        if (choice === null) {
            return;
        }
        choice.addEventListener('change', () => this.#updateCreate(choice));
        this.#updateCreate(choice);
    }

    // ------------------------------------------------------------------------

    /**
     * Show the languages a dictionary is created from only when the choice requires them.
     *
     * @param {HTMLSelectElement} choice - What the dictionary is created from.
     * @returns {void}
     */
    #updateCreate(choice) {
        const isMerged = choice.value === SOURCE_TWO_LANGUAGES;
        const isCopied = choice.value === SOURCE_LANGUAGE;
        document.getElementById(ID_CREATE_LANGUAGE_FIELD).hidden = isCopied === false && isMerged === false;
        document.getElementById(ID_CREATE_SECOND_LANGUAGE_FIELD).hidden = isMerged === false;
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

        for (const id of [ID_IMPORT_SOURCE, ID_IMPORT_SPPAS, ID_IMPORT_NEW]) {
            document.getElementById(id).addEventListener('change', () => this.#updateImport());
        }
        for (const id of [ID_IMPORT_LANGUAGE, ID_IMPORT_CODE]) {
            document.getElementById(id).addEventListener('input', () => this.#updateImport());
        }
        this.#updateImport();
    }

    // ------------------------------------------------------------------------

    /**
     * Enable the field of the language which is the choice, one of SPPAS or a new one, and disable the other.
     *
     * The button is disabled until the language is given, and the page says why.
     * When a window chooses the file of a dictionary, the section of the files
     * is shown only for a corpus, and the button then loads its files.
     *
     * @returns {void}
     */
    #updateImport() {
        const isNew = document.getElementById(ID_IMPORT_NEW).checked;
        const language = document.getElementById(ID_IMPORT_LANGUAGE);
        const code = document.getElementById(ID_IMPORT_CODE);
        language.disabled = isNew === true;
        code.disabled = isNew === false;

        let hasLanguage = language.value.length > 0;
        if (isNew === true) {
            hasLanguage = code.value.trim().length > 0;
        }
        const button = document.getElementById(ID_IMPORT_BUTTON);
        button.disabled = hasLanguage === false;
        if (button.dataset.window !== undefined) {
            const isCorpus = document.getElementById(ID_IMPORT_SOURCE).value === SOURCE_CORPUS;
            const isHidden = document.getElementById(ID_IMPORT_PANEL).hidden;
            document.getElementById(ID_FILES_PANEL).hidden = isHidden === true || isCorpus === false;
            button.textContent = isCorpus === true ? button.dataset.section : button.dataset.window;
        }
        if (hasLanguage === true) {
            button.removeAttribute('aria-describedby');
        } else {
            button.setAttribute('aria-describedby', ID_IMPORT_STATE);
        }
        document.getElementById(ID_IMPORT_STATE).hidden = hasLanguage === true;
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
     * When what had the focus is now disabled, the first field which is not takes it.
     *
     * @param {string} answered - The form, in HTML.
     * @returns {void}
     */
    #replaceForm(answered) {
        const shown = this.#createPart(answered);
        const former = document.getElementById(shown.id);
        if (former === null) {
            return;
        }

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
            let next = document.getElementById(focused);
            if (next !== null && next.disabled === true) {
                next = shown.querySelector('input:not([disabled]), select:not([disabled])');
            }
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
     * Create a form, or a dialog, the server answered.
     *
     * @param {string} answered - The form or the dialog, in HTML.
     * @returns {HTMLElement} The form or the dialog, which is not in the page yet.
     */
    #createPart(answered) {
        const template = document.createElement('template');
        template.innerHTML = answered.trim();

        return template.content.firstElementChild;
    }

    // ------------------------------------------------------------------------

    /**
     * Send an action which leaves the page the same, and show what the server answers.
     *
     * The button of a part of the page which is shown hides it, and sends
     * nothing. Any other action is a navigation, which the browser does. The
     * button to import a dictionary is disabled while the server answers: the
     * window which chooses the file is open. The form which asks for the file
     * of an imported dictionary is taken out of the page once this dictionary
     * is saved, and the button to save it takes the focus.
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

        const isImporting = button.id === ID_IMPORT_BUTTON;
        if (isImporting === true) {
            button.disabled = true;
        }
        const answered = await this.#sendTask(form, button.value);
        if (isImporting === true) {
            this.#updateImport();
            button.focus();
        }
        if (answered === undefined) {
            return;
        }
        if (DATA_ROWS in answered) {
            this.#showChanged(form, answered);
        } else if (DATA_FORM in answered) {
            this.#showForm(form, button, answered[DATA_FORM]);
        } else if (button.value === TASK_SAVE_AS && DATA_FOOTER in answered) {
            this.#hideForms(form);
            form.querySelector(`button[value="${TASK_SAVE}"]`).focus();
        }
        await this.#showAnswered(form, answered);
    }

    // ------------------------------------------------------------------------

    /**
     * Follow the process the server started, if it did, or show the dialog it answered.
     *
     * @param {HTMLFormElement} form - The form which carries the record of Tailorphon.
     * @param {Object} answered - What the server answered.
     * @returns {Promise<void>}
     */
    async #showAnswered(form, answered) {
        const progress = new SwappProgressDialog();
        if (DATA_PROGRESS in answered && progress.place(answered[DATA_PROGRESS]) === true) {
            this.#keepRecord(form, answered[DATA_RECORD]);
            await this.#follow(form, progress);
        } else {
            this.#showSaid(form, answered);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Show the dialog the server answered, if there is one, and the footer which comes with it.
     *
     * The whole page is asked for instead when the server says so.
     *
     * @param {HTMLFormElement} form - The form which carries the record of Tailorphon.
     * @param {Object} answered - What the server answered.
     * @returns {void}
     */
    #showSaid(form, answered) {
        if (DATA_PAGE in answered) {
            this.submitFields({ ...Object.fromEntries(new FormData(form)), ...answered[DATA_PAGE] });
        } else if (DATA_DIALOG in answered) {
            if (DATA_FOOTER in answered) {
                this.#replaceFooter(answered[DATA_FOOTER]);
            }
            this.#showDialog(form, answered[DATA_DIALOG]);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Hide the forms the page shows, and what the buttons of the menu show.
     *
     * The form of an action on the dictionary is taken out of the page: it is
     * there only when the user asks for it. The section of the criteria stays
     * in the page, hidden.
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
        const criteria = document.getElementById(ID_CRITERIA);
        if (criteria !== null) {
            criteria.hidden = true;
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Put a form the server answered at its place in the page, in place of the former one.
     *
     * The form to open a dictionary, the one to create a dictionary and the
     * section of the criteria have their place in the page, hidden. The form
     * of another action on the dictionary stands just above these actions.
     *
     * @param {HTMLFormElement} form - The form which holds the buttons of the menu.
     * @param {HTMLButtonElement} button - The button which asked for the form.
     * @param {string} answered - The form, in HTML.
     * @returns {void}
     */
    #showForm(form, button, answered) {
        const shown = this.#createPart(answered);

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
        if (shown.id === ID_CREATE_PANEL) {
            this.#attachCreate();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Put a dialog the server answered in the page, in place of the former one, and open it.
     *
     * It is the one of a result, the one of the information, or the one of a
     * question, whose answer is sent without reloading the page.
     *
     * @param {HTMLFormElement} form - The form after which the dialog is put.
     * @param {string} answered - The dialog, in HTML.
     * @returns {void}
     */
    #showDialog(form, answered) {
        const shown = this.#createPart(answered);
        const former = document.getElementById(shown.id);
        if (former !== null) {
            former.remove();
        }
        form.after(shown);

        if (shown.id === ID_CONFIRMATION_DIALOG) {
            for (const button of shown.querySelectorAll('button[type="submit"]')) {
                button.addEventListener('click', (event) => {
                    event.preventDefault();
                    this.#answer(form, button);
                });
            }
        } else if (shown.id === ID_RESULT_DIALOG) {
            this.#attachResult(shown);
        }
        this._dialog.open(shown.id, true);
    }

    // ------------------------------------------------------------------------

    /**
     * Attach the listeners to the dialog of a result.
     *
     * It has a group of fields to save the result, and another one to create a
     * dictionary with it. The key Enter, in a field, presses the button of its
     * own group.
     *
     * @param {HTMLElement} dialog - The dialog of the result.
     * @returns {void}
     */
    #attachResult(dialog) {
        for (const group of dialog.querySelectorAll('fieldset')) {
            this.#attachForm(group);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Send the answer to a question, with the task which asked it, and show what the server answers.
     *
     * It can be the rows of a token: the one which is restored once the user
     * chose what to do with its pronunciations.
     *
     * @param {HTMLFormElement} form - The form which carries the record of Tailorphon.
     * @param {HTMLButtonElement} button - The button of the answer.
     * @returns {Promise<void>}
     */
    async #answer(form, button) {
        const fields = Object.fromEntries(new FormData(form));
        fields[button.name] = button.value;
        fields[EVENT_NAME] = fields[FIELD_ASKING_TASK];
        this._dialog.close(ID_CONFIRMATION_DIALOG);
        document.getElementById(ID_CONFIRMATION_DIALOG).remove();

        const answered = await this.postEvents(fields);
        if (answered !== undefined) {
            if (DATA_ROWS in answered) {
                this.#showChanged(form, answered);
            }
            await this.#showAnswered(form, answered);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Put the footer of the dictionary in place of the former one.
     *
     * @param {string} answered - The footer, in HTML.
     * @returns {void}
     */
    #replaceFooter(answered) {
        const footer = document.getElementById(ID_FOOTER);
        if (footer !== null) {
            footer.outerHTML = answered.trim();
        }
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
            const body = table.tBodies[0];
            this.#removeRows(body, answered[DATA_ROWS]);
            for (const changed of answered[DATA_ROWS]) {
                if (changed.rows.length > 0) {
                    this.#replaceRows(body, changed);
                }
            }
        }

        for (const part of [form, document.getElementById(ID_ACTION_BAR)]) {
            for (const button of part.querySelectorAll('button[type="submit"]')) {
                button.disabled = answered[DATA_RELEVANT].includes(button.value) === false;
            }
        }

        this.#replaceFooter(answered[DATA_FOOTER]);

        if (DATA_FORM in answered) {
            this.#replaceForm(answered[DATA_FORM]);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Remove the rows of the tokens which are no longer in the dictionary.
     *
     * The table is read once, whatever the number of removed tokens.
     *
     * @param {HTMLTableSectionElement} body - The body of the table of the dictionary.
     * @param {Object[]} answered - The tokens which changed: a removed one has no row.
     * @returns {void}
     */
    #removeRows(body, answered) {
        const removed = new Set();
        for (const changed of answered) {
            if (changed.rows.length === 0) {
                removed.add(changed.token);
            }
        }
        for (const row of Array.from(body.rows)) {
            if (removed.has(row.cells[0].textContent) === true) {
                row.remove();
            }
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
     * Have the page transmit what the server answered from then on, in the fields of its form.
     *
     * @param {HTMLFormElement} form - The form which carries the record of Tailorphon.
     * @param {Object} record - The values, by name of field.
     * @returns {void}
     */
    #keepRecord(form, record) {
        for (const [name, value] of Object.entries(record)) {
            let field = form.elements.namedItem(name);
            if (field === null) {
                field = document.createElement('input');
                field.type = 'hidden';
                field.name = name;
                form.appendChild(field);
            }
            field.value = value;
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Show the progress of a process until it has ended, then ask for what it gave.
     *
     * It is asked for with the fields of the form. The dialog of the progress
     * holds the event: the whole page is asked for, or what is put in this
     * one. The table, or what was removed of it, is updated before this dialog is closed. What is
     * said is said after: the focus is then back where the user put it, and
     * closing what is said gives it back there.
     *
     * @param {HTMLFormElement} form - The form which carries the record of Tailorphon.
     * @param {SwappProgressDialog} progress - The dialog of the progress, which the page holds.
     * @returns {Promise<void>}
     */
    async #follow(form, progress) {
        let answered = {};
        await progress.follow(async () => {
            const fields = Object.fromEntries(new FormData(form));
            if (EVENT_BAKE in fields) {
                this.submitFields(fields);
                return false;
            }
            const given = await this.postEvents(fields);
            if (given !== undefined) {
                answered = given;
                this.#showTable(form, answered);
                if (DATA_ROWS in answered) {
                    this.#showChanged(form, answered);
                }
            }
            return true;
        });
        this.#showSaid(form, answered);
    }

    // ------------------------------------------------------------------------

    /**
     * Put the table of the dictionary the server answered, if there is one, in place of the former one.
     *
     * @param {HTMLFormElement} form - The form which carries the record of Tailorphon.
     * @param {Object} answered - What the server answered.
     * @returns {void}
     */
    #showTable(form, answered) {
        if (DATA_TABLE in answered) {
            this.#keepRecord(form, answered[DATA_RECORD]);
            document.getElementById(ID_DICTIONARY).outerHTML = answered[DATA_TABLE].trim();
        }
    }
}
