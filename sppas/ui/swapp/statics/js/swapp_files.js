const wexa_statics_js = window.WEXA_JS_PATH;
const { WexaLogger } = await import(`${wexa_statics_js}/logger.js`);
import SwappManager from './swapp_manager.js';
import SwappDeposit from './swapp_deposit.js';
import { EVENT_OUT_OF_DATE } from './swapp_deposit.js';

/**
 * :filename: sppas.ui.swapp.statics.js.swapp_files.js
 * :author: Brigitte Bigi
 * :contact: contact@sppas.org
 * :summary: JS for the container of the provision of files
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
// Class: SwappFiles. Controls the container of the provision of files
// --------------------------------------------------------------------------

const DEPOSIT_CONTAINER_ID = 'files_deposit';
const FILES_INPUT_ID = 'files_input';
const FILES_BROWSE_ID = 'files_browse_button';
const FILES_WAITING_ID = 'files_waiting';
const FILES_ONE_EXPECTED_ID = 'files_one_expected';
const DROPZONE_CLASS = 'dropzone';
const TASK_DESIGNATE = 'designate';
const TASK_SEND = 'send';
const TASK_TAKE_BACK = 'take_back';
const TASK_TAKE_BACK_ALL = 'take_back_all';
const TASK_ONE_FILE = 'one_file';
const TASK_GIVE_UP = 'give_up';
const FIELD_TASK = 'task';
const FIELD_NAME = 'name';
const FIELD_SIZE = 'size';
const FIELD_FILE = 'upload_file';
const FIELD_CONTAINER = 'container';
const FIELD_FOLDER = 'deposit_folder';
const FIELD_FED = 'fed';
const FIELD_DEPOSITED = 'deposited';
const FIELD_LOST = 'lost';
const DRAGGED_OVER_CLASS = 'dragged-over';

/**
 * This class carries what a person composes, and sends it when she asks.
 *
 * The container of the provision of files is built by the server, and this
 * class does two things the server cannot do alone: it reads the name and
 * the size of a file the person designates, and it sends the bytes when she
 * sends. Nothing of a content leaves the browser before that moment.
 *
 * The page is never reloaded while she composes: the files she designated
 * are held here, by name, and a reload would lose them -- a browser gives
 * no content back once its page is gone. So every gesture posts its task,
 * the server answers the container it built, and that container replaces
 * the one which was shown.
 *
 * What shows until when the files stay on the server is started here. When
 * they were deleted, the container is asked for again, and each lost file the
 * page still holds is designated again: she presses the control which sends,
 * and nothing else.
 *
 * When the app asked for one file, choosing it is sending it: its name, its
 * size and its content travel together, as a navigation, and the server
 * answers the whole page.
 *
 * No text is written here: what is displayed comes from the server, which
 * is the only one knowing what is accepted and what was refused.
 *
 * handleSwappFilesOnLoad() has to be invoked **after** the DOM is loaded.
 *
 */
export default class SwappFiles extends SwappManager {

    /** The container the server built, the one which is shown. */
    #container;

    /** The files a person designated, by name, held until she sends. */
    #designated;

    /** The files which were sent, by name, held to be designated again if they are lost. */
    #sent;

    /** What shows until when the files stay on the server. */
    #deposit;

    /** The last gesture, fulfilled once the server answered it. */
    #gesture;

    // ------------------------------------------------------------------------
    // Constructor
    // ------------------------------------------------------------------------

    constructor() {
        super();
        this.#container = null;
        this.#designated = new Map();
        this.#sent = new Map();
        this.#deposit = new SwappDeposit();
        this.#gesture = Promise.resolve();
    }

    // ------------------------------------------------------------------------
    // Initialization
    // ------------------------------------------------------------------------

    /**
     * Register the listeners of the container once the DOM content is loaded.
     *
     * @returns {void}
     */
    handleSwappFilesOnLoad() {
        WexaLogger.debug('Attach the listeners of the provision of files');
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded',
                () => this.#onLoaded());
        } else {
            this.#onLoaded();
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Attach what a person does, and follow the end of the deposit folder.
     *
     * @returns {void}
     */
    #onLoaded() {
        this.#attachListeners();
        document.addEventListener(EVENT_OUT_OF_DATE,
            (event) => this.#inTurn(() => this.#onOutOfDate(event.detail.folder)));
        this.#deposit.handleSwappDepositOnLoad();
    }

    // ------------------------------------------------------------------------

    /**
     * Find the container and attach what a person does in it.
     *
     * It is called again after every answer of the server: the container is
     * a new node, so the listeners of the one before are gone with it.
     *
     * @returns {void}
     */
    #attachListeners() {
        this.#container = document.getElementById(DEPOSIT_CONTAINER_ID);
        if (this.#container === null) {
            console.error('SwappFiles: no container of the provision of files was found.');
            return;
        }

        const form = this.#container.querySelector('form');
        if (form === null) {
            console.error('SwappFiles: the container holds no form.');
            return;
        }
        form.addEventListener('submit', (event) => {
            event.preventDefault();
            this.#inTurn(() => this.#onFormSubmitted(event));
        });

        // A file dropped on a page is opened by the browser, which replaces
        // what the person was composing. It is refused on the whole
        // container, wherever it is dropped in it, and taken in only where
        // she gives contents.
        this.#container.addEventListener('dragover', (event) => event.preventDefault());
        this.#container.addEventListener('drop', (event) => event.preventDefault());

        // Where the files stand already on the machine, the person designates
        // a path and the server asks her for it: there is no field of files,
        // so a content is given nowhere and nothing is taken from a drop.
        const input = document.getElementById(FILES_INPUT_ID);
        if (input === null) {
            return;
        }
        input.addEventListener('change', () => this.#onFilesGiven(input.files));

        // The field is not drawn: the button is what opens the window of
        // the files, and a page without this script still has the label,
        // which the field answers to.
        const browse = document.getElementById(FILES_BROWSE_ID);
        if (browse !== null) {
            browse.addEventListener('click', () => input.click());
        }

        const dropzone = this.#container.querySelector('.' + DROPZONE_CLASS);
        if (dropzone !== null) {
            dropzone.addEventListener('dragover', (event) => this.#onDraggedOver(event, dropzone));
            dropzone.addEventListener('dragleave', () => dropzone.classList.remove(DRAGGED_OVER_CLASS));
            dropzone.addEventListener('drop', (event) => this.#onDropped(event, dropzone));
        }
    }

    // ------------------------------------------------------------------------
    // Private
    // ------------------------------------------------------------------------

    /**
     * Do one thing once the server answered the one before.
     *
     * A request transmits the record of the page, and its answer replaces it:
     * two of them at the same time would each lose what the other did. Any
     * answer may say that files were lost: they are designated again.
     *
     * @param {function(): Promise<void>} action - What has to be done.
     * @returns {Promise<void>}
     */
    #inTurn(action) {
        this.#gesture = this.#gesture
            .then(action)
            .then(() => this.#designateLostFiles())
            .catch((error) => console.error('SwappFiles:', error));
        return this.#gesture;
    }

    // ------------------------------------------------------------------------

    /**
     * Have the deposit folder given up, and the list say what was lost.
     *
     * @param {string} folder - The deposit folder whose files were deleted.
     * @returns {Promise<void>}
     */
    async #onOutOfDate(folder) {
        if (this.#container === null || this.#transmittedFields()[FIELD_FOLDER] !== folder) {
            return;
        }

        const posted = this.#transmittedFields();
        posted[FIELD_TASK] = TASK_GIVE_UP;
        await this.#post(posted);
    }

    // ------------------------------------------------------------------------

    /**
     * Designate again each file which was lost and which the page still holds.
     *
     * What the page does not hold any more stays in the list, which says that
     * it has to be given again. Nothing is sent: the person sends.
     *
     * @returns {Promise<void>}
     */
    async #designateLostFiles() {
        if (this.#container === null) {
            return;
        }

        const held = [];
        for (const name of JSON.parse(this.#transmittedFields()[FIELD_LOST])) {
            if (this.#sent.has(name) === true) {
                held.push(this.#sent.get(name));
                this.#sent.delete(name);
            }
        }
        await this.#onFilesDesignated(held);
    }

    // ------------------------------------------------------------------------

    /**
     * Answer what a person pressed in the container, and never reload.
     *
     * A button of the container carries its task by its name: it is posted
     * as it is, with what the page transmits, and the answer replaces the
     * container. The default was prevented because a reload would lose the
     * files which were designated.
     *
     * @param {SubmitEvent} event - The submission of the form of the container.
     * @returns {Promise<void>}
     */
    async #onFormSubmitted(event) {
        const pressed = event.submitter;
        if (pressed === null || pressed === undefined) {
            console.error('SwappFiles: the form was submitted by no control.');
            return;
        }

        if (pressed.name === TASK_SEND && this.#designated.size > 0) {
            await this.#sendDesignatedFiles();
            return;
        }

        // A file taken back is no longer held to be sent: its bytes do not
        // travel when the person sends the others. When all of them are taken
        // back, what was sent is still held: a file an app treated stays.
        if (pressed.name === TASK_TAKE_BACK) {
            this.#designated.delete(pressed.value);
            this.#sent.delete(pressed.value);
        } else if (pressed.name === TASK_TAKE_BACK_ALL) {
            this.#designated.clear();
        }

        const posted = this.#transmittedFields();
        posted[FIELD_TASK] = pressed.name;
        posted[pressed.name] = pressed.value;

        // Where the files stand already, the server waits for what is chosen
        // in the selection window: the page says so until it answers, and the
        // button which opens that window does not answer meanwhile, so that
        // only one window is opened. The answer replaces the container, with
        // what said it and the button; when nothing replaced it, both are
        // given back as they were.
        const waiting = document.getElementById(FILES_WAITING_ID);
        const waits = pressed.name === TASK_DESIGNATE && waiting !== null;
        if (waits === true) {
            waiting.hidden = false;
            pressed.disabled = true;
        }
        await this.#post(posted);
        if (waits === true) {
            waiting.hidden = true;
            pressed.disabled = false;
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Take in what a person gave: the one file the app asked for, or the files she composes.
     *
     * The field of files takes one file when the app asked for one.
     *
     * @param {FileList} files - What the person chose or dropped.
     * @returns {Promise<void>}
     */
    async #onFilesGiven(files) {
        const input = document.getElementById(FILES_INPUT_ID);
        if (input.multiple === true) {
            const given = Array.from(files);
            await this.#inTurn(() => this.#onFilesDesignated(given));
        } else {
            this.#sendOneFile(files);
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Send the one file the app asked for, as a navigation.
     *
     * Several files dropped together are refused: nothing travels, and the
     * page says that one file is expected.
     *
     * @param {FileList} files - What the person chose or dropped.
     * @returns {void}
     */
    #sendOneFile(files) {
        if (files.length === 0) {
            return;
        }

        const expected = document.getElementById(FILES_ONE_EXPECTED_ID);
        if (expected === null) {
            console.error('SwappFiles: what says that one file is expected was not found.');
            return;
        }
        expected.hidden = (files.length === 1);
        if (files.length > 1) {
            return;
        }

        const file = files[0];
        const posted = this.#transmittedFields();
        posted[FIELD_TASK] = TASK_ONE_FILE;
        posted[FIELD_NAME] = file.name;
        posted[FIELD_SIZE] = file.size.toString();
        posted[FIELD_FILE] = file;
        this.submitFields(posted);
    }

    // ------------------------------------------------------------------------

    /**
     * Hold the files a person designated, and have each of them answered.
     *
     * A name and a size travel, and nothing else: the bytes stay in the
     * browser until she sends. The files which were taken in are held here by
     * name, and what the server refuses is shown beside them.
     *
     * @param {File[]} files - What the person designated.
     * @returns {Promise<void>}
     */
    async #onFilesDesignated(files) {
        if (files.length === 0) {
            return;
        }

        for (const file of files) {
            const posted = this.#transmittedFields();
            posted[FIELD_TASK] = TASK_DESIGNATE;
            posted[FIELD_NAME] = file.name;
            posted[FIELD_SIZE] = file.size.toString();
            await this.#post(posted);

            // What was refused is not held, and does not take the place of
            // the file which bears its name.
            if (this.#waitsToBeSent(file.name) === true && this.#designated.has(file.name) === false) {
                this.#designated.set(file.name, file);
            }
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Return true if the record says that a file was taken in, and is not deposited.
     *
     * @param {string} name - Name of the file.
     * @returns {boolean}
     */
    #waitsToBeSent(name) {
        const transmitted = this.#transmittedFields();
        const isFed = JSON.parse(transmitted[FIELD_FED]).some((one) => one[0] === name);
        return isFed === true && JSON.parse(transmitted[FIELD_DEPOSITED]).includes(name) === false;
    }

    // ------------------------------------------------------------------------

    /**
     * Send the bytes of every file which was designated, one request each.
     *
     * One file per request, because the record travels with it and a request
     * carries one state: the server answers the container it built, which
     * says what was written and what was refused. A file which was not
     * deposited still waits to be sent.
     *
     * @returns {Promise<void>}
     */
    async #sendDesignatedFiles() {
        for (const [name, file] of this.#designated) {
            const posted = this.#transmittedFields();
            posted[FIELD_TASK] = TASK_SEND;
            posted[FIELD_NAME] = name;
            posted[FIELD_FILE] = file;
            await this.#post(posted);

            if (this.#waitsToBeSent(name) === false) {
                this.#designated.delete(name);
                this.#sent.set(name, file);
            }
        }
    }

    // ------------------------------------------------------------------------

    /**
     * Mark the dropzone while files are dragged over it.
     *
     * @param {DragEvent} event - The drag over the dropzone.
     * @param {HTMLElement} dropzone - The zone which is marked.
     * @returns {void}
     */
    #onDraggedOver(event, dropzone) {
        event.preventDefault();
        dropzone.classList.add(DRAGGED_OVER_CLASS);
    }

    // ------------------------------------------------------------------------

    /**
     * Take in the files which were dropped, as if they had been chosen.
     *
     * @param {DragEvent} event - The drop on the dropzone.
     * @param {HTMLElement} dropzone - The zone which was marked.
     * @returns {Promise<void>}
     */
    async #onDropped(event, dropzone) {
        event.preventDefault();
        dropzone.classList.remove(DRAGGED_OVER_CLASS);

        if (event.dataTransfer === null) {
            console.error('SwappFiles: the drop carried no file.');
            return;
        }
        await this.#onFilesGiven(event.dataTransfer.files);
    }

    // ------------------------------------------------------------------------

    /**
     * Return what the page transmits, as the hidden fields carry it.
     *
     * A request which lost them is a request which starts from nothing, and
     * the person would see her list vanish without having touched it.
     *
     * @returns {Object} One entry per hidden field of the container.
     */
    #transmittedFields() {
        const fields = {};
        const hidden = this.#container.querySelectorAll('input[type="hidden"]');
        for (const one of hidden) {
            fields[one.name] = one.value;
        }
        return fields;
    }

    // ------------------------------------------------------------------------

    /**
     * Post one task and replace the container by what the server answers.
     *
     * The task is posted to the page which holds the container: the root of
     * the server answers with the page it serves by default, which is another
     * application, and the task would be unknown there.
     *
     * @param {Object} posted - The task, and what it carries.
     * @returns {Promise<void>}
     */
    async #post(posted) {
        // What the server said is said by postEvents() of SwappManager, in
        // its dialog, and the container it wrote is put in the page all the same.
        const since = Date.now();
        const answered = await this.postEvents(posted);
        if (answered === null || answered === undefined) {
            console.error('SwappFiles: the server answered nothing.');
            return;
        }
        if (FIELD_CONTAINER in answered === false) {
            console.error('SwappFiles: the answer holds no container.', answered);
            return;
        }

        const place = this.#container.parentElement;
        this.#container.outerHTML = answered[FIELD_CONTAINER];
        this.#attachListeners();
        // The icons of what the server wrote are placed, as the ones of the page
        // were. The replaced node is out of the document, so what held it is
        // walked instead.
        if (place !== null && window.Wexa && window.Wexa.icons) {
            window.Wexa.icons.run(place);
        }
        this.#deposit.showInPage(since);
    }

    // ------------------------------------------------------------------------

    /**
     * Return the bytes of a file, encoded in base64.
     *
     * The bytes of a file are not text, and what a request carries is: the
     * encoding is what makes a content travel in the same entry as a name.
     *
     * @param {File} file - The file to be read.
     * @returns {Promise<string>} The content, without the prefix of the reader.
     */
    static #readAsBase64(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => {
                const read = reader.result;
                const separator = read.indexOf(',');
                if (separator === -1) {
                    reject(new Error('The reader answered no base64 content.'));
                    return;
                }
                resolve(read.substring(separator + 1));
            };
            reader.onerror = () => reject(reader.error);
            reader.readAsDataURL(file);
        });
    }
}
