/**
 :filename: statics.js.slides.help_dialog.js
 :author: Brigitte Bigi
 :contact: contact@sppas.org
 :summary: Help dialog for the Slides module — keyboard shortcuts reference.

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

import { DialogManager } from '../../dialog.js';
import { KeyboardController } from '../../keyboard.js';
import { AccessibilityManager } from '../../accessibility.js';
import SlidesKeyboard from './keyboard_controller.js';

const DIALOG_ID = 'slides-help-dialog';

/**
 * Help dialog listing keyboard shortcuts for the Slides module.
 * Delegates open/close/close-button behaviour to DialogManager.
 *
 * The list is written each time the dialog opens: it says the keys which are
 * answered, and a letter is not in the letterless mode of the page.
 */
export default class HelpDialog {

    constructor() {
        this._manager = new DialogManager();
        this._table = null;
        this._inject();
    }

    toggle() {
        const dialog = document.getElementById(DIALOG_ID);
        if (dialog && dialog.open) {
            this._manager.close(DIALOG_ID);
        } else {
            this._fillTable();
            this._manager.open(DIALOG_ID, true);
        }
    }

    // -----------------------------------------------------------------------
    // Private
    // -----------------------------------------------------------------------

    _inject() {
        if (document.getElementById(DIALOG_ID)) return;
        document.body.appendChild(this._build());
    }

    _build() {
        const dialog = document.createElement('dialog');
        dialog.id = DIALOG_ID;
        dialog.setAttribute('role', 'alertdialog');
        dialog.setAttribute('aria-label', 'Keyboard shortcuts');
        dialog.classList.add('tips', 'hidden-alert');

        const div = document.createElement('div');

        const h2 = document.createElement('h2');
        h2.textContent = 'Keyboard shortcuts';
        div.appendChild(h2);

        this._table = document.createElement('table');
        this._table.setAttribute('role', 'presentation');
        this._fillTable();
        div.appendChild(this._table);

        dialog.appendChild(div);
        return dialog;
    }

    /** A dialog written by the author has no table of ours, and is left as it is. */
    _fillTable() {
        if (this._table === null) return;

        const rows = this._answeredShortcuts().map(({ keys, label }) => {
            const tr = document.createElement('tr');

            const tdKeys = document.createElement('td');
            tdKeys.textContent = keys.map(k => this._keyLabel(k)).join(' / ');

            const tdLabel = document.createElement('td');
            tdLabel.textContent = label;

            tr.appendChild(tdKeys);
            tr.appendChild(tdLabel);
            return tr;
        });
        this._table.replaceChildren(...rows);
    }

    /** @returns {Array} The shortcuts, with the keys which are answered now. */
    _answeredShortcuts() {
        if (document.documentElement.classList.contains(AccessibilityManager.LETTERLESS_MODE) === false) {
            return SlidesKeyboard.SHORTCUTS;
        }

        return SlidesKeyboard.SHORTCUTS
            .map(({ keys, label }) => ({
                keys: keys.filter(key => KeyboardController.isCharacterKey(key) === false),
                label: label
            }))
            .filter(({ keys }) => keys.length > 0);
    }

    _keyLabel(key) {
        const map = {
            ArrowRight: '→', ArrowLeft: '←', ArrowUp: '↑', ArrowDown: '↓',
            PageUp: 'PgUp', PageDown: 'PgDn',
            Home: 'Home', End: 'End', Escape: 'Esc',
        };
        return map[key] ?? key;
    }
}
