/**
:filename: tests.js.loaderTest.js
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test file of the loader.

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
let loader_tests = new UnitTest();


/**
 * Run the loader in a page read from a disk, whose bundle is loaded at once.
 *
 * The loader is given a document and a window of its own, so that the page of
 * the tests is not touched.
 *
 * @param text {String} The content of wexa.loader.js.
 * @param state {String} The state of the document when the bundle is loaded.
 * @returns {Object} What was started: before and after the document is read.
 */
function loader_run(text, state) {
    const started = [];
    const waiting = [];

    const page = {
        readyState: state,
        baseURI: 'file:///index.html',
        querySelector: () => ({
            getAttribute: name => name === 'data-base' ? 'wexa_statics/' : null
        }),
        addEventListener: (name, func) => {
            if (name === 'DOMContentLoaded') {
                waiting.push(func);
            }
        },
        createElement: () => ({
            addEventListener(name, func) {
                if (name === 'load') {
                    this.loaded = func;
                }
            }
        }),
        head: { appendChild: script => script.loaded() }
    };

    const browser = {
        location: { protocol: 'file:' },
        addEventListener: () => {},
        bootPage: () => started.push('page'),
        Wexa: {
            icons: { run: () => started.push('icons') },
            IconSet: class {}
        }
    };

    new Function('document', 'window', text)(page, browser);
    const before = started.join();

    page.readyState = 'interactive';
    waiting.forEach(func => func());

    return { before: before, after: started.join() };
}


// -----------------------------------------------------------------------
// The icons are searched once the document is read: searched before, the ones
// which are not read yet would never be drawn.
// -----------------------------------------------------------------------

loader_tests.add_test(async () => {
    const response = await fetch('../wexa.loader.js', { cache: 'no-store' });
    const text = await response.text();

    const reading = loader_run(text, 'loading');
    UnitTest.assert_values_equals('', reading.before, 'loader_waits_for_the_document_test');
    UnitTest.assert_values_equals('icons,page', reading.after, 'loader_starts_when_it_is_read_test');

    const read = loader_run(text, 'interactive');
    UnitTest.assert_values_equals('icons,page', read.before, 'loader_does_not_wait_if_it_is_read_test');
    UnitTest.assert_values_equals('icons,page', read.after, 'loader_starts_once_test');
});


// launch all unit tests added
loader_tests.launch_unit_test();
