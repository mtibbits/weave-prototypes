# Work prototypes

Work-in-progress prototypes, published with GitHub Pages. The first two are for one workforce tool:

- **WEAVE** (`weave/`): the Workforce Engagement, Actions & Visibility Environment. It has a home page for the planned web dashboard, with a 3D quilt hero where every block is a dashboard panel, and a Help page. It is in progress.
- **Coalesce** (`coalesce/`): Home and Help pages for the Excel add-in in use today, with a 3D crowd hero. It was imported with its history from the original `coalesce-site` repo.
- **blazeAhead** (`blazeahead/`): Home, Help and a torch-lit 3D tour for the blazeAhead VS Code extension. It is a snapshot of the local `blazeahead-site` repo at 07cbacc; its development history stays there.

**Live:** <https://mtibbits.github.io/weave-prototypes/>. Every number on these pages is sample data.

## Layout

```
site/index.html               the front page (links to every prototype)
coalesce/public/              the Coalesce site, served at /coalesce/
blazeahead/public/            the blazeAhead site, served at /blazeahead/
weave/public/                 the WEAVE site, served at /weave/
weave/dev/                    dev-only pages (faces.html); never published
weave/tests/                  WEAVE's tests (pytest + Playwright)
weave/tools/                  verify.py and capture_still.py: WEAVE's budget and state check, and the still capture;
                              fixed_clock.py: the tests' fixed instant
weave/README.md               WEAVE's own preview and test steps
weave/docs/superpowers/       WEAVE design notes
tools/build_site.py           assembles _site/ from the folders above
tools/serve.py                local preview server with correct MIME types
.github/workflows/pages.yml   publishes _site/ to GitHub Pages on every push to main
.github/workflows/tests.yml   runs the four pytest suites on every pull request
```

## Preview locally

```
python tools/build_site.py
python tools/serve.py _site
```

Then open <http://127.0.0.1:8000/>. Opening the HTML files straight from disk won't show the 3D heroes, because browsers block those files from `file://` pages.

## Tests

```
python -m pytest
```

The tests need `pytest`. Coalesce's and blazeAhead's own tests also need Playwright (see each one's README), and you run them from inside `coalesce/` or `blazeahead/`.

WEAVE's tests also need Playwright, and you run them from inside `weave/`. The steps are in `weave/README.md`.

### On pull requests

GitHub Actions runs the root, blazeAhead, Coalesce and WEAVE suites as four checks on every pull request, on the `windows-2025` runner with Python 3.13. A new push cancels the older run.

Tests that fail are retried once, because the runner is slow enough to miss some time limits now and then. The check is green if the retry passes, and the run page then shows a "Retried" warning. A test that fails both times turns the check red.

- **Skipped:** Coalesce's `slow` Blender test, because the runner has no Blender.
- **Deselected, as in a local run:** blazeAhead's `slow` (Blender) and `stills` tests, and Coalesce's `stills` test.
- **Never run there:** `weave/tools/verify.py`, and the WEAVE run with `WEAVE_TEST_CLOCK` set.
- **Deselected only there:** WEAVE's five `needs_gpu` tests. The runner has no GPU and draws in software, too slowly for their time limits. They still run locally:
  - `weave/tests/test_capture_still.py::test_capture_waits_for_live_fade_and_watchdog`: the hero's frame-time watchdog falls back to the still.
  - `weave/tests/test_capture_still.py::test_capture_writes_only_under_out`: the same.
  - `weave/tests/test_verify.py::test_state_checks_pass_on_a_subpath_base`: a hover takes longer than 2 s to settle.
  - `weave/tests/test_intro.py::test_intro_leaves_within_4_s`: the intro can take longer than 4 s.
  - `weave/tests/test_live.py::test_pause_freezes_motion_and_play_resumes_without_a_jump`: the clock can move more than 1 s in the test's window.

If a failure names `ERR_NO_BUFFER_SPACE`, it is [#27](https://github.com/mtibbits/weave-prototypes/issues/27). If the retry fails too, re-run the job. The runner image and Playwright still get updates. If one of those turns a check red, pin the version instead of weakening the check.

## Licenses

Three.js (MIT) and the Instrument, Fraunces and Figtree fonts (SIL Open Font License) are copied into the sites, with their license files next to them.
