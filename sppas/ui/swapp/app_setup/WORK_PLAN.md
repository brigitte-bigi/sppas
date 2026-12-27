# Setup: work plan

The Setup was written before the other apps of swapp. It already has a model, a
view and a controller, but they do not share the work as they do in the other
apps. This plan lists what is to be done for the Setup to be organized like
them. The reference is Convert.


## Rule

A page displays, and does nothing else. This holds for every app of swapp. The
choices made before the installation -- the step which is shown, the accepted
conditions, the checked components -- are held by the server.


## Steps, in order

1. **Write the design document**, `app_setup.htm`. The Setup has none, so its
   help has nothing to show. The code follows this document.

2. **Complete the tests before changing the code.** The current ones verify the
   choices and the installation, but not the whole sequence of the steps.

3. **Give the nodes what they show, instead of the model.** Their files take the
   prefix `setup_`, and they use the common nodes of swapp when there is one.

4. **Create `setup_record.py`**: what the view has to show -- the step, the
   accepted conditions and the checked components, as the server holds them.

5. **Share the work as in Convert:**
   - the recipe receives the request and returns the answer;
   - the controller does the requested task and fills in the record;
   - the view builds the whole page from the record.

6. **Split the model** into the package `model/`: one file for the components,
   one for the installation. `setup_model.py` stays at the root.

7. **Distribute the content of `fieldsets.py`**: the order of the steps goes to
   the controller, the creation of the nodes goes to the view. The file is then
   unused; it is removed only with the agreement of the author. Until this
   step, it stays at the root.


## What does not change

- **The installation** is held by the server, as the README of swapp says.
- **A click on a checkbox** always asks the server, because checking a component
  can change other ones.
