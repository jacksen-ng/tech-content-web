# Frontend Design Language (tech-content-web)

> Internal dev doc. For future-me: open this file and you should be able to recall, within 5 minutes, what the UI is supposed to feel like, which tokens to use, and which design questions are still open.
> Functional scope and module decisions live in `CLAUDE.md` §3/§7. This file only answers "what does the surface look like, why does it look that way, what is still undesigned."

---

## 0. One-paragraph summary

An editorial workspace UI for **Japanese-language writers**, product name **Tech Content**. Monochrome, typography-led, intentionally quiet. The aesthetic borrows from print editorial tools (think long-form publishing rather than chat apps) so the writer's prose stays the loudest thing on screen. Two living references: the `design_code/editorial-ink/` prototype (which fixes the visual language — note that the prototype's English copy and Latin-only typography are replaced here with a Japanese stack) and `CLAUDE.md` §7 (which fixes the v1 feature set). Where the prototype falls short of §7 — notably the critique panel and inline annotations — those are flagged as open design questions in §8, not silently invented here.

---

## 1. Design intent

The UI exists for three audiences (`CLAUDE.md` §3) and each one constrains the surface:

| Audience | What they need from the UI | Design consequence |
|---|---|---|
| Thesis advisor | Sees the research contribution, not "another ChatGPT wrapper" | Quality findings must be visually adjacent to the prose they reference, not hidden behind a tab |
| Seminar juniors | Onboard in under a minute | No login, no settings, no empty-state explanations the user has to read |
| Author (dogfooding) | Produces text the author would publish | Output area must respect prose typography, not flatten it into chat bubbles |

Design north star: **the draft is the product**. Chrome (navbar, controls) is a frame, never the focus.

---

## 2. Visual language

### 2.1 Color tokens

Declared in `globals.css` under Tailwind v4 `@theme`. Six tokens, all greyscale.

| Token | Hex | Used for |
|---|---|---|
| `--color-ink-bg` | `#FFFFFF` | Default page and panel background |
| `--color-ink-sidebar` | `#F8F9FA` | Hover-fill on outline buttons (token name retained for stability after the sidebar was removed) |
| `--color-ink-border` | `#E9ECEF` | All hairlines (panel borders, dividers, input borders) |
| `--color-ink-text` | `#1A1A1A` | Default body text |
| `--color-ink-muted` | `#6C757D` | Secondary text, inactive nav, micro-labels |
| `--color-ink-accent` | `#000000` | Active state, solid buttons, primary CTAs |

Hard rule: **do not introduce colored tokens in v1** (no green for success, no red for error). Status is communicated through copy and weight, not hue. Color is a thesis-defense lever held in reserve for the critique panel once that surface is designed (§8).

### 2.2 Typography

Three families, all loaded via `next/font/google` in `app/layout.tsx`:

- **Noto Sans JP** (300/400/500/700) — `--font-sans-jp`, all Japanese body, UI, and headings
- **Inter** (300/400/500/600) — `--font-sans-latin`, Latin numerals, code, and any Latin-only text inside primarily-Latin contexts
- **Space Grotesk** (700, italic) — `--font-display`, reserved for the brand wordmark "Tech Content" only

Default body and UI use `font-sans-jp`. Latin glyphs inside Japanese sentences inherit the Noto Sans JP Latin subset — this harmonizes better with kana/kanji than swapping into Inter mid-sentence. Use Inter only for visually Latin-only surfaces (e.g. large numerals in the future analytics panel).

Patterns:

- Brand wordmark **"Tech Content"** is always italic Space Grotesk, always Latin script. Whether to use katakana テックコンテンツ instead is an open question (§8)
- Micro-labels (e.g. `編集者`, `あなた`, `ステージ:`) use `text-[10px] font-medium tracking-wide text-ink-muted`. The prototype's English `uppercase tracking-widest` pattern does **not** carry over: Japanese has no upper/lowercase distinction and faux-uppercasing kana looks broken. The Japanese-equivalent quiet-meta-info treatment is small size + medium weight + light tracking. Keep this consistent so the eye learns to skip it
- Headings (`h1`–`h4`) use `font-sans-jp` at heavier weight (`font-medium` or `font-semibold`) with `tracking-tight`. Space Grotesk is **not** applied to Japanese headings — it has no JP glyphs
- Output prose uses `@tailwindcss/typography` via the `.markdown-body` class (`prose prose-slate prose-headings:tracking-tight`). The prototype's `prose-headings:font-display` rule is dropped for Japanese — heading typography in generated drafts stays in Noto Sans JP
- Output body copy keeps the "in-progress draft" treatment at 90% opacity (`text-ink-text/90`). The prototype's `italic` is dropped — Japanese has no meaningful italic form and synthetic italic on kana/kanji renders as a slant that reads as a font-rendering bug, not as emphasis

### 2.3 Spacing, borders, radii

- Hairlines only: `border border-ink-border` (1px). No shadows, no 2px borders, no glow
- Border radius: `rounded-md` for inputs and buttons, `rounded-full` only for the circular Send icon button
- Container padding: `px-8 py-4` (navbar), `p-8` (Intent column), `p-12` (Output column). The Output column is deliberately roomier — it reinforces "the draft is the product"

### 2.4 Selection

`selection:bg-black selection:text-white` on the root container. Inverted, full-contrast — matches the editorial monochrome.

---

## 3. Layout shell

Two persistent regions at all times:

```
+---------------------------------------------------------------+
| Navbar (full width)                                           |
+-----------------------+---------------------------------------+
| Intent column (400px) | Output column (1fr)                   |
|                       |                                       |
|                       |                                       |
+-----------------------+---------------------------------------+
```

- **Navbar** — `border-b`, holds wordmark, tab nav, action cluster. Always visible, full viewport width
- **Workspace** — horizontal split: Intent column is fixed-width 400px, Output column takes the remainder. Both panels scroll independently (`overflow-y-auto`)

The split ratio is intentional: the Output column must always be more than half the viewport. If the viewport is too narrow to honor that, treat it as out-of-spec — mobile is out of scope for v1 per `CLAUDE.md` §7.

The prototype's 256px left sidebar was removed: it carried no content in v1 and the empty rail wasted horizontal real estate. If project/document context navigation becomes necessary later, it should re-enter as a collapsible panel, not a permanent rail.

---

## 4. Component inventory

### 4.1 Nav tab

Horizontal text-only tabs, katakana by default, mapped to Next.js routes:

| Slot | Label | Route | v1 status |
|---|---|---|---|
| Workspace | `ワークスペース` | `/` | Functional — chat + draft preview |
| Library | `ライブラリ` | `/library` | Layout-only — placeholder cards, waits for backend scraper |
| Style Guide | `スタイルガイド` | `/style-guide` | Layout-only — placeholder prompt cards, real content TBD |

Active tab is full-black with an animated underline (see §5). Inactive tabs are `text-ink-muted` with hover to black. Active state is derived from `usePathname()` in `Navbar`; tabs render as `<Link>` so route transitions are client-side and the `layoutId="activeTab"` underline animates between routes.

The original prototype also showed `アーカイブ` and `アナリティクス` placeholder tabs. Both were removed once the live tab count dropped to three — the trade-off of "feel like a finished product" no longer paid for the noise of dead links. If they return later they need real functionality, not chrome.

### 4.2 Action buttons (three variants)

| Variant | Treatment | Used for | Default label |
|---|---|---|---|
| Ghost | `p-2 text-ink-muted hover:text-black`, icon-only | History, Settings, Send | (icon only) |
| Outline | `border border-ink-border px-4 py-1.5 text-sm font-medium hover:bg-ink-sidebar` | Export | `エクスポート` |
| Solid | `bg-black text-white px-4 py-1.5 text-sm font-medium hover:bg-zinc-800` | Publish, Send (circular variant) | `公開` |

Disabled state is `disabled:bg-ink-muted` on solid buttons. No separate disabled treatment for ghost/outline — they simply do nothing when not actionable.

The prototype's English caps-vs-sentence-case distinction (`UPPERCASE` for global actions, sentence case for local) does **not** carry over: Japanese has no uppercase. The distinction is collapsed into the **variant** alone — Solid for the primary global action, Outline for secondary global, Ghost for local icon actions. One signal, not two.

Label register defaults to a mix: kanji (`公開`) for the primary publish-style action because it carries native visual weight, katakana (`エクスポート`) for technical operations that have no clean kanji form. Whether to make the action cluster fully katakana for visual consistency is an open question (§8).

### 4.3 Stage breadcrumb

Three labels rendered as `text-[10px] font-medium tracking-wide`. Active stage is `text-black`, inactive are `opacity-40`. Transitions are color-only — no progress bar, no checkmarks. The flow is linear and forward-only in v1; reverse navigation is an open question (§8).

Default label form is katakana, chosen to match the prototype's tight visual rhythm:

| Stage (concept) | Default label | Kanji alternative |
|---|---|---|
| Gather | `ギャザー` | `収集` |
| Intent | `インテント` | `意図` |
| Draft | `ドラフト` | `草稿` |

Whichever script is chosen, the three labels must use the same script — no mixing kanji and katakana within one breadcrumb row.

### 4.4 Editor textarea + Send

Standard `<textarea>` with `border border-ink-border`, focus ring `focus:ring-1 focus:ring-black`. Placeholder: `入力してください…`. The Send button is absolutely positioned bottom-right inside the textarea wrapper as a circular solid black button.

The labels *above* the textarea (`編集者`, `あなた`) plus a question prompt (`何を書きますか？`) are part of the component — they are not optional decoration. The pattern frames the input as a conversation turn rather than a form field.

Copy register defaults to **です/ます polite**, matching mainstream product-UI tone in Japanese. A more assertive editorial-magazine register (`だ/である`) is listed as an open question (§8).

### 4.5 Output panel and skeleton

Empty state: low-opacity (`opacity-10`) skeleton lines plus a single line of copy. Default copy:

- Idle: `書きたいことを教えてください。`
- Generating: `ライターが考え中…`

The skeleton stays static — no shimmer animation. Stillness is part of the editorial feel.

Output state: max-width `max-w-2xl` centered column, generous line-height (`leading-relaxed`). The width cap matters — it preserves readable line length for Japanese prose (especially because Japanese has no word-spacing to absorb extra width). Do not stretch output to fill the column.

### 4.6 Library page (`/library`)

Three-column grid; each column is one official-blog source. Sources for the current visual demo:

- `Google Developer Blog`
- `Anthropic Claude Code`
- `OpenAI Codex`

Source names stay in Latin (they're brand names). Each column shows a small Japanese caption underneath explaining what the source publishes. Below the header sits an empty-state card with the static low-opacity skeleton pattern (reused from §4.5) and a single line of copy `コンテンツは準備中です。` The empty card is a stand-in for `PostCard` once the backend scraper is wired up.

Layout: `max-w-6xl mx-auto`, `grid-cols-3 gap-8`, vertical scroll inside the column when content exceeds viewport height. Page padding `px-12 py-10` matches the Workspace's roomier sense of breathing room.

Note: the source list shown in this tab is **tentative for visual demo** and intentionally diverges from the locked-in backend scraper sources in `CLAUDE.md` §4 (which remain Anthropic engineering / OpenAI research / DeepMind). Whether to formally migrate `CLAUDE.md` §4 to the new list is deferred until the backend scraper is built.

### 4.7 Style Guide page (`/style-guide`)

Two-column grid of `PromptCard`s. v1 ships 6 placeholder cards; the real prompt content fills in later without changing layout.

`PromptCard` shape:
- Title (`text-lg font-medium`) — e.g. `プロンプトパターン 1`
- Description (`text-sm text-ink-muted`) — e.g. `説明の準備中。`
- Bordered prompt-text block with `bg-ink-sidebar` quiet surface — e.g. `プロンプトの例は準備中です。`
- Outline-variant `コピー` button bottom-right — **no-op in v1** (no real prompt to copy). Kept as the affordance shape so the layout doesn't shift when clipboard logic lands

Layout: `max-w-5xl mx-auto`, `grid-cols-2 gap-6`. Cards are flat — no shadow, no shimmer, no hover effect beyond the button's own. Stillness applies here too.

---

## 5. Motion rules

Animation library is `motion` (`motion/react`). Rules:

| Pattern | Where it fires | Why |
|---|---|---|
| `layoutId="activeTab"` underline | Switching nav tabs | Communicates continuity — the same indicator slides, it isn't recreated |
| `AnimatePresence` with `mode="wait"` | Output panel swap between placeholder ↔ generated content | Prevents the two states from cross-fading on top of each other |
| `initial={{opacity:0,y:10}} animate={{opacity:1,y:0}}` | Output content appears | Subtle settle, ~150ms; never spring physics |

Hard rules:
- No spring-bouncy motion anywhere. Editorial surfaces don't bounce
- No motion on hover/focus states beyond color transitions. The hover layer is information, not entertainment
- No entrance animations on persistent chrome (navbar) — it was already there

---

## 6. Markdown rendering

Output drafts are rendered via `@tailwindcss/typography`'s `prose` classes, scoped under `.markdown-body`:

```css
.markdown-body {
  @apply prose prose-slate max-w-none prose-headings:font-display prose-headings:tracking-tight;
}
```

Notes:
- `prose-slate` because slate's greys harmonize with the `ink-` tokens; the default `prose` palette tends warmer
- `max-w-none` because width is controlled by the Output column wrapper, not the prose plugin
- `prose-headings:font-display` keeps Space Grotesk on `h1`–`h4` inside markdown too — otherwise headings inside generated drafts would silently revert to Inter

When the critique panel ships (§8), code-fence styling becomes load-bearing — the prototype has no code blocks in its output yet, so the current `prose` defaults are untested for code-to-prose ratio rendering.

---

## 7. Interaction states (canonical)

| State | Treatment |
|---|---|
| Hover (text) | `hover:text-black transition-colors` |
| Hover (outline button) | `hover:bg-ink-sidebar` |
| Hover (solid button) | `hover:bg-zinc-800` |
| Focus (input) | `focus:outline-none focus:ring-1 focus:ring-black` |
| Disabled (solid) | `disabled:bg-ink-muted` |
| Generating | Send button stays solid black but un-clickable; placeholder copy swaps to "Writer is thinking…" |

There is intentionally no "error" state designed yet. Error handling surface is part of the critique/feedback work (§8).

---

## 8. Open design questions (do NOT decide unilaterally)

These are surfaces required by `CLAUDE.md` §7 but absent from the prototype, plus Japanese-UI choices that have multiple defensible answers. Per `CLAUDE.md` §11 + §10, propose options before implementing.

**Surface gaps (carried over from prototype):**

1. **Critique panel placement.** Side-by-side third column? Slide-in over Output? Inline-only? The thesis hinges on critique being *visually adjacent* to the prose it references — a separate tab is explicitly wrong
2. **Inline annotation pattern.** Margin notes, footnote markers, hover popovers, or underline+tooltip? Must accommodate three axes (Structural / Audience Fit / Performance) without making the prose unreadable. Japanese-specific consideration: ruby (`<ruby>`) is sometimes used for inline gloss but tends to feel didactic — likely the wrong vocabulary here
3. **Three-axis rendering.** How is each axis visualized? Z-score bars? Sparklines against the corpus? Plain numbers with a one-line explainer? `CLAUDE.md` §5 + §11 is unresolved on whether Performance Prediction is a third axis or a separate "predicted reception" surface — the visual treatment must hold both possibilities
4. **Uncertainty disclosure for Performance Prediction.** A number alone overclaims. Confidence interval? "Predicted band" with verbal qualifier? Explicit "予測値であり計測値ではありません" label?
5. **Onboarding hint in empty Intent column.** First-time user lands on an empty textarea with one line of copy. Add example prompts? An animated typing demo? Or trust the question prompt as enough?
7. **Stage reverse-navigation.** Stages move forward only in the prototype. v1 will probably need "back to Intent" after seeing a draft — UX pattern undecided
8. **One-click revise affordance.** §7 calls for it; no design exists. Floating button? Inline next to each Finding? Top of the Output column?
9. **Light-only vs dark-mode.** Prototype is light-only. `CLAUDE.md` §7 says "pick one and ship it" — defaulting to light unless overridden, but worth confirming

**Japanese UI register choices (need lock-in before any final copy pass):**

10. **Wordmark script.** Default: Latin `Tech Content` in italic Space Grotesk. Alternative: katakana `テックコンテンツ` (loses the italic-display treatment but reads as fully native). Common Japanese-tech precedent (Mercari → メルカリ keeps Latin as primary) favors the default
11. **Stage label script.** Default: katakana (`ギャザー / インテント / ドラフト`) preserves visual rhythm. Kanji (`収集 / 意図 / 草稿`) reads more semantically but visually heavier. English (`Gather / Intent / Draft`) is also viable since stage labels are meta-chrome
12. **Action button register consistency.** Current default mixes kanji (`公開`) and katakana (`エクスポート`). Option A: keep the mix (each label uses the most natural script for its meaning). Option B: all katakana (`パブリッシュ / エクスポート`) for visual consistency in the action cluster. Option C: all kanji where possible (`公開 / 出力`)
13. **Tone register.** Default: です/ます polite. Alternative: だ/である assertive (more magazine-editorial, less product-app). The product's positioning as "editorial workspace, not chat tool" arguably supports だ/である, but です/ます is safer for first-time advisor/junior users
14. **Micro-label language.** Default: Japanese (`編集者 / あなた / ステージ:`). Alternative: keep these in English even when surrounding copy is Japanese — this is a real pattern in high-end Japanese editorial UI where Latin labels signal "chrome, ignore me". Lower-risk to start Japanese; revisit if labels feel too loud

---

## 9. Out of scope (anti-scope-creep list)

- Mobile / responsive breakpoints — `CLAUDE.md` §7
- Multi-language UI — `CLAUDE.md` §7
- Theme switching at runtime
- Custom illustrations or imagery — the design is text and hairlines, full stop
- Export-target visual polish (Qiita/Zenn layout previews) — `CLAUDE.md` §7
- Login / account UI — `CLAUDE.md` §7
