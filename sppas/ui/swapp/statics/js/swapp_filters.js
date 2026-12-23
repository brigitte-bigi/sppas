const wexa_statics_js = window.WEXA_JS_PATH;
import SwappManager from './swapp_manager.js';
const { WexaLogger } = await import(`${wexa_statics_js}/logger.js`);

const ID_CONTAINER = 'filters_container';
const ID_FORM = 'filters_form';
const FIELD_PROPERTY = 'filters_property';
const DATA_FILTERS = 'filters';
const GROUP_SELECTOR = 'fieldset[data-property]';
const FOCUS_SELECTOR = '[data-focus]';

/**
 * :filename: sppas.ui.swapp.statics.js.swapp_filters.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: JS of the service of the filters: it sends its form and shows what the server answers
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
 * This class sends the form of the filters, and shows what the server answers.
 *
 * The form is sent without leaving the page, with the fields of the form of
 * the app. As long as the filters are being set, the app answers the container
 * of the service under the name "filters": it is put in place of the former
 * one. Once the filters are ready or canceled, it answers none: what is done
 * next belongs to the app, and is given as a function.
 *
 * A criterion is set in a dialog, which has its own form: the fields of the
 * form of the filters are sent with it, so that nothing the user gave is lost.
 *
 * What is done here without the server is to open and close these dialogs, and
 * to show the fields of the property which is chosen.
 *
 * The form is listened to where its events arrive: a container the app puts
 * in the page after it was loaded is handled as well.
 *
 * handleSwappFiltersOnLoad() has to be invoked **after** the DOM is loaded.
 *
 */
export default class SwappFilters extends SwappManager {

    /**
     * The identifier of the form of the app, null if it has none.
     * @type {string|null}
     */
    #formId;

    /**
     * What the app does with the answer, once the filters are ready or canceled.
     * @type {Function}
     */
    #ended;

    // ------------------------------------------------------------------------
    // Constructor
    // ------------------------------------------------------------------------

    /**
     * @param {string|null} formId - The identifier of the form of the app, null if it has none.
     * @param {Function} ended - What the app does with the answer, once the filters are ready or canceled.
     */
    constructor(formId, ended) {
        super();
        this.#formId = formId;
        this.#ended = ended;
    }

    // ------------------------------------------------------------------------
    // Initialization
    // ------------------------------------------------------------------------

    /**
     * Listen to the form of the filters once the DOM content is loaded.
     *
     * @returns {void}
     */
    handleSwappFiltersOnLoad() {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.#attachListeners());
        } else {
            this.#attachListeners();
        }
    }

    // ------------------------------------------------------------------------
    // Private
    // ------------------------------------------------------------------------

    /**
     * Listen to what the user does in the container of the service.
     *
     * @returns {void}
     */
    #attachListeners() {
        document.addEventListener('submit', (event) => {
            if (SwappFilters.#isInContainer(event.target) === true) {
                event.preventDefault();
                // The form of the filters has no submit button: the Enter key,
                // in one of its fields, does nothing.
                if (event.submitter !== null) {
                    this.#send(event.target, event.submitter);
                }
            }
        });
        document.addEventListener('click', (event) => {
            const button = event.target instanceof Element ? event.target.closest('button[type="button"]') : null;
            if (button !== null && SwappFilters.#isInContainer(button) === true) {
                this.#press(button);
            }
        });
        document.addEventListener('change', (event) => {
            if (SwappFilters.#isInContainer(event.target) === true && event.target.name === FIELD_PROPERTY) {
                SwappFilters.#showProperty(event.target);
            }
        });
    }

    // ------------------------------------------------------------------------

    /**
     * Do what a button asks: open a dialog, send a task, or close the dialog it is in.
     *
     * @param {HTMLButtonElement} button - A button which submits no form.
     * @returns {void}
     */
    #press(button) {
        if (button.getAttribute('aria-haspopup') === 'dialog') {
            SwappFilters.#open(document.getElementById(button.getAttribute('aria-controls')));
        } else if (button.name.length > 0) {
            this.#send(button.form, button);
        } else {
            button.closest('dialog').close();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Return true if an element is in the container of the service.
     *
     * @param {EventTarget} element - The element.
     * @returns {boolean}
     */
    static #isInContainer(element) {
        return element instanceof Element && element.closest('#' + ID_CONTAINER) !== null;
    }

    // ------------------------------------------------------------------------

    /**
     * Open a dialog, whose fields have the values the server gave.
     *
     * It is shown by the element itself: the DialogManager keeps the dialogs
     * it opened, and these ones are replaced with their container.
     *
     * @param {HTMLDialogElement} dialog - The dialog in which a criterion is set.
     * @returns {void}
     */
    static #open(dialog) {
        dialog.querySelector('form').reset();
        const chosen = dialog.querySelector(`input[name="${FIELD_PROPERTY}"]:checked`);
        if (chosen !== null) {
            SwappFilters.#showProperty(chosen);
        }
        dialog.showModal();
    }

    // ------------------------------------------------------------------------

    /**
     * Show the fields of a property, and hide the ones of the others.
     *
     * @param {HTMLInputElement} input - The choice of the property.
     * @returns {void}
     */
    static #showProperty(input) {
        for (const group of input.form.querySelectorAll(GROUP_SELECTOR)) {
            group.hidden = (group.dataset.property !== input.value);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Send the task of a button with the fields of the forms, and show what the server answers.
     *
     * @param {HTMLFormElement} form - The form the button belongs to.
     * @param {HTMLButtonElement} button - The button of the task.
     * @returns {Promise<void>}
     */
    async #send(form, button) {
        const fields = {};
        if (this.#formId !== null) {
            const appForm = document.getElementById(this.#formId);
            if (appForm instanceof HTMLFormElement) {
                Object.assign(fields, Object.fromEntries(new FormData(appForm)));
            } else {
                WexaLogger.error(`SwappFilters: the form ${this.#formId} was not found.`);
            }
        }
        Object.assign(fields, Object.fromEntries(new FormData(document.getElementById(ID_FORM))));
        Object.assign(fields, Object.fromEntries(new FormData(form)));
        fields[button.name] = button.value;

        const answered = await this.postEvents(fields);
        if (answered === null || answered === undefined) {
            WexaLogger.error('SwappFilters: the server answered nothing.');
            return;
        }
        if (DATA_FILTERS in answered) {
            SwappFilters.#place(answered[DATA_FILTERS]);
        } else {
            await this.#ended(answered);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Put a container in place of the former one, and give the focus where the server says.
     *
     * The button which was used is replaced: its focus would be lost. When a
     * value was refused in a dialog, this dialog is opened again.
     *
     * @param {string} container - The container, in HTML.
     * @returns {void}
     */
    static #place(container) {
        document.getElementById(ID_CONTAINER).outerHTML = container;
        const placed = document.getElementById(ID_CONTAINER);
        if (window.Wexa && window.Wexa.icons) {
            window.Wexa.icons.run(placed);
        }
        const focused = placed.querySelector(FOCUS_SELECTOR);
        if (focused !== null) {
            const dialog = focused.closest('dialog');
            if (dialog !== null) {
                dialog.showModal();
            }
            focused.focus();
        }
    }

}
