# Cooperative Side Quest

The board shows the featured project and a short list of other cards. Filter by interest, sort the visible portfolio, or compare completed objectives. Open a project for Jacob’s motivation, its synopsis, the objective list, and a note field. The topic suggestions are optional and accept custom topics. A small quest and a step-out message are also available.

## Publish on GitHub Pages

1. In a public repository with Issues enabled and `main` as its default branch, upload `index.html`, `.nojekyll`, `assets/`, `.github/workflows/pages.yml`, and `tools/build_progress.py` at their packaged paths.
2. Under **Settings → Pages**, choose **GitHub Actions** as the source. Run **Publish Side Quest board** from the Actions tab for an initial deployment or a manual refresh. After setup, the workflow also deploys on site changes and labeled milestone updates.
3. Open the deployed URL signed out and test one project and its note flow. The public repository and site are visible to visitors. Keep drafts, friend responses, and contact details in your private files or inbox.
4. For a simple site with embedded benchmarks, you can skip the workflow and use **Deploy from a branch → main / (root)** with `index.html`, `.nojekyll`, and `assets/`.

## Update benchmarks from GitHub

Use GitHub Issues as the shared source for public benchmarks and add those same issues to your GitHub Project alongside your private work. The Project can stay private. The Pages workflow reads only explicitly labeled issues in the Pages repository and excludes locked projects before publishing. It publishes their titles and progress states, and never reads the private Project, inbox, or issue comments.

Visitors can view the Pages site without signing in. In the public repository, signed-in GitHub users can open and comment on issues, while source and project edits require write access. Create a plain-language public issue title, then add `public-progress` and one `project:<id>` label, such as `project:jar-jar` or `project:exit-notes`. Project IDs match the `quests` list in `index.html`.

| Issue state | Website |
| --- | --- |
| Open | Next |
| Open with the `in-progress` label | In progress |
| Closed as completed | Done |
| Closed as not planned | Parked |

Use the private project's synced Status columns to update the linked GitHub issue. The site reads the native issue status and also supports the in-progress label for older issues. Closing an issue as completed or not planned marks it Done or Parked. Once a project has public progress issues, they replace its example benchmarks on the website and appear in issue-number order. Create an issue for each benchmark you still want displayed. Removing `public-progress` removes that issue from the next snapshot. If a project has no labeled issues, the board uses its embedded benchmarks. The standalone HTML always uses the embedded benchmarks when opened from disk.

To add project ideas without expanding the front page, keep an owner-only backlog in the private Project. Edit `quests` and `projectDetails` only when an idea is ready for friends to see. Add a first-person `why` string in `projectDetails` to introduce a project. Leave it out to hide the section. Locked cards get their visitor-facing message from `locked-projects` in `index.html`. Keep their full descriptions, notes, and benchmarks in private files or a private GitHub repository. The blur is decorative. The first five open-ended cards appear by default, in array order.

## Graveyard and revivals

Set `buried:true` on a project in the `quests` list to move it from the active board to the Graveyard. Keep its ID to preserve existing links. Visitors can send a revival pitch for a listed project or name another shelved idea with the Graveyard’s general **Pitch a revival** button. Pitches use the existing Project note flow with the topic **Revival idea** filled in, and they don’t change project status. Remove `buried:true` when you decide to bring a project back. A locked project stays locked in the Graveyard.


## Optional private inbox for notes

Without a form, **Copy message** prepares a text or DM with the project title, optional topic, and note. Friends send it through the channel they already use to reach Jacob.

To collect notes automatically:

1. Create or use a private repository with Issues enabled. In your private GitHub Project, enable **Auto-add to project** for the inbox repository with filter `is:issue is:open`, if that works with your existing workflows.
2. Create a Google Form with the following exact field names. Keep responses and any connected Sheet private. Choose the responder audience you want and check sign-in behavior in a signed-out window.
   - **Quest** (required short answer)
   - **Action** (required multiple choice: `Project note`, `Try a quest`, `Step out`)
   - **Message** (required paragraph)
   - **Name or contact** (optional short answer)
3. Use prefill to get the three `entry.…` keys. Set the published `https://docs.google.com/forms/d/e/…/viewform` URL and those keys in `responseForm` in `index.html`. The topic, if supplied, is included in the **Message** field. Friends review and submit it from the form.
4. Paste `intake.gs` into the form-bound Apps Script editor. In **Project Settings → Script properties**, set `GITHUB_INBOX_REPOSITORY` to `owner/repo` and `GITHUB_INBOX_TOKEN` to a fine-grained token restricted to the private inbox repo with **Issues: Read and write**. Keep script edit access restricted and the token out of the Pages repository.
5. Add one installable trigger for `intakeOnSubmit` with event source **From form** and event type **On form submit**. Submit a test note through the live form and verify the private issue. Google Forms retains the original response if forwarding fails.

The Jar Jar target is the suggested January 7, 2027 print-ready date. The feature uses New Orleans dates and highlights targets within 14 calendar days.

[GitHub Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) · [GitHub Project auto-add](https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/adding-items-automatically) · [Google Forms triggers](https://developers.google.com/apps-script/guides/triggers/installable)

## Typeface

The cream-and-olive board uses a rasterized Shrek title and the bundled Caprasimo typeface. The files are `assets/side-quest-wordmark.png`, `assets/caprasimo-latin.woff`, and `assets/CAPRASIMO-LICENSE.txt`. The spinning card is in the same folder. The earlier Cormorant Garamond font and its SIL Open Font License remain available for the previous theme.
