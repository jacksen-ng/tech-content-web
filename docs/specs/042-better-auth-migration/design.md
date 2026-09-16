# Design — Better Auth migration

## Flows

Public pages stay public. An unauthenticated visitor entering `/workspace` sees `/login`. Submitting an email returns a generic sent state. Email links use the canonical application origin and `/auth/callback#token=...`; client code captures and clears the fragment before showing confirmation. GET/HEAD never redeems it. Clicking confirmation invokes the same-origin POST facade, establishes a Cookie and opens `/workspace`.

The sending address is proposed as `login@auth.jacksen-ng.com`; it need not be an inbox. No Reply-To address is invented. The existing frontend origin remains unchanged so browser-local data stays available. No tracking pixels or rewritten tracked login links.

## Layout and states

Preserve the current simple login layout and typography. Use one primary action per state. Do not add an account-management dashboard.

| Surface | States and behavior |
|---|---|
| Login | Empty/invalid email, submitting, generic sent, cooldown, temporary unavailable; prevent concurrent resubmission |
| Callback | Confirmation, verifying, success, invalid/expired/used link, missing token and old Supabase callback recovery |
| Existing signed-in account on callback | Explicit account-switch warning before confirmation; preserve work in the other tab and require that tab to acknowledge/save before loading another account's workspace |
| Navbar | Loading, signed in, signed out, unavailable; logout reports failure if revocation failed |
| Workspace | Initial auth loading, active, expired and outage; an already-open editor remains visible with save/copy available after auth failure |
| Legacy local data | Offer explicit import into the current account or export; no automatic ownership assignment and no deletion of old keys |
| Account change | Cancel/detach streams, clear old chat refs, isolate account persistence; never save prior in-memory content under the new account automatically |

Session revalidation occurs on focus and same-origin tab notifications. A 503 is an outage state, not proof of logout. Do not retry paid generation automatically after login. Already admitted provider work may continue after browser cancellation.

## Japanese copy

| Purpose | Copy |
|---|---|
| Request | ログインリンクを送信 |
| Accepted | ログイン用のメールを送信しました。メールをご確認ください。 |
| Confirm | このメールを受け取ったアカウントでログインします。 |
| Confirm action | ログインする |
| Switch warning | 別のアカウントでログインすると、編集中の内容は自動では引き継がれません。先に内容を保存してください。 |
| Invalid link | このリンクは無効か、有効期限が切れています。新しいリンクを送信してください。 |
| Old login | ログイン方法が更新されました。新しいログインリンクを送信してください。 |
| Expired editor | ログインの有効期限が切れました。編集中の内容を保存してから、再度ログインしてください。 |
| Unavailable | 一時的にログインを確認できません。編集中の内容を保存して、しばらくしてからお試しください。 |
| Cached old client | ログイン方法が更新されました。編集中の内容を保存またはコピーしてから、ページを再読み込みしてください。 |
| Legacy data | このブラウザーに以前の下書きがあります。 |
| Explicit import/export | このアカウントにコピー / ファイルに保存 |

## Decisions reflected from revision 2

Explicit confirmation, fixed destination, retained public pages, Japanese copy, preserved draft on outage and explicit legacy import. No redesign of guided brief, outline confirmation, article generation or editor layout. Use basic accessible buttons and live status text, not unimplemented menu/dialog interaction contracts.
