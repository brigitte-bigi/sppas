const wexa_statics_js = window.WEXA_JS_PATH;
const { WexaLogger } = await import(`${wexa_statics_js}/logger.js`);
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
const ID_CONFIRMATION_DIALOG = 'tailorphon_confirmation_dialog';
const ID_RESULT_DIALOG = 'tailorphon_result_dialog';
const ID_ACTION_BAR = 'tailorphon_action_bar';
const ID_ACTION_FORM = 'tailorphon_action_form';
const ID_PROGRESS = 'progress_section';
const PROCESS_FIELD = 'swapp_process';
const EVENT_NAME = 'event_name';
const DATA_DIALOG = 'dialog';
const DATA_FORM = 'form';

/**
 * This class says what the server refused or asks, shows what an action found, and follows the loading of a
 * dictionary.
 *
 * The page is written by the server, and an action of the user is sent by its
 * form, as a navigation. An action which leaves the page the same is sent
 * without reloading it: its button is named event_name, and what the server
 * answers is put in the page: the form of an action, in place of the former
 * one, or a dialog, which is opened. A second click on a button of the menu
 * hides what the first one showed, and sends nothing. A click on a functional
 * domain shows its actions, in place of the ones of another domain. What was refused, or what failed, is in the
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
     * Listen to the actions, open the dialog of the errors if it was filled in, or the one of the question
     * if there is one, and follow a loading which goes.
     *
     * @returns {void}
     */
    #start() {
        this.#attachDomains();
        this.#attachActions();

        const errorDlg = document.getElementById(ID_ERROR_DIALOG);
        if (errorDlg instanceof HTMLDialogElement && errorDlg.textContent.trim().length > 0) {
            this._dialog.open(ID_ERROR_DIALOG, true);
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
     * Attach the listeners to the form of an action.
     *
     * The key Enter, in a field, presses the first button of the form of the
     * page: it would be one of the menu. It presses the one of the action
     * instead.
     *
     * @param {HTMLElement} action - The form of the action.
     * @returns {void}
     */
    #attachForm(action) {
        action.addEventListener('keydown', (event) => {
            if (event.key === 'Enter' && event.target instanceof HTMLInputElement) {
                event.preventDefault();
                action.querySelector('button[type="submit"]').click();
            }
        });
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

        const fields = Object.fromEntries(new FormData(form));
        fields[EVENT_NAME] = button.value;
        const answered = await this.postEvents(fields);
        if (answered === undefined) {
            return;
        }
        if (DATA_FORM in answered) {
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
        const template = document.createElement('template');
        template.innerHTML = answered.trim();
        const shown = template.content.firstElementChild;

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
