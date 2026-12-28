import { BaseManager } from './transport/base_manager.js';
import { OnLoadManager } from './dom-loader.js';
import { icons } from './customize/icons.js';

/**
:filename: statics.js.accessibility.js
:author: Brigitte Bigi
:contributor: Florian Lopitaux
:contact: contact@sppas.org
:summary: A class to manage the dark, contrast, enhanced, motionless and letterless modes of a page.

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

/**
 * Manage the dark, contrast, enhanced, motionless and letterless modes of a web application.
 *
 * The AccessibilityManager controls five orthogonal binary modes:
 *   - dark mode: light (default) or dark, toggled with switchDarkScheme().
 *   - contrast mode: normal (default) or high-contrast, toggled with switchContrastScheme().
 *   - enhanced mode: normal (default) or enhanced colors, toggled with switchEnhancedScheme().
 *   - motionless mode: normal (default) or without motion, toggled with switchMotionlessScheme().
 *   - letterless mode: normal (default) or without the shortcuts made of one letter or one sign,
 *     toggled with switchLetterlessScheme().
 *
 * CSS themes (wexa_theme_*.css) are loaded statically and are not managed here.
 * This class only applies the five mode classes to <body>, propagates them via
 * URL parameters across pages, and synchronizes state with the server.
 *
 * @example
 * Wexa.accessibility.switchDarkScheme();       // toggle dark mode
 * Wexa.accessibility.switchContrastScheme();   // toggle contrast mode
 * Wexa.accessibility.switchEnhancedScheme();   // toggle enhanced mode
 * Wexa.accessibility.switchMotionlessScheme(); // toggle motionless mode
 * Wexa.accessibility.switchLetterlessScheme(); // toggle letterless mode
 */
export class AccessibilityManager extends BaseManager {

    // -----------------------------------------------------------------------
    // FIELDS
    // -----------------------------------------------------------------------

    #activatedDark;
    #activatedContrast;
    #activatedEnhanced;
    #activatedMotionless;
    #activatedLetterless;
    #darkModeSuspendedForPaper;

    // -----------------------------------------------------------------------
    // CONSTRUCTOR
    // -----------------------------------------------------------------------

    /**
    * Create a new AccessibilityManager instance.
    *
    * Initializes the modes to their default (inactive) state and registers
    * three onload functions: class restoration from URL, link customization,
    * and form submit customization.
    *
    * @constructor
    * @returns {AccessibilityManager}
    */
    constructor() {
        super();
        this.#activatedDark = "";
        this.#activatedContrast = "";
        this.#activatedEnhanced = "";
        this.#activatedMotionless = "";
        this.#activatedLetterless = "";
        this.#darkModeSuspendedForPaper = false;

        OnLoadManager.addLoadFunction(this.#loadBodyClasses.bind(this));
        OnLoadManager.addLoadFunction(this.#setAllLinksCustom.bind(this));
        OnLoadManager.addLoadFunction(this.#setSubmitCustom.bind(this));
        OnLoadManager.addLoadFunction(this.#injectButtonIcons.bind(this));

        // Paper is light. Held here rather than in every stylesheet, so that a
        // theme never has to know that printing exists.
        window.addEventListener('beforeprint', this.#leaveDarkModeForPaper.bind(this));
        window.addEventListener('afterprint', this.#restoreDarkModeAfterPaper.bind(this));
    }

    // -----------------------------------------------------------------------
    // STATIC CONSTANTS
    // -----------------------------------------------------------------------

    static get DARK_MODE()                 { return "dark"; }
    static get CONTRAST_MODE()             { return "contrast"; }
    static get ENHANCED_MODE()             { return "enhanced"; }
    static get MOTIONLESS_MODE()           { return "motionless"; }
    static get LETTERLESS_MODE()           { return "letterless"; }
    static get DARK_PARAMETER_NAME()       { return "wexa_dark"; }
    static get CONTRAST_PARAMETER_NAME()   { return "wexa_contrast"; }
    static get ENHANCED_PARAMETER_NAME()   { return "wexa_enhanced"; }
    static get MOTIONLESS_PARAMETER_NAME() { return "wexa_motionless"; }
    static get LETTERLESS_PARAMETER_NAME() { return "wexa_letterless"; }

    // -----------------------------------------------------------------------
    // GETTERS
    // -----------------------------------------------------------------------

    /**
     * The currently active dark mode class, or "" when light (default).
     * @returns {string}
     */
    get activatedDarkMode() {
        return this.#activatedDark;
    }

    // -----------------------------------------------------------------------

    /**
     * The currently active contrast mode class, or "" when normal (default).
     * @returns {string}
     */
    get activatedContrastMode() {
        return this.#activatedContrast;
    }

    // -----------------------------------------------------------------------

    /**
     * The currently active enhanced mode class, or "" when normal (default).
     * @returns {string}
     */
    get activatedEnhancedMode() {
        return this.#activatedEnhanced;
    }

    // -----------------------------------------------------------------------

    /**
     * The currently active motionless mode class, or "" when normal (default).
     * @returns {string}
     */
    get activatedMotionlessMode() {
        return this.#activatedMotionless;
    }

    // -----------------------------------------------------------------------

    /**
     * The currently active letterless mode class, or "" when normal (default).
     * @returns {string}
     */
    get activatedLetterlessMode() {
        return this.#activatedLetterless;
    }

    // -----------------------------------------------------------------------
    // PUBLIC METHODS
    // -----------------------------------------------------------------------

    /**
    * Toggle between light (default) and dark mode.
    *
    * Adds or removes the "dark" class on <body>, updates the dark mode
    * button state, and notifies the server via a POST event.
    *
    * @async
    * @returns {Promise<void>}
    */
    async switchDarkScheme() {
        if (this.#activatedDark === "") {
            this.#activatedDark = AccessibilityManager.DARK_MODE;
            document.documentElement.classList.add(AccessibilityManager.DARK_MODE);
        } else {
            this.#activatedDark = "";
            document.documentElement.classList.remove(AccessibilityManager.DARK_MODE);
        }

        this.#updateButtonState('btn-dark');
        this.#updateUrl();
        await this.postEvents({"accessibility_dark": this.#activatedDark});
    }

    // -----------------------------------------------------------------------

    /**
     * Toggle between normal (default) and high-contrast mode.
     *
     * Adds or removes the "contrast" class on <body>, updates the contrast
     * button state, and notifies the server via a POST event.
     *
     * @async
     * @returns {Promise<void>}
     */
    async switchContrastScheme() {
        if (this.#activatedContrast === "") {
            this.#activatedContrast = AccessibilityManager.CONTRAST_MODE;
            document.documentElement.classList.add(AccessibilityManager.CONTRAST_MODE);
        } else {
            this.#activatedContrast = "";
            document.documentElement.classList.remove(AccessibilityManager.CONTRAST_MODE);
        }

        this.#updateButtonState('btn-contrast');
        this.#updateUrl();
        await this.postEvents({"accessibility_contrast": this.#activatedContrast});
    }

    // -----------------------------------------------------------------------

    /**
     * Toggle between normal (default) and enhanced colors.
     *
     * Adds or removes the "enhanced" class on the root element, updates the
     * enhanced button state, and notifies the server via a POST event.
     *
     * @async
     * @returns {Promise<void>}
     */
    async switchEnhancedScheme() {
        if (this.#activatedEnhanced === "") {
            this.#activatedEnhanced = AccessibilityManager.ENHANCED_MODE;
            document.documentElement.classList.add(AccessibilityManager.ENHANCED_MODE);
        } else {
            this.#activatedEnhanced = "";
            document.documentElement.classList.remove(AccessibilityManager.ENHANCED_MODE);
        }

        this.#updateButtonState('btn-enhanced');
        this.#updateUrl();
        await this.postEvents({"accessibility_enhanced": this.#activatedEnhanced});
    }

    // -----------------------------------------------------------------------

    /**
     * Toggle between normal (default) and motionless mode.
     *
     * Adds or removes the "motionless" class on the root element, updates the
     * motionless button state, and notifies the server via a POST event.
     *
     * @async
     * @returns {Promise<void>}
     */
    async switchMotionlessScheme() {
        if (this.#activatedMotionless === "") {
            this.#activatedMotionless = AccessibilityManager.MOTIONLESS_MODE;
            document.documentElement.classList.add(AccessibilityManager.MOTIONLESS_MODE);
        } else {
            this.#activatedMotionless = "";
            document.documentElement.classList.remove(AccessibilityManager.MOTIONLESS_MODE);
        }

        this.#updateButtonState('btn-motionless');
        this.#updateUrl();
        await this.postEvents({"accessibility_motionless": this.#activatedMotionless});
    }

    // -----------------------------------------------------------------------

    /**
     * Toggle between normal (default) and letterless mode.
     *
     * Adds or removes the "letterless" class on the root element, updates the
     * letterless button state, and notifies the server via a POST event. The
     * KeyboardController reads the class: with it, a letter, a digit or a sign
     * is no longer a shortcut.
     *
     * @async
     * @returns {Promise<void>}
     */
    async switchLetterlessScheme() {
        if (this.#activatedLetterless === "") {
            this.#activatedLetterless = AccessibilityManager.LETTERLESS_MODE;
            document.documentElement.classList.add(AccessibilityManager.LETTERLESS_MODE);
        } else {
            this.#activatedLetterless = "";
            document.documentElement.classList.remove(AccessibilityManager.LETTERLESS_MODE);
        }

        this.#updateButtonState('btn-letterless');
        this.#updateUrl();
        await this.postEvents({"accessibility_letterless": this.#activatedLetterless});
    }

    // -----------------------------------------------------------------------

    /**
     * Redirect the client while preserving accessibility parameters.
     *
     * Accessibility parameters are appended when navigating within the same
     * host or when the current page is served from localhost (development mode).
     * External domains are left unchanged unless the current host is localhost.
     *
     * @param {HTMLAnchorElement} element - The <a> element providing the target URL.
     * @param {boolean} openInNewTab - True to open the destination in a new tab.
     * @returns {void}
     */
    goToLink(element, openInNewTab = false) {
        const rawHref = element.getAttribute('href');
        if (rawHref === null || rawHref === '') {
            return;
        }
        const url = new URL(element.href, window.location.href);

        let targetUrl;
        if (window.location.protocol !== 'file:' && (window.location.hostname === 'localhost' || url.host === window.location.host)) {
            targetUrl = this.setUrlWithParameters(url.href);
        } else {
            targetUrl = url.href;
        }

        if (openInNewTab === true) {
            window.open(targetUrl, '_blank', 'noopener');
            return;
        }

        document.location.href = targetUrl;
    }

    // -----------------------------------------------------------------------

    /**
     * Append accessibility parameters (dark, contrast, enhanced, motionless and letterless) to a given URL.
     *
     * All parameters present in the current page URL are forwarded first, so
     * that parameters owned by other managers (e.g. wexa_theme from ThemeManager)
     * are preserved during navigation. Accessibility parameters are then set or
     * removed on top of those forwarded values.
     *
     * @param {string} url - The URL to modify.
     * @returns {string} The updated URL with accessibility parameters.
     */
    setUrlWithParameters(url) {
        if (url === null || url === '') {
            return '';
        }
        const customUrl = new URL(url, window.location.href);

        // Forward only the parameters this framework owns ("wexa_" prefix,
        // e.g. wexa_theme) so that they survive cross-page navigation.
        // Application parameters are not forwarded, and a parameter already
        // present in the target URL is never overwritten: the caller's
        // explicit intent wins over the ambient state.
        const currentParams = new URLSearchParams(window.location.search);
        for (const [key, value] of currentParams) {
            if (key.startsWith('wexa_') === false) {
                continue;
            }
            if (customUrl.searchParams.has(key) === true) {
                continue;
            }
            customUrl.searchParams.set(key, value);
        }

        if (this.#activatedDark !== '') {
            customUrl.searchParams.set(AccessibilityManager.DARK_PARAMETER_NAME, this.#activatedDark);
        } else {
            customUrl.searchParams.delete(AccessibilityManager.DARK_PARAMETER_NAME);
        }

        if (this.#activatedContrast !== '') {
            customUrl.searchParams.set(AccessibilityManager.CONTRAST_PARAMETER_NAME, this.#activatedContrast);
        } else {
            customUrl.searchParams.delete(AccessibilityManager.CONTRAST_PARAMETER_NAME);
        }

        if (this.#activatedEnhanced !== '') {
            customUrl.searchParams.set(AccessibilityManager.ENHANCED_PARAMETER_NAME, this.#activatedEnhanced);
        } else {
            customUrl.searchParams.delete(AccessibilityManager.ENHANCED_PARAMETER_NAME);
        }

        if (this.#activatedMotionless !== '') {
            customUrl.searchParams.set(AccessibilityManager.MOTIONLESS_PARAMETER_NAME, this.#activatedMotionless);
        } else {
            customUrl.searchParams.delete(AccessibilityManager.MOTIONLESS_PARAMETER_NAME);
        }

        if (this.#activatedLetterless !== '') {
            customUrl.searchParams.set(AccessibilityManager.LETTERLESS_PARAMETER_NAME, this.#activatedLetterless);
        } else {
            customUrl.searchParams.delete(AccessibilityManager.LETTERLESS_PARAMETER_NAME);
        }

        return customUrl.href;
    }

    // -----------------------------------------------------------------------
    // PRIVATE METHODS
    // -----------------------------------------------------------------------

    /**
     * Leave the dark mode while the document is being printed.
     *
     * A dark palette is meant for a screen: on paper it wastes ink and the
     * colors chosen against a dark background lose their contrast. The class
     * is removed for the print job only, so that no stylesheet has to guard
     * its own dark rules against the print media.
     *
     * @returns {void}
     */
    #leaveDarkModeForPaper() {
        if (this.#activatedDark === "") {
            return;
        }
        document.documentElement.classList.remove(AccessibilityManager.DARK_MODE);
        this.#darkModeSuspendedForPaper = true;
    }

    // -----------------------------------------------------------------------

    /**
     * Restore the dark mode once the print job is over.
     *
     * @returns {void}
     */
    #restoreDarkModeAfterPaper() {
        if (this.#darkModeSuspendedForPaper === false) {
            return;
        }
        document.documentElement.classList.add(AccessibilityManager.DARK_MODE);
        this.#darkModeSuspendedForPaper = false;
    }
    // -----------------------------------------------------------------------

    /**
     * Restore dark, contrast, enhanced, motionless and letterless modes from URL parameters on page load.
     * @private
     * @async
     * @returns {Promise<void>}
     */
    async #loadBodyClasses() {
        const params = new URLSearchParams(window.location.search);
        const events = {};

        if (params.has(AccessibilityManager.DARK_PARAMETER_NAME)) {
            const darkParam = params.get(AccessibilityManager.DARK_PARAMETER_NAME).toLowerCase();
            if (darkParam === AccessibilityManager.DARK_MODE) {
                this.#activatedDark = darkParam;
                document.documentElement.classList.add(darkParam);
                events.accessibility_dark = this.#activatedDark;
            } else {
                console.log(AccessibilityManager.DARK_PARAMETER_NAME + " unknown value: " + darkParam);
            }
        }

        if (params.has(AccessibilityManager.CONTRAST_PARAMETER_NAME)) {
            const contrastParam = params.get(AccessibilityManager.CONTRAST_PARAMETER_NAME).toLowerCase();
            if (contrastParam === AccessibilityManager.CONTRAST_MODE) {
                this.#activatedContrast = contrastParam;
                document.documentElement.classList.add(contrastParam);
                events.accessibility_contrast = this.#activatedContrast;
            } else {
                console.log(AccessibilityManager.CONTRAST_PARAMETER_NAME + " unknown value: " + contrastParam);
            }
        }

        if (params.has(AccessibilityManager.ENHANCED_PARAMETER_NAME)) {
            const enhancedParam = params.get(AccessibilityManager.ENHANCED_PARAMETER_NAME).toLowerCase();
            if (enhancedParam === AccessibilityManager.ENHANCED_MODE) {
                this.#activatedEnhanced = enhancedParam;
                document.documentElement.classList.add(enhancedParam);
                events.accessibility_enhanced = this.#activatedEnhanced;
            } else {
                console.log(AccessibilityManager.ENHANCED_PARAMETER_NAME + " unknown value: " + enhancedParam);
            }
        }

        if (params.has(AccessibilityManager.MOTIONLESS_PARAMETER_NAME)) {
            const motionlessParam = params.get(AccessibilityManager.MOTIONLESS_PARAMETER_NAME).toLowerCase();
            if (motionlessParam === AccessibilityManager.MOTIONLESS_MODE) {
                this.#activatedMotionless = motionlessParam;
                document.documentElement.classList.add(motionlessParam);
                events.accessibility_motionless = this.#activatedMotionless;
            } else {
                console.log(AccessibilityManager.MOTIONLESS_PARAMETER_NAME + " unknown value: " + motionlessParam);
            }
        }

        if (params.has(AccessibilityManager.LETTERLESS_PARAMETER_NAME)) {
            const letterlessParam = params.get(AccessibilityManager.LETTERLESS_PARAMETER_NAME).toLowerCase();
            if (letterlessParam === AccessibilityManager.LETTERLESS_MODE) {
                this.#activatedLetterless = letterlessParam;
                document.documentElement.classList.add(letterlessParam);
                events.accessibility_letterless = this.#activatedLetterless;
            } else {
                console.log(AccessibilityManager.LETTERLESS_PARAMETER_NAME + " unknown value: " + letterlessParam);
            }
        }

        this.#showButtonStates();

        if (Object.keys(events).length > 0) {
            await this.postEvents(events);
        }
    }

    // -----------------------------------------------------------------------

    /**
     * Customize the click event of all 'a' elements to call goToLink().
     * @private
     */
    #setAllLinksCustom() {
        let linkElements = Array.from(document.querySelectorAll("a"));
        linkElements = linkElements.filter(el => el.href !== null && el.href !== '');

        linkElements.forEach(element => {
            element.addEventListener("click", event => {
                event.preventDefault();
                const namedTarget = element.dataset.namedTarget;
                if (typeof namedTarget === 'string' && namedTarget.length > 0) {
                    this.#goToNamedTab(element, namedTarget);
                    return;
                }
                this.goToLink(element, element.target === '_blank');
            });
        });
    }

    // -----------------------------------------------------------------------

    /**
     * Open, or switch to, the named tab -- without navigating the current
     * tab at all.
     *
     * A `data-named-target` attribute names a browsing context (a window
     * name, as in window.open()'s second argument): this reuses it if
     * some page already claimed that name -- typically by setting
     * `window.name` on load -- or opens a fresh tab under that name
     * otherwise. No 'noopener': the named-tab lookup needs it.
     *
     * @param {HTMLAnchorElement} element - The clicked link.
     * @param {string} name - The window name to open or switch to.
     * @private
     * @returns {void}
     */
    #goToNamedTab(element, name) {
        const rawHref = element.getAttribute('href');
        if (rawHref === null || rawHref === '') {
            return;
        }
        const url = new URL(element.href, window.location.href);

        let targetUrl;
        if (window.location.protocol !== 'file:' && (window.location.hostname === 'localhost' || url.host === window.location.host)) {
            targetUrl = this.setUrlWithParameters(url.href);
        } else {
            targetUrl = url.href;
        }

        window.open(targetUrl, name);
    }

    // -----------------------------------------------------------------------

    /**
     * Rewrite the form action on submit to preserve accessibility parameters.
     * @private
     * @returns {void}
     */
    #setSubmitCustom() {
        const submitButton = document.querySelector('button[type="submit"]');
        if (!submitButton) return;

        submitButton.addEventListener('click', () => {
            const form = document.querySelector('form');
            if (form) {
                form.action = this.setUrlWithParameters(form.action);
            }
        });
    }

    // -----------------------------------------------------------------------

    /**
     * Inject inline SVG icons into the buttons of the modes if they are empty.
     * Inline SVG is required so that stroke/fill currentColor inherits from CSS color.
     *
     * @async
     * @private
     * @returns {Promise<void>}
     */
    async #injectButtonIcons() {
        await icons.inject(document.getElementById('btn-contrast'), 'contrast');
        await icons.inject(document.getElementById('btn-enhanced'), 'enhanced');
        await icons.inject(document.getElementById('btn-dark'), 'dark');
        await icons.inject(document.getElementById('btn-motionless'), 'motionless');
        await icons.inject(document.getElementById('btn-letterless'), 'letterless');
    }

    // -----------------------------------------------------------------------

    /**
     * Reflect the current accessibility state in the browser URL without reloading.
     * Ensures that a page reload restores the dark, contrast, enhanced, motionless and letterless modes.
     * @private
     */
    #updateUrl() {
        history.replaceState(null, '', this.setUrlWithParameters(window.location.href));
    }

    // -----------------------------------------------------------------------

    /**
     * Update the aria-pressed state of the mode buttons the page has.
     * @private
     * @returns {void}
     */
    #showButtonStates() {
        ['btn-contrast', 'btn-enhanced', 'btn-dark', 'btn-motionless', 'btn-letterless'].forEach(buttonId => {
            if (document.getElementById(buttonId) !== null) {
                this.#updateButtonState(buttonId);
            }
        });
    }

    // -----------------------------------------------------------------------

    /**
     * Update the aria-pressed state of a mode toggle button.
     * @private
     * @param {string} buttonId - 'btn-contrast', 'btn-enhanced', 'btn-dark', 'btn-motionless' or 'btn-letterless'.
     */
    #updateButtonState(buttonId) {
        const btn = document.getElementById(buttonId);
        if (btn === null) { console.error(`Button not found: ${buttonId}.`); return; }

        let pressed = false;
        if (buttonId === 'btn-contrast') { pressed = this.#activatedContrast !== ''; }
        else if (buttonId === 'btn-enhanced') { pressed = this.#activatedEnhanced !== ''; }
        else if (buttonId === 'btn-dark') { pressed = this.#activatedDark !== ''; }
        else if (buttonId === 'btn-motionless') { pressed = this.#activatedMotionless !== ''; }
        else if (buttonId === 'btn-letterless') { pressed = this.#activatedLetterless !== ''; }
        else { console.error(`Unknown button id: ${buttonId}.`); return; }

        btn.setAttribute('aria-pressed', String(pressed));
    }

}
