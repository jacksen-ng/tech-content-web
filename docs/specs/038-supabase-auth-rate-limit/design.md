# Design — Supabase authentication + global spend fuse

User-facing copy stays Japanese; no emoji (lucide-react for icons). Colors and spacing come from
the existing Tailwind theme tokens (`ink-text`, `ink-muted`, `ink-border`, `ink-surface`,
`accent`) and the `Button` variants already in `components/ui/Button.tsx` — no ad-hoc values.

## Flows

### Flow A — sign in (magic link)

1. Signed-out visitor opens `/workspace`.
2. The gate finds no session and replaces the route with `/login?redirect=/workspace`
   (`router.replace`, so Back does not bounce them into a loop).
3. The visitor enters an email address and presses 「ログインリンクを送信」.
4. The form switches to the **sent** state. Supabase emails a link pointing at
   `/auth/callback?...&redirect=/workspace`.
5. Opening that link loads `/auth/callback`, which exchanges the code for a session and
   `router.replace`s to the `redirect` target (default `/workspace`).
6. `/workspace` now renders normally, and `lib/api.ts` attaches the access token to
   `/chat/stream`.

### Flow B — already signed in

`/workspace` mounts, the gate resolves an existing session from local storage, and the page
renders. The gate's checking state is the only added frame.

### Flow C — sign out

Navbar → 「ログアウト」 → session cleared → `router.replace('/')`.

### Flow D — quota / outage during generation

The user generates as usual; the backend answers 429 (fuse blown) or 503 (counter store down).
`lib/api.ts` already throws `errorData.detail`, which the existing chat error path renders — so
these surface through the current error affordance with **no new UI**.

## Layout & states

### `/login`

Rendered **outside** the `AppShell` chrome — `AppShell` currently bypasses `/` and `/research`;
`/login` and `/auth/callback` join that list. One centered surface, max-width ~26rem, vertically
centered in the viewport. Top to bottom: the existing `home-brand` mark and wordmark, an `h1`, a
one-line description, the email field, the submit button. No card-in-card nesting (§4:
subtractive UI, one primary outer surface).

| State | What renders |
|---|---|
| default | Email input (`type="email"`, `required`, `autoComplete="email"`, autofocus) + solid submit button, enabled |
| submitting | Button disabled, label swaps to 「送信中…」; input disabled |
| sent | Form replaced by a confirmation paragraph naming the address, plus a ghost 「別のアドレスで送信」 button that returns to default |
| error | Inline message below the field in `text-red-600`, field re-enabled, previous input preserved |
| throttled | Same slot as error, distinct copy (Supabase's email rate limit is expected and deserves its own wording) |

Submit is disabled while the field is empty or the value fails the browser's email validity
check, so the only reachable failure is a real send failure. Per **L-012**, the disabled state
guards both the button and the form's `onSubmit` handler — a keyboard Enter must not bypass it.

### `/auth/callback`

No chrome, no branding — it exists for a fraction of a second. Centered 「ログインしています…」
with the same spinner idiom used elsewhere. On failure it renders 「ログインに失敗しました。」
plus a ghost button back to `/login`; it must never leave the user on a blank screen.

### `/workspace` gate

| State | What renders |
|---|---|
| checking | Centered spinner + 「読み込み中…」, occupying the full content area |
| authenticated | The existing workspace, unchanged |
| unauthenticated | Nothing — `router.replace` fires in the same effect |

The checking state is deliberately plain: it appears for one frame in the common case, and a
skeleton of the two-column workspace would be more motion than information.

### Navbar

One ghost `Button` with a lucide-react `LogOut` icon, `aria-label="ログアウト"`, placed to the
right of the existing settings button. Rendered **only** when a session exists, so the public
pages never show a logout control. It reuses `app-settings-button` spacing so the header
rhythm is unchanged.

## Copy

| Key | Japanese |
|---|---|
| login title | ログイン |
| login description | メールアドレスを入力すると、ログイン用のリンクをお送りします。 |
| email label | メールアドレス |
| submit | ログインリンクを送信 |
| submitting | 送信中… |
| sent heading | メールを送信しました |
| sent body | 受信箱のリンクを開くと、ログインが完了します。 |
| resend | 別のアドレスで送信 |
| send error | 送信に失敗しました。しばらくしてからもう一度お試しください。 |
| email throttled | 送信回数の上限に達しました。しばらく待ってからお試しください。 |
| callback pending | ログインしています… |
| callback error | ログインに失敗しました。 |
| back to login | ログイン画面に戻る |
| gate checking | 読み込み中… |
| logout | ログアウト |
| backend 401 | ログインが必要です。 |
| backend 429 (global fuse) | 本日の利用上限に達しました。明日またお試しください。 |
| backend 429 (per-user, when enabled) | 本日の利用回数の上限に達しました。明日またお試しください。 |
| backend 503 (counter store down) | 一時的に利用できません。しばらくしてからお試しください。 |

The two 429 strings differ so the operator can tell from a screenshot which cap tripped. Both
avoid naming a number, so neither goes stale when the env var changes (**L-008**: no count in
framing copy that a config change can falsify).

## Decided by user

- Only `/workspace` sits behind the gate; `/`, `/research`, `/slide`, `/library` stay public.
- Magic link is the only sign-in method; signup is open to anyone with a working inbox.
- No quota counter is displayed in the UI. Nothing renders a remaining-requests number, so
  **L-011** has no surface to be violated on.
