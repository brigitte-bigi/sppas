/**
:filename: tests.js.fielderrorTest.js
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test file of the message of a field in error.

.. _This file is part of Whakerexa: https://github.com/brigitte-bigi/Whakerexa ,
.. on 2026-12-28.
    -------------------------------------------------------------------------

    Copyright (C) 2026 Brigitte Bigi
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

// instantiate unit tests class
let fielderror_tests = new UnitTest();


// -----------------------------------------------------------------------
// The message has the color and the sign of an error, which are the ones of
// the mode, and is not displayed without text.
// -----------------------------------------------------------------------

fielderror_tests.add_test(async () => {
    const response = await fetch('../../css/wexa.css', { cache: 'no-store' });
    const text = await response.text();

    const message = (text.split('\n    .field-error {')[1] || '').split('}')[0];
    UnitTest.assert_values_equals(true, message.includes(' color: var(--error-color);'),
        'fielderror_color_test');
    UnitTest.assert_values_equals(true, message.includes('background-image: var(--input-invalid-icon);'),
        'fielderror_sign_test');

    const empty = (text.split('\n    .field-error:empty {')[1] || '').split('}')[0];
    UnitTest.assert_values_equals('display: none;', empty.trim(), 'fielderror_empty_test');
});


// -----------------------------------------------------------------------
// In the documentation, each field in error names the message which says it.
// -----------------------------------------------------------------------

fielderror_tests.add_test(async () => {
    const response = await fetch('../../../docs/inputs.html', { cache: 'no-store' });
    const text = await response.text();
    const fields = [...text.matchAll(/<(?:input|select|textarea)[^>]*aria-invalid="true"[^>]*>/g)];

    UnitTest.assert_values_equals(true, fields.length > 0, 'fielderror_documented_test');

    const said = fields.filter(field => {
        const described = field[0].match(/aria-describedby="([^"]+)"/);
        return described !== null
            && new RegExp('<p id="' + described[1] + '" class="field-error">[^<]+</p>').test(text);
    });
    UnitTest.assert_values_equals(fields.length, said.length, 'fielderror_field_names_its_message_test');
});


// launch all unit tests added
fielderror_tests.launch_unit_test();
