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
const ID_PROGRESS = 'progress_section';
const PROCESS_FIELD = 'swapp_process';

/**
 * This class says what the server refused, and follows the loading of a dictionary.
 *
 * The page is written by the server, and every action of the user is sent by
 * its form, as a navigation. What was refused, or what failed, is in the
 * dialog of the errors: it is opened when it was filled in. While a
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
     * Open the dialog of the errors and follow the loading once the DOM content is loaded.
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
     * Open the dialog of the errors if it was filled in, and follow a loading which goes.
     *
     * @returns {void}
     */
    #start() {
        const errorDlg = document.getElementById(ID_ERROR_DIALOG);
        if (errorDlg instanceof HTMLDialogElement && errorDlg.textContent.trim().length > 0) {
            this._dialog.open(ID_ERROR_DIALOG, true);
        }

        if (document.getElementById(ID_PROGRESS) !== null) {
            this.#follow();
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
