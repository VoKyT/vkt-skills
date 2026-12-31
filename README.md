# vkt-skills

How I build web pages with Claude Code: one reference image in, a finished page out, desktop and mobile, with its pictures cut out, its background rebuilt in layers and its characters animated. These are my own skills, exported from the config I use every day.

```
claude plugin marketplace add VoKyT/vkt-skills
claude plugin install vkt-skills@vkt-skills
```

Each skill is then called `/vkt-skills:<name>`, and Claude also loads it by itself when your request matches its description. The skills are written in French, my working language. Claude reads them the same whatever language you talk to it in.

Installed, the plugin adds the descriptions of its 25 skills to every session (`claude plugin details vkt-skills@vkt-skills` gives their cost in tokens). A skill's full text loads only when it runs.

## The map

<img src="assets/map.png" alt="The 33 skills in three families: pages from a reference image, Remote Control sessions, extensions per project" width="900">

Twenty-five skills make and check pages and ship in the plugin, three of them retired. Nine more run my own machine: my phone sessions and the skills each project loads. They are here to read, not to install.

## From a reference image to a page

<img src="assets/page-pipeline.gif" alt="A reference image becomes a page: context file, mockup, isolated elements, layered background, GIFs, checks" width="900">

I draw (or generate) one picture of the page I want. Then:

1. `fouiller-le-contexte` writes a context file first: what the site is, what the page tells, what each object means. Every image prompt starts from it, so a generator never gets "small gentle motions" when the page is about a QA engineer finding a bug.
2. `maquette-par-reference` rebuilds the picture as a page in Claude Design, desktop and mobile, and compares screenshots with the reference until they overlay. The OpenAI image API draws the pictures.
3. `isoler-par-redessin` turns each character or object of the page into its own image on a transparent background. It does not cut the element out: it asks the image API to redraw it alone, from a square crop centred on it. No stray pixels, no half of a neighbour.
4. `composer-le-fond` rebuilds the background in layers instead of keeping the painted one (next section).
5. `animer-en-gif` animates each isolated element in place, as a GIF, and keeps the still original for people who turn motion off.
6. `verifier-montage` checks the assembled page (cut characters, missing glows, flat titles, GIFs too pale, broken text) and loops until it finds zero defects.

`redecrire-un-ecran` handles the case where blocks must leave a generated screen and the rest must take their space: it describes the screen in words and regenerates it from that description, never from the old image.

## A background in layers

<img src="assets/background-layers.gif" alt="The layers of a page background separate one by one, then close back into the finished page" width="900">

A generated page arrives as one flat painting. Text in it cannot be translated, nothing in it can move, and a sky that is 45 % empty looks unfinished. So the background is rebuilt, one layer at a time:

| Layer | Made by | What it holds |
| --- | --- | --- |
| Sky | `composer-le-fond` | a CSS colour, nothing painted |
| Repeated objects | `repeter-en-trois-formes` | three different clouds (or stars), each redrawn alone and placed once by script; 20 to 30 % of the sky stays visible |
| Ground band | `composer-le-fond` | the hill, drawn as a three-piece kit (left end, loop, right end) that stretches to any width |
| Decor | `respecter-les-proportions` | every bush and flower at its real height, measured against the page's reference characters (a bear is one metre) |
| Title shape | `etirer-en-tranches` | the painted shape behind a title (cloud, ribbon, plaque) cut into left cap, repeating loop and right cap, so it stretches to the length of its text in any language |
| Title | the page itself | real text, in any language and any length |
| Characters | `isoler-par-redessin`, `animer-en-gif` | the isolated elements, still or animated, in front |
| Interface | the page itself | real HTML: buttons, panels, text |

## Many pages at once

<img src="assets/orchestra.gif" alt="A main session starts one agent per page; a checker sends each defect back to the agent that made it, until zero" width="900">

`orchestrer-pages` runs several pages through the chain together. The main session writes one brief per page and starts an agent for each, in its own git worktree, and the agents work in parallel. The main session never takes an agent's word for it: it re-runs the checks on every delivery and looks at every screenshot itself. A defect goes back to the agent that made it, with its zoomed capture, until there are none. Then `verifier-montage` runs on every page in French and English, and only then do I see the batch.

`enquete-profil-metier` is the same idea for words: a market survey on a job profile, checked by a fresh agent that keeps what a recruiter would use and drops the rest, then the texts of that profile's page in French and English.

## All the skills

The dots say what a run costs in tokens: ●○○ little more than a normal exchange, ●●○ it reads a lot or generates images, ●●● it starts several agents. "Image API" means it calls a paid image model (see [What you need](#what-you-need)).

| Skill | What it does, and why I keep it | Tokens | Image API |
| --- | --- | --- | --- |
| `maquette-par-reference` | Rebuilds a reference picture as a desktop and mobile page until the screenshots overlay it. The method every other skill here plugs into. | ●●○ | yes |
| `fouiller-le-contexte` | Writes the context file a prompt starts from. A prompt without context gets a generic picture. | ●○○ | no |
| `objets-du-champ-lexical` | Picks the objects that dress an app from the lexical field of its subject (the 50 most associated words): one per block, decor up to ten in all, checked by script. An app looks like what it is about, never default clouds. | ●●○ | no |
| `quatre-dispositions` | Before a new or rebuilt interface is drawn, proposes four truly different layouts as grey wireframes (desktop and phone), scores them out of 10 on measured simplicity criteria (one-click gestures, visible buttons, a fixed "where am I" mark) and recommends the best total, taken by default after 15 minutes without an answer. Style comes only after: restyling a screen three times before its layout was settled cost me four hours. | ●●○ | no |
| `isoler-par-redessin` | Turns one element of a page into its own transparent image by having it redrawn alone. Clean edges without masks. | ●●○ | yes |
| `composer-le-fond` | Rebuilds a page background in layers: CSS sky, sown objects, a stretchable hill, then decor, title and interface. | ●●○ | yes |
| `repeter-en-trois-formes` | Replaces objects a generator repeats (clouds, stars) with three hand-picked shapes sown by script. Variety without regenerating the page. | ●○○ | yes |
| `etirer-en-tranches` | Stretches a painted title shape to its text with a three-piece (or nine-piece) kit. A title survives translation. | ●○○ | yes |
| `respecter-les-proportions` | Places each decor object at its real height against the page's reference characters, and checks it by script. | ●○○ | no |
| `verifier-proportions-ours` | Measures the head and body of two cartoon bears (Yier and Bubu, drawn by someone else, no drawing included), frame by frame, against the project's model sheet, and refuses a stretched head. Written for those two; the method carries over to any mascot. | ●○○ | no |
| `animer-en-gif` | Animates an isolated element in place as a GIF, keeps the still for reduced motion, and handles scroll-in reveals. | ●●○ | yes |
| `verifier-montage` | Checks an assembled page (titles, glows, cut images, GIFs, text, buttons) in a loop until zero defects. | ●●○ | no |
| `lueurs-sans-lenteur` | Keeps every white glow of a page without slowing it down, Safari first: glows baked into image and animation files, card and text glows painted once, frame rate measured under WebKit. A glow is never removed for speed. | ●○○ | no |
| `filmer-l-application` | Films the real app being used (a finger taps, types, scrolls), frame by frame with invented data, for the landing page. Visitors see how it works before they download it. | ●●○ | no |
| `juger-l-application` | Has two fresh judges (UI and UX) score the organisation of a whole app out of 10, all its pages at once: menu, paths between pages, consistency. Under 8, another organisation is proposed before anything moves, and pages are only scored one by one after that. | ●●● | no |
| `accorder-les-formats` | Puts every screen of an app side by side, desktop and phone, and a fresh judge says "same" or "different" on seven lines (surfaces, content, words, buttons, order, alignment, fields). The version left behind is brought in line before I see it. | ●●○ | no |
| `noter-les-blocs` | Has two fresh judges per screen and format (UI: what is seen, UX: what is understood) score every block out of 10 against written grids, and fixes until all score above 7.5, before I see it. | ●●○ | no |
| `classer-les-textes` | Checks that every text sits at the right heading level (H1 to H7) and weight (300, 600, 900): a script lists every text of a site on desktop and phone, the UI judge says keep, move up, move down or change weight, then before/after pictures let me choose. A small bold line often beats a larger light one. | ●●○ | no |
| `tester-comme-qa` | Tests every feature built or fixed in my place, like a QA engineer: several tester agents work in parallel with `playwright-cli` on everything that needs no login, one drives my real Chrome for the signed-in path (sessions take turns through a small hook of mine, not included), and each writes path, expected and observed result, screenshot and status for desktop and phone, and never types credentials or presses a button that costs. I only judge taste. | ●●○ | no |
| `lister-les-situations` | Before code with many paths is written or fixed (calendar slots, payments, access rights), one read-only agent lists every situation that can come in: what the code does, the test that covers it or none. I settle the doubtful ones, and each line becomes a test. | ●●○ | no |
| `orchestrer-pages` | Runs several pages through the chain with one agent per page and a checker. | ●●● | yes |
| `redecrire-un-ecran` | Removes blocks from a generated screen by describing it again and regenerating from the words. | ●●○ | yes |
| `ecran2-en-quatre-ecrans` | Lays out the content screen of a job profile page as four 1080 px screens, end to end: measured image slots, one illustration per slot, a sample deliverable, isolated decor, animated WebP, checks. Built to run overnight on several profiles, one agent each. | ●●● | yes |
| `enquete-profil-metier` | Market survey on a job profile, checked by a fresh agent, then the profile page texts in French and English. | ●●● | no |

Retired, kept as a fallback for pages already made with them:

| Skill | What it did | Replaced by |
| --- | --- | --- |
| `decor-en-calques` | Cut a page's decor into one layer per group by computation (inventory, BiRefNet, analyser). | `isoler-par-redessin` |
| `repeindre-le-fond` | Repainted the background under a mask, the rest of the page kept to the pixel. | `composer-le-fond` |
| `verifier-decoupe` | Checked that a cut into layers had no crumbs and no missing piece. | `verifier-montage` |

## Tied to my machine: to read

These nine live in [`setup/skills/`](setup/skills), outside the plugin. They drive my sessions and my config, so they would do nothing useful on yours, but the ideas travel.

<img src="assets/remote-sessions.gif" alt="Named Claude Code sessions on the PC, driven from the phone; a limit hits, the watcher switches account and relaunches them" width="900">

I drive Claude Code from my phone. Each session is a named tmux window on my PC, reachable through Remote Control.

| Skill | What it does |
| --- | --- |
| `creer-session-rc` | Creates a named Remote Control session that comes back by itself after a WSL or PC restart. |
| `relancer-apres-limite` | The watcher: when a 5-hour or weekly limit stops the sessions, it relaunches them, on the other account when that is allowed. |
| `basculer-compte` | Moves every session to my other Claude account, by hand or for the watcher. |
| `caler-fenetres` | Starts each account's 5-hour window at fixed hours, so the resets land when I expect them. |
| `tournee` | I hand over a list of requests and leave: every question asked once at the start, one agent per task in its own worktree, the work merged and checked by a program, and a stop hook that keeps the session going until the list is done. Its endless mode invents the next batch until I type "stop". |
| `bilan-des-sessions` | Once a week, a program condenses my conversations without any AI, one agent looks for what keeps going wrong, and I get five fixes at most, each tied to the exact line where it happened. Nothing changes until I say so. Inspired by the `retro` skill of [afterburner](https://github.com/ilyasturki/afterburner). |
| `trier-les-journaux` | Every two weeks, before the images in old agent logs are removed to free disk space (73.5 GB the first time), agents read what the logs learned and look at every image: missing lessons get written down, up to 100 useful screenshots go into an album per app, and no image is removed until I say so. |

<img src="assets/extensions.png" alt="From all installed skills to one project's selection: what a session loads, and the tokens it saves" width="900">

I have a few hundred skills installed. Listing all of them in every message costs tokens and blurs which one Claude picks, so each project switches on only what it uses.

| Skill | What it does |
| --- | --- |
| `piocher-extensions` | Adds to a project's selection the plugins and skills it needs. |
| `elaguer-extensions` | Removes from a project's selection what it does not use. |

## What you need

The skills assume tools from my setup. Here is what to install for the plugin to run:

- Claude Code 2.1.341 or later (the skills find their scripts through `${CLAUDE_SKILL_DIR}`).
- [`uv`](https://docs.astral.sh/uv/): every Python script runs as `uv run --with …`, nothing to install by hand.
- An OpenAI API key: it draws the pages and every object, in paid calls that go through the `generate2dmedia` skill of [agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge), installed as a plugin. Put `OPENAI_API_KEY=…` in a `.env` file and point `MAQUETTE_CLE_ENV` at it. The scripts never print it.
- A Google Cloud project with access to Nano Banana 3 for the GIFs and the hill, also paid: `generer-nb3.py` reads `~/.config/maquette-par-reference/nb3.json` (`gcloud`, `projet`, `cle`).
- Access to Claude Design (claude.ai) for the mockups, and Playwright with Chromium for the screenshots.
- For the retired `decor-en-calques` only: an NVIDIA GPU, BiRefNet and rembg.

[`creneau/`](creneau) is a no-op stand-in. At home, heavy scripts book their peak memory in a registry before they run, so that parallel agents do not run out of RAM; here they just run.

The skills keep the examples they were born on, with project names replaced: ACME is my company site, kumo another site, account A and B my two Claude accounts.

## How the pictures are made

Every picture on this page is a small HTML page with an SVG drawn by JavaScript, in [`diagrams/`](diagrams). Each page draws frame `i` on demand. [`render.mjs`](diagrams/render.mjs) opens it in Playwright, photographs every frame, and ffmpeg assembles the frames into a GIF with its own palette.

```
cd diagrams && npm ci && npx playwright install chromium && node render.mjs
```

It needs Node and ffmpeg. `node render.mjs orchestra` renders a single picture.

## Credits

I also use <!-- tiers -->646 skills from 60 sources<!-- /tiers --> written by other people, [Superpowers](https://github.com/obra/superpowers) and [Matt Pocock's skills](https://github.com/mattpocock/skills) above all. Install them from their authors: [CREDITS.md](CREDITS.md) lists every one, by source, with a link.

The idea of this repository, and its layout, come from my friend's [afterburner](https://github.com/ilyasturki/afterburner).

MIT
