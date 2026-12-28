# Reinforcement Learning Workshop 2027

Fourth edition, 4–10 March 2027, Faculty Hall, IISc, Bengaluru.

## Publish immediately

1. Extract this ZIP and upload its contents to the root of the public `2027` repository under the `rlworkshop-india` organization. Preserve folders, particularly `docs/`.
2. Commit the files to the `main` branch.
3. On GitHub, open Settings → Pages. Under Build and deployment, select **Deploy from a branch**, then **main** and **/docs**. Save.
4. Once deployment succeeds, open https://rlworkshop-india.github.io/2027/.

The included pre-rendered `docs/` pages are self-contained and work without installing Quarto. They include the landing-page banner, tentative programme, and four confirmed tutorial speakers. Invited research speaker profiles are not published until confirmed.

## Student editing workflow

- **index.qmd** — dates, main banner, programme, venue and organizing information.
- **speakers.qmd** — reusable speaker-card layout and instructions for adding confirmed speaker names, affiliations, optional photos, homepage links and talk titles.
- **styles.css** — shared visual style for the website.
- **_quarto.yml** — website navigation and publishing output directory.

Install Quarto and run these commands from the repository directory:

```sh
quarto preview
quarto render
```

Quarto writes the rendered site to `docs/`. Review the result and commit the source and generated output to the repository. Do not commit private delegate information, such as passport details or personal addresses.

`build-preview.py` is an optional Pandoc-based generator for the initial standalone HTML; it is not required for the normal Quarto editing workflow.
