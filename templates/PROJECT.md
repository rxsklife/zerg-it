# Project file (template)

Every new session reads this file first, before planning or changing anything. Copy it into your project as `PROJECT.md` (or paste it into your tool's instructions file) and fill in what you know. Leave a line blank if you don't know it yet, and let the agent ask.

The agent keeps this file up to date: when you make a decision, correct it, or finish a milestone, it adds a short line below.

```text
PROJECT FILE

What we are building:
  <one or two plain sentences>

Who it is for:
  <who uses it, and on what: phone, laptop, game console>

Spec first:
  <what it must do, written before building. Link or paste the brief if there is one>
  <what "done" looks like>

Prototype when unsure:
  <open questions. If unsure about an approach, build 2 or 3 small prototypes
   and let me pick one before building the real thing>

Tech and tools:
  <language, framework, where it runs, anything I don't want used>

How to run it:
  <command or steps to start it>

How to check it:
  tests:  <command, or "none yet">
  lint:   <command, or "none yet">
  build:  <command, or "none yet">

Folders and files:
  <main folders and what lives in them>

Rules for this project:
  - Read this file at the start of every session.
  - Save a checkpoint (git commit or folder copy) before big changes.
  - Never print, paste, log or commit API keys, passwords, tokens or other secrets.
  - Don't delete, publish or spend money without asking me.
  - <your own rules>

Decisions so far:
  - <date>: <decision and why>

Corrections to remember:
  - <things I told you to do differently>

Current state:
  done:        <what works>
  in progress: <what is being built>
  next:        <next step>
  open:        <known problems or unverified parts>
```

## Example (illustrative, not a real project)

```text
PROJECT FILE

What we are building:
  A small web app for tracking books I've read.

Who it is for:
  Me, on my phone, adding a book right after I finish it.

Spec first:
  Add a book with title, author and finish date. List books newest first.
  Done: add two books, reload the page, both are still there in the right order.

Prototype when unsure:
  Not sure how saving should work. Try saving in the browser first.

Tech and tools:
  Plain HTML, CSS and JavaScript. No frameworks.

How to run it:
  Open index.html in a browser.

How to check it:
  tests:  none yet, use the manual checklist in CHECKS.md
  lint:   none yet
  build:  none

Folders and files:
  index.html, app.js, style.css

Rules for this project:
  - Read this file at the start of every session.
  - Save a checkpoint (git commit or folder copy) before big changes.
  - Never print, paste, log or commit API keys, passwords, tokens or other secrets.
  - Don't delete, publish or spend money without asking me.

Decisions so far:
  - Dec 16: newest book goes on top.

Corrections to remember:
  - Buttons must be big enough to tap on a phone.

Current state:
  done:        add form and list
  in progress: saving between reloads
  next:        newest first ordering
  open:        none
```
