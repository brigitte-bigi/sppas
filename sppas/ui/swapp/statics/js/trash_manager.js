const wexa_statics_js = window.WEXA_JS_PATH;
const { WexaLogger } = await import(`${wexa_statics_js}/logger.js`);
const { SortaTable } = await import(`${wexa_statics_js}/extras/sortatable.js`);
import SwappManager from './swapp_manager.js';
import SwappProcess from './swapp_process.js';

/**
 * :filename: sppas.ui.swapp.statics.js.trash_manager.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: JS for the page trash.html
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

const ID_TABLE = 'trash_table';
const ID_ERROR_DIALOG = 'error_dialog';
const ID_PROGRESS = 'progress_section';
const EVENT_BAKE = 'event_bake';
const TASK_EMPTIED = 'handle_trash_emptied';
const PROCESS_FIELD = 'swapp_process';

// --------------------------------------------------------------------------
// Class: TrashManager. Controls the page trash.html
// --------------------------------------------------------------------------

/**
 * This class makes the table of *trash.html* sortable, opens the dialog of
 * the errors if the server filled it in, and follows the process which is
 * emptying the trash.
 *
 * handleTrashManagerOnLoad() has to be invoked **after** the DOM is loaded.
 *
 */
export default class TrashManager extends SwappManager {

    /** How often the page asks where the process stands, in milliseconds. */
    #intervalMs;

    // ------------------------------------------------------------------------
    // Constructor
    // ------------------------------------------------------------------------

    /**
     * @param {number} intervalMs - How often the page asks where the process stands, in milliseconds.
     */
    constructor(intervalMs) {
        super();
        this.#intervalMs = intervalMs;
    }

    // ------------------------------------------------------------------------
    // Initialization
    // ------------------------------------------------------------------------

    /**
     * Start the page once the DOM content is loaded.
     *
     * @returns {void}
     */
    handleTrashManagerOnLoad() {
        WexaLogger.debug('Start the manager of the trash');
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
     * Attach the sort of the table, open the dialog of the errors if it was filled in, and follow the process.
     *
     * Served by a web service, the page holds none of them.
     *
     * @returns {void}
     */
    #start() {
        if (document.getElementById(ID_TABLE) !== null) {
            const sortatable = new SortaTable(ID_TABLE);
            sortatable.attachSortListeners();
        }

        const dialog = document.getElementById(ID_ERROR_DIALOG);
        if (dialog instanceof HTMLDialogElement && dialog.textContent.trim().length > 0) {
            this._dialog.open(ID_ERROR_DIALOG, true);
        }

        if (document.getElementById(ID_PROGRESS) !== null) {
            this.#follow();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Follow the process until it has ended, then ask for the page of what the trash contains.
     *
     * @returns {void}
     */
    #follow() {
        const process = document.querySelector(`input[name="${PROCESS_FIELD}"]`);
        if (process === null) {
            WexaLogger.error('TrashManager: the name of the process which empties the trash was not found.');
            return;
        }
        const fields = {};
        fields[EVENT_BAKE] = TASK_EMPTIED;
        fields[PROCESS_FIELD] = process.value;
        new SwappProcess(this.#intervalMs).follow(process.value, async () => this.submitFields(fields));
    }
}
