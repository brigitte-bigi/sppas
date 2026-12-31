# swapp — SPPAS Web-based APPlication

`swapp` is the web-based user interface of SPPAS. It is built on top of
`WhakerPy` for the dynamic HTML generation and `Whakerexa` for the front-end
toolkit. Accessibility is the first priority of any design decision in this
package.


## Organization of the package

- the root only contains the server process: `main_app.py` (HTTPD server),
  `main_comm.py` (communication socket), `main_settings.py`,
  `main_trace_store.py` and `main_trace_handler.py` (trace collector);
- `swapp_core/` holds the registries and the infrastructure: `swapps.py`
  (the `WEB_APPLICATIONS` and `WEB_PAGES` registries), `swapp_app_info.py` and
  `swapp_page_info.py` (their entry classes), `swappsg.py` (the shared globals),
  `swapp_utils.py` and `swapp_exc.py`, and `swapp_deposit_middleware.py`, the
  WSGI middleware any server of swapp wraps its application with: it serves
  the files an app produced, at the addresses of the deposit, once what signs
  them is verified;
- `nodes/` holds the reusable HTML nodes, grouped by role:
  `buttons/`, `dialogs/`, `inputs/`, `layout/`, `feedback/`. A CSS class which is
  common to the apps has its Python class there, which writes the HTML it is for.
  The name of the element ends the name of the class: `swappActionButton`,
  `swappStatusIcon`, `swappMessageParagraph`, `swappSwitchLabel`,
  `swappToggleSection`, `swappLink`, `swappActionsPanel`, `swappAppsList`,
  `swappPanelsList` and its `swappPanelItem`;
- `swapp_base/` holds the base classes common to every app: `swapp_bakery.py`,
  `swapp_response.py`, `swapp_view.py`, `swapp_head.py`, and `swapp_help.py`
  and `swapp_help_button.py`, the view of the help of any app and the button
  of its nav, and `swapp_process.py` and `swapp_process_progress.py`, a long
  process and the progress it is given, unused since every app has the ones of
  `services/process/`, and `swapp_redirect.py`, the page which leads to a
  secret name of an app online, and
  `swapp_provision.py`, the base of the only class of an app which calls the
  provision of files, and `swapp_names.py`, the base of the names an app writes
  only once, which can't be modified;
- `panels/` is a leftover and holds no composite panel: `links_panel.py`
  defines `swappBaseLinksNode`, the base node of the link cards, still used by the
  Dashboard and the About page, and `annot_param.py` defines
  `swappAnnotParamDialog`, written for `app_videocued` and unused since;
- each app is an `app_*` directory, like each wx page is a `page_*` one;
- `pages/` holds the generic pages;
- `statics/` and `whakerexa/` hold the front-end resources; `spinoff/`
  discovers the external apps and pages.

Nothing else is ever added to the root.


## Work in progress

Each app and each service has a design document in its own directory: a
single `.htm` or `.html` file, finished or being written. A document designs
everything which is worth doing; the code may do a part of it only, and what
is designed and not written yet raises `NotImplementedError` where it is to be
written. A place is kept that way, and nothing is patched in later.

- `app_annotate/`: holds its code;
- `app_plugins/`: holds its code;
- `app_convert/`: holds its code; the remediation of what a format cannot
  hold is designed and not written;
- `services/deposit/`, `services/files/`, `services/filters/`,
  `services/process/`: hold their code;
- `services/options/`: holds the code of what the options panel of the
  desktop interface does -- one field per option, suited to its kind, and the
  values handed back to the app. The description on demand, the way back to
  the value an option arrived with, the bounds of an option, what is said of
  a refused value, and the file of an option where SPPAS answers from a
  server, are designed and not written;
- `app_wkps/` is being reworked;
- `app_tailorphon/`: holds the code which opens, imports, creates, saves and
  exports a dictionary, creates its lexicon, searches in it, syllabifies it,
  finds its suspicious pronunciations, changes its entries one by one, removes
  the tokens that meet criteria once the user has confirmed it, and saves a
  result. Its long processes are the ones of `services/process/`. Its
  other treatments are designed and not written;
- `app_analyze/`: is designed, and its code is to be written: its page says
  that it is under construction, and its help shows its design document. It is
  declared as an app in development, with `Test` and `Wkps`.

A service has no page of its own: it is tried alone on a page of `app_test/`,
`test_files.html` for the provision of files, `test_options.html` for the
options, `test_filters.html` for the filters and `test_process.html` for the
long processes.

The unit tests are in `tests/swapp/`. The ones of what is not written yet
fail: a failure there is expected, not a regression. The ones of the options
need the bounds of an option, which the API of SPPAS does not hold yet.


## Language

Everything written in this package is in American English: the comments and
the docstrings, as the `CODE_STYLE_GUIDE.md` of SPPAS requires, and the design
documents, the manuals and the messages of the interface as well. It is
*recognize*, *organization*, *color*, *modeling*, *traveled*; never
*recognise*, *organisation*, *colour*, *modelling*, *travelled*.


## Naming conventions

The package has a single radical: `swapp` -- SPPAS Web APPlication, as opposed
to `wxapp`. Everything swapp defines carries it. What comes from the framework
keeps its own name (`whakerpy`, `whakerexa`), and nothing is ever abbreviated
from `swapp`.

Names are written to be read: the words of a composed name are separated by an
`_`, never run together.

- **Directories.** Named after their role: `swapp_core/`, `swapp_base/`,
  `nodes/`, `pages/`. Apps keep the `app_` prefix -- `app_dashboard/`,
  `app_setup/` -- so that they group together in a listing.
- **Modules.** Same rule: `swapp_bakery.py`, `dashboard_maker.py`,
  `fieldset_license.py`. Two deliberate exceptions: `swapps.py` and
  `swappsg.py`, which are not two words ("the swapps", and the shared
  globals); and the leading `h` of `hbutton.py`, `hdialog.py`,
  `hstatus_node.py`, which says the module defines an `HTMLNode` --
  `button.py` alone would be too generic to be safe.
- **Classes.** Radical first, in lower case, as everywhere in SPPAS
  (`sppasOption`, `sppasParam`): `swappWebData`, `swappBaseView`,
  `swappWebPageInfo`, `swappHeader`. A spin-off applies its own radical the
  same way -- `splicsTextCueSView`, in autocs.
- **Shared globals.** `swapp_settings`, `swapp_trace`, `swapp_wkps`,
  `swapp_wxstate`, `swapp_notify`, all in `swapp_core/swappsg.py`.

The two registry entry classes are named as a pair: `swapp_app_info.py` holds
`swappWebApplicationInfo`, `swapp_page_info.py` holds `swappWebPageInfo`.


## Where the logic lives

Three languages are used here, and each one has one charge. **Python holds every
rule of the business**: what is offered, what a decision implies, what is refused,
what is computed. **HTML is what is shown**, and it is written by Python, which is
what `WhakerPy` is for. **JavaScript sends what the page holds and puts in place
what the server wrote**, and it is written only where nothing else can do it.

The criterion is not the amount of JavaScript, it is what it is allowed to know:
**JavaScript computes nothing the model knows.** It shows, it hides, it sends a
form, it puts a fragment in place, it asks again at intervals while something
lasts. Whatever has to be *decided* is decided in Python, even when that costs a
request: a request answered locally costs nothing a reader can feel.

The test which settles the doubtful cases: **a rule which would have to be
written twice -- once in Python, once in JavaScript -- is written in Python
only.** A rule in two languages is two rules, and the day one of them changes,
the other stays. Whoever maintains this package maintains Python.

## Taxonomy: App / Page / Dialog

The user interface is made of three kinds of objects. The single decision
criterion is: *does the content keep its meaning outside the current
context?* No: it is a dialog. Yes, without business logic: it is a page.
Yes, with business logic and state: it is an app.

### App

A functional unit with business logic: it has a state, a controller, user
working data, and a life cycle. An app is implemented in its own `app_*`
module, with its own URL and its own JavaScript manager.

Examples: Dashboard, Setup.

The help of an app is one of its views, and not a page: see "How the help
of an app is shown".

### Page

A document with its own URL and without business logic: its content keeps
its meaning independently of the context it is reached from. It contains
either pure information or a single self-contained interaction, such as a
form. A page is reachable from the nav of any app; the user enters it and
leaves it, and nothing persists in it.

Examples: Feedback, About.

### Dialog

A brief interruption *inside* the current context. Its content has no
meaning outside of this context, and the user returns to it immediately:
confirmation, alert, error or information message, consent. A dialog has
no URL and no self-contained content.

Examples: Agreement, error and information alert dialogs.

`swappDialog`, of `nodes/dialogs/hdialog.py`, is an alert dialog created with
its role: `alert`, `info`, `warning`, `error`, `success`, `tips` or `question`. It
writes the `dialog` element of HTML with the classes of Whakerexa, and
`Wexa.dialog` opens and closes it in the page.


## Service

Something the apps call, and the reader never reaches: it has no URL of its
own. A service is defined by what it refuses to know: the deposit holds files
without knowing what a file is for; the options give what an app lets one set
without knowing what a single value means -- they build the form, the app
shows it. That ignorance is deliberate, and it is what lets one service serve
every app of swapp, and the ones to come.

A service is not decided by the criterion above: it shows no content of its
own. Each one has its design document in `services/`.

Examples: the deposit, the provision of files, the options, the filters, the
long process.


## Serving mechanism

### How apps are served

Each app is a module named `app_*`. It declares a `WebData` class, derived
from `swappWebData` (see `swapp_base/swapp_bakery.py`), which answers two
questions: `is_page(page_name)` and `bake_response(page_name)`.

All the `WebData` classes are registered in the `WEB_APPLICATIONS` list of
`swapp_core/swapps.py`. When a page is requested, the dispatcher
(`swapp_core/swapp_dispatcher.py`), which both servers share, iterates
over this list and asks each entry `is_page()`; the first one that answers
`True` bakes the response. The dispatcher serves the apps and the pages it
is given: by default, `WEB_APPLICATIONS` and `WEB_PAGES`. An application
which extends swapp gives it its own.

**Important:** `WEB_APPLICATIONS` has a second role. The dispatcher gives
its apps, except the Dashboard, to the Dashboard, whose model creates the
application cards it displays. As a
consequence, an entry in `WEB_APPLICATIONS` is, by definition, an app: it
is dispatched *and* it gets a card. An app in development is declared with
`show` set to False: it gets no card, and it is not dispatched either,
wherever it is served -- an app which is not shown does not work.

#### Where an app can be served

The same apps are served by two servers: the local one of `main_app.py`,
and a wsgi service. Which one serves them is `served_locally` of the
settings of swapp (`swapp_settings`, saved in `.webapp~`), the first ones
loaded by this package. It holds for every reader, and it is `False`
unless it is said otherwise: the local server says it when it starts.

An app says for itself where it may be served, with `local_only()` of
`swappWebData` — `False` by default, so an app which does nothing of the
machine has nothing to declare. Setup declares `True`: it installs
packages on the machine it runs on, and a web service would install them
on the server, for everybody, at the request of anybody.

The declaration is read twice, and both are needed: the dispatcher drops
such an app when the server is the service, so its pages answer the "Page
not found" of swapp (`swapp_core/swapp_dispatcher.py`), and the Dashboard
disables its card without removing it (`app_dashboard/dashboard_controller.py`).
A disabled card is what a reader sees; the dispatcher is what a forged
request cannot get past.

#### How an app is reached online

Online, what an app does is reached at a secret name only: its default page
followed by `_` and 32 hexadecimal digits drawn at random, as
`convert_<secret>.html`. The default page is the welcome page of the app,
the one which says what the app does and in which context, and it leads to
a secret name. A welcome page is optional: an app without one answers its
default page with `swappRedirectResponse`, which leads at once to a secret
name drawn for that request, and carries the parameters of the reader whose
name starts with `wexa_`. It holds a link to the secret name and a script
which follows it: where the secret names are protected by `signedurl` in
the JSON of the server, WhakerPy signs the address of a link (`href` and
`action`, and nothing else), and the script goes where it was signed. Two
lifetimes are given in `signedurl`, in seconds: `ttl` is how long such an
address opens the page, and `pagettl` is how long the page, once it is open,
is answered. The addresses of the deposit it shows are followed during
`pagettl` too. A day (86400) lets the files be kept as long as they are of
use; without `pagettl`, it is `ttl`. What
the signature adds to the address, `ts` and `sig`, is no event of the app:
`bake()` of `swappBaseResponse` removes it, as it removes the parameters
whose name starts with `wexa_`. Locally, nothing changes: the default page is the
app, and a secret name is not a page.

It is written once, in `swappWebData`: an app answers `is_page()` with
`_is_app_page()`, and its default page online with `_welcome_response()`,
which an app with a welcome page of its own overrides. An app in
development is not protected: the list `WEB_APPLICATIONS` declares it with
`show` set to False, `swappWebData` reads it there, and `swappDispatcher`
does not serve it at all. The Dashboard is not
concerned: it is the entry, and leads to the apps.

The scripts of an app send their requests to the address of the page, with
what follows its name, so that what authorizes a secret name goes with them:
`pageAddress()` of `statics/js/swapp_manager.js` gives it, `SwappManager`
is the manager of Whakerexa which sends there, and the managers of the apps,
the progress of a process, the windows of the options, the provision of
files and the end of a deposit folder all send there. The manager of every app derives from it, whether the
site protects the pages of that app or not: its `postEvents()` says what the
server said in the dialog of the errors or in the one of the information, and
never reloads the page, a reload being a request which transmits nothing. `sppas.js` gives the same address to the manager of the
accessibility of Whakerexa. Once a process has ended, its results are asked
for as a navigation, by `submitFields()` of `SwappManager`: the server
answers the whole page, and WhakerPy signs the links of the produced files in
it, where `/deposit/` is protected. The spin-offs keep their
own way to the same end, as the welcome page of TextCueS does.

#### Why the Desktop card is not in the registry

The card launching the wx interface is built by the Dashboard view itself,
and its launch is a method of the Dashboard controller. It is not an entry
of `WEB_APPLICATIONS`, and it is not an oversight. Five differences keep it
out, and they were checked in 2026-11:

- it has no page at all, while the registry exists to route page names;
- its button is not a link: `create_app_card()` builds a link for a page
  name ending in `.html`, and an action button otherwise, whose id
  `desktop_button` the JavaScript of the Dashboard knows by name;
- it carries a state no app has, `busy`, fed by the subprocess and by the
  socket: only one instance of the wx interface may run;
- its launch blocks: the HTTP response arrives when wx is closed, and the
  client re-enables the button on it;
- its picture is a logo, where the apps carry an image.

Its two rules about where it may run -- the disabled card, and the refused
launch -- are therefore written by hand in the controller, beside the launch
itself. The wx interface is not a web application, and it is to disappear
in a few years.

### How pages are served

Pages live in the `pages/` package. Each page has its own module; a page 
has no model, no dedicated JavaScript manager, and a controller only when 
the page processes events (a form, for example).

The `WEB_PAGES` registry lists all the known pages, exactly as
`WEB_APPLICATIONS` lists the apps: one `swappWebPageInfo(recipe, show)` entry
per page. Each page recipe describes itself with the `page()`, `name()`
and `icon()` class methods. A spin-off module declares its pages with a
`SWAPP_PAGES` list of `swappWebPageInfo`, exactly as it declares its app with
`SWAPP_CLASS`: whatever the origin of a page, the mechanics is the same.

All the pages are served by the single `swappPagesData` provider. It owns
no page list: it exposes the `is_page()`/`bake_response()` interface over
the given `WEB_PAGES` registry, consulted by `main_app.py` after the
apps. This keeps the App/Page taxonomy visible in the code and keeps
pages out of the Dashboard cards.

The `show` member of a `swappWebPageInfo` follows the same principle as the
app cards: only the pages declared with True get a link button in the
"Find out more" section of the Dashboard. The buttons carry the
`page-button` class and are handled by the JS `DashboardManager`, which
preserves the accessibility parameters when navigating. The "Traces"
page is declared with False: it is served, but reachable from the nav
of the apps only.

The Trash page (trash.html) shows what the trash of SPPAS contains and empties
it. What it knows of the trash is given by `sppasTrash`. Emptying it is a
process of swapp, as the ones of the apps are: the page has a manager,
`TrashManager`, which follows it and makes the table sortable. Served by a web
service, nothing is put into the trash: the page says it is not available, and
its button is disabled.

### How the nav of a view is built

The nav is written by `populate_body_nav()` of `swappBaseView`, in sections.
The first one holds the pin of the menu and the button of the appearance, which
opens a submenu of Whakerexa with what changes the look of the page: the theme,
the contrast, the enhanced colors, the color and the animations.
The second one holds the items every view has, in this order: the Dashboard,
the Journal and the Help. The Help of
an app sends the form `_form_id()` gives, or a form of its own when it gives
none; the Help of a page is disabled, as `_has_help()` says. Then
`_populate_body_nav()` appends the items of the view, in a section of their
own: Exit in the Dashboard, the SPPAS website in Setup, Close in the Journal,
Back in the page of a test.

### How the help of an app is shown

The help of an app is not a page: it is one of the views of the app, and the
same one for every app. A page is entered and left with nothing kept, while an
app carries its record in the form of its page: a help reached by a link would
lose it.

The Help button of the nav is written by `append_help_button()` of
`swappBaseView`. It is a submit button: it sends the form which carries the
record of the app, with `event_bake=swapp_help`. The bakery of an app names
that form with `form_id()`, and gives it to its view. An app which has no form
gets an empty one of its own, beside the button: its Help button works the same
way, and the day it holds a record, it names its form.

The help is answered by `bake()` of `swappBaseResponse`, before the app, which
is asked nothing: the main content is replaced by the view of the help,
`swappHelpNode` of `swapp_base/swapp_help.py`. It holds the document the bakery
names with `help_document()` -- the user manual and the conceptual folder of
the app, written by hand and served as it is -- or a text saying that it is not
written yet. Its form takes the identifier of the form of the app, so that the
Help button of the nav is tied to a form while the help is shown, and it carries
hidden what the form of the app transmitted.

Its Back button sends all of it again, with `event_bake=swapp_back`. Each app
answers this task with its default view, built from the record it received: it
asks nothing more of the app than any request which carries a record. The two
names are declared once, in `swapp_base/swapp_help.py`.

While the help is shown, the Help button of the nav is a Back button too: a
help may be long, and the Back button of its top is out of sight once it is
read. The button is a `swappHelpButton` (`swapp_base/swapp_help_button.py`):
it keeps its identifier and its form, so that its key, `h`, opens the help and
goes back from it, and only what it sends and what it says change. The nav is
built once: `bake()` of `swappBaseResponse` sets the button at every request,
as it sets the dialog of the exit.

The help and the way back are navigations, whatever the app: the boot shared
by all the pages takes their submission before the manager of the app, which
would send it without leaving the page, and carries the accessibility
parameters in the address. The same boot starts the Book extra of Whakerexa
when the help is shown. The head of every page loads the stylesheet of the
Book, and the one of the toggle group, which a document may show as its app
does.

A page is not concerned: its Help button of the nav is disabled. The
`app_wkps/` app is not concerned either while it is reworked:
its bakery is not a `swappBaseResponse`.

### How a long process of an app is followed

A process of an app lasts longer than the request which started it: the
conversion of Convert, the loading, the syllabification and the searches of
Tailorphon, the run of Annotate, the runs of Plugins, the installation of
Setup, the emptying of the trash. `services/process/` starts it, says where it
stands, and shows its progress; its design document is `process.html`. The
process is a `swappProcess`, the same for every app. It
performs what the app gives it in a thread, and where it stands is written in
a file of the folder of the logs of SPPAS, and nowhere else: the file is
written again at once each time, and whatever answers a request reads it
there, by the name the page transmits. Nothing of the process is held by the
server between two requests, but by Setup, which holds its installation.

What performs the process -- the app, or the API -- is given a
`swappProcessProgress`: it is a `sppasBaseProgress`, set as any other one, and
each time it is set it writes the file. That is how a process is laid over an
API which knows nothing of swapp: the API is given a progress, as it always was.

The page asks where the process stands with `event_name=swapp_progress`, and
the name of the process in the field `swapp_process`. It is answered by
`bake()` of `swappBaseResponse`, whatever the app, as the help is, with what
`swappProcessManager` gives: 202 while the process goes, 200 once it has ended
or was interrupted. The client is one module,
`statics/js/swapp_progress_dialog.js`: an app gives it what it does once the
process has ended, what it does at each answer, if there is something, and what
it does when the process was interrupted, if there is something. Plugins,
Convert and Annotate then ask for the results as at the end: what is already
done is shown, the files are released, and that it stopped is said.

A process writes the moment in its file at regular intervals. When it has
written nothing for longer than the interruption delay, it was interrupted. When
the server does not answer for as long, SPPAS does not answer any more. The
dialog is then closed, and the person is told which one happened. How often the
page asks, how often the moment is written and the interruption delay are set in
Configuration, and nowhere else.

Until when the files of a person stay on the server is shown the same way for
every app. `swappDepositManager` (`services/deposit/deposit_manager.py`) gives
the node which says it, and `bake()` of `swappBaseResponse` answers its two
tasks, `deposit_time_left` and `deposit_keep`, before the app is asked
anything. The client is `statics/js/swapp_deposit.js`: it warns the person
before the end, and keeps her files when she asks it. The provision of files
puts the node in its container, or beside the fields which carry its record,
and its script starts the other one: an app which uses it has nothing to do.
An app which holds a deposit folder without it asks `swappDepositManager` for
the node, and starts `SwappDeposit` in its page.

Served locally, no deposit folder is deleted while SPPAS runs, and their number
is not limited: the node is given as well, and holds nothing. When SPPAS starts,
`main_app.py` puts the folders the run before left into the trash of SPPAS,
unless another SPPAS is running.

What an app shows of the result is not the process's: the results of a
conversion stay in the report of Convert, and those of a run of Annotate in
the results of that run, a file whose name the page transmits too, read when
the page asks for them.

The conversion of Convert, the run of Annotate and the installation of Setup
are processes of swapp. The API of the annotations is not changed: given
nothing when it is created, its manager performs the annotations in the thread
of its caller, which is the thread of the process, and it is given the
progress of the process. Neither is the installer of Setup: it installs in
the thread of the process, and it is given the progress of the process.

### How a long process holds the page

A long process of an app is modal: while it goes, its progress is shown in a
modal dialog, over the page, and nothing else answers.

The dialog is one node, the same for every app: `swappProgressDialog`, in
`services/process/`. `swappProcessManager` makes it, with the name of the
process and what the bar measures, and the view of the app appends it to the
main content. It holds the `swappProgressBar` -- its header, which names the
dialog, the bar and the text -- and the name of the process, a field of the form
of the app. Under them, an app places what can be followed while the process
goes, if it has something: Annotate, the report of the run, folded; Plugins, the
results already written. Nothing in it closes it.

The script of the app has `SwappProgressDialog` show the dialog. The request
which starts a process is answered with the dialog, which the script puts in the
page; when the whole page is answered, the dialog is already in it. It is shown
by the element itself, with `showModal()`, and not by the DialogManager, which
adds a closing cross to what it opens. The browser puts the rest of the page out
of reach of the mouse, of the keyboard and of a screen reader, the nav included.
The shortcuts of the page do nothing. Nothing dismisses the dialog while the
process goes: Escape is refused, and a close shows it again. What changes the
look of the page -- the pin of the menu, the theme, the contrast, the enhanced
colors, the color, the animations --
is out of reach as well, until the process has ended.

Once the process has ended, the app either puts in the page what the process
gave, and the dialog is closed: the browser gives the focus back to what had it.
Or it asks for the whole page, and the dialog goes with the former one: Annotate,
Convert, Plugins, Setup and the Trash page do so.

Whether a process goes is said by `is_running()` of `swappBaseResponse`: by
default, it is read in the file of the process the request names, and it is
False when the request names none. Setup overrides it: it holds its
installation, and reads whether it goes in the file of its process. While a
process goes, the help is not answered: asking for it is going back to the
default view of the app, which then shows the dialog of the progress.

A page asked for with the name of a process which goes is written with the
dialog of the progress, and follows the process: the form of the app transmits
that name. A page asked for without it, by its address for instance, has lost
the process. A page of Setup never does: Setup knows its installation.

### How a page is shown

The reader chooses a theme, a color scheme, a contrast one, an enhanced
one, and whether the pages have animations. The choices are announced by the
client and kept by `bake()` of `swappBaseResponse`, the only place every
request goes through. They are named in the address SPPAS is opened at (`client_url()`), where the
managers of Whakerexa read them and carry them from a page to the next.
They are kept by a local server only, for the next launch: served by a web
service, the choices are the reader's, and nothing of a reader is held by
the server -- the address of the page carries them.

Each choice has its button in the submenu of the appearance, and a key which
does the same without opening it:

- `>` for the next theme;
- `+` for the contrast (`contrast`): larger texts, spaces and targets;
- `=` for the enhanced colors (`enhanced`): the colors of the text and of the
  states have a higher contrast. A color which a theme defines is the one of
  the theme;
- `*` for the color scheme (`dark`): light or dark;
- `-` for no animation (`motionless`): what moves is shown at once, at its
  final place.

The modes are the ones of Whakerexa, and none follows the settings of the
system. The keys are registered by `swapp_view.py`, only if the page has the
button.

An application can bring its own theme: it is its identity, and it is
never kept as the choice of the reader. It says so twice, and writes
nothing else. Its bakery answers `theme_name()`: the Dashboard marks its
launch button and does not carry the current theme into its address. Its
head declares the theme while it is populated -- `add_theme(name, href)`
then `set_default_theme(name)` -- so that the nav, built right after, gives
the theme of SPPAS back in the link leading to the Dashboard.

An application brings more than a theme, and everything the loader of
Whakerexa is told is declared on its tag by `swappHeadNode`. Each of these
declarations is written by a method of the head, so that an application
adds to it or replaces it while its head is populated, and never has to
write the tag itself:

- the buttons whose link the framework attaches, once the page is loaded --
  `add_links(ids)`, `set_links(ids)`, `get_links()`. A page cannot attach
  them itself: its script runs before its body exists.
- the icon sets it draws from -- `add_icons(name, path, files)`,
  `set_icons(declaration)`, `set_default_icons(name)`,
  `set_icons_fallback(name)`, and their readers. The fallback is the set of
  SPPAS: an application replacing the whole list says which set falls back
  instead.
- the themes the button cycles through -- `add_theme(name, href)`,
  `set_themes(declaration)`, `set_default_theme(name)`, and their readers.
  Naming a theme of the framework in the declaration leaves out the others.


### How SPPAS is closed

The Exit button of the Dashboard closes SPPAS, which is both interfaces or
neither. When the Desktop is not running, the server answers 410 and stops,
as before. When it is running, it is asked first: it answers right away when
nothing holds it back, and acknowledges when it has to put the question to
its own reader. The acknowledgment leaves an exit waiting, and the Dashboard
shows a modal dialog until the answer comes -- the state belongs to the
server, so a second tab and a reloaded page find the same one.

Served by a web service, SPPAS is not the one of its reader, and it is
closed for none of them: the Exit button is disabled, and the server
refuses the close it would send.

Waiting concerns every page, and not the Dashboard alone: the base response
answers the state of the exit to the periodic call of any page, and the boot
shared by all of them shows the dialog. A page served while an exit waits is
written with its dialog open, so it arrives blocked instead of leaving a gap
to click through. Nothing dismisses that dialog: Escape is refused, a close
reopens it, and any click or key is taken in the capture phase -- the
shortcuts of the page are registered on the document too, and a key would
otherwise open the Journal under the dialog. The page behind it is gray and
inert, and the server clears the events it receives while waiting: a click
which would get through acts on nothing.

The answer arrives as a message of its own, and it stops nothing by itself:
a granted exit is noted in the shared state, the next poll reads it, and the
page asks for the last one -- the server serves it, says the session is over,
and stops. This last page is answered to a request asking for a page, never
to the JSON of a poll: stopping on data nobody displays would leave the
reader in front of a page whose server is already gone. A refusal removes the
dialog at the next poll. A Desktop leaving while an exit waits has answered
by leaving. A Desktop which never answers holds SPPAS open: an interface
waiting for its reader has no deadline.


## The trace/info store

The swapp server is the collector of the traces of all the SPPAS
components. The shared store (`swapp_trace`, a `swappTraceStore`) replaces
the wx log window: it accumulates the useful trace/info messages, to be
displayed by the trace page, saved into the log files, or sent with a
feedback.

The store is fed by two producers:

- the python logging of the server process, through `swappTraceHandler`,
  added to the root logger at startup. It stays there whatever a page does
  with the destination of the logs: `sppasLogSetup` removes the handlers it
  added itself, and only them, so that changing the log file does not empty
  the Journal without saying it;
- the wx interface, through the communication socket (its python logging
  records are sent by a dedicated handler).

Served by a web service, SPPAS has no Journal: what a reader did is in the
reports of the apps, and what the server did in its log. The page says it
itself, with `local_only()` of `swappBaseResponse`, as an app does, and the
provider of the pages does not serve it; the Journal item of the nav stays,
disabled, and the Dashboard invites to nothing.

The journal page (journal.html) lives in a single named tab (`sppas_infos`): the "Journal"
button of every app menu reuses and reloads it. The page sends a periodic
heartbeat (`TraceManager`), so the server knows the tab is open: when it
is not, the Dashboard bakes a dialog inviting the user to open it -- its
single button opens the named tab. The user either has the tab, or has
the message telling to open it.

Above the header of the store, the page displays the update state of the
source code, read from `cfg.update_info` like the About page does: a
warning if a newer version exists on PyPI, an information if the installed
one is up to date.

Each record keeps its "source" (`swapp` or `wxapp`) and its "origin": the
useful/important messages of the API (`sppas/core`, `sppas/src`) are
distinguished from the secondary messages of the interfaces (`sppas/ui`),
from the `pathname` of the record, without modifying the existing code.
The records of the communication modules below the WARNING level are
excluded from the store: each socket message -- including every TRACE --
produces its own debug and info records, storing them would drown the
useful trace.
