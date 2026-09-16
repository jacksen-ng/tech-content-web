# Security maintenance — locally verified

Date: 2026-09-16. The user approved local security upgrading and instructed continuation toward production cutover, while expressly reserving commit and push for their later confirmation. The isolated candidate passed the local checks below and its manifests were applied locally. The original approved Better Auth/pg/type pins remain unchanged. Production is unchanged.

## Problem and proposal

The before/after authentication dependency audits contain the same nine affected packages: one critical, six high, one moderate and one low. These are pre-existing findings. Retaining them as a note does not resolve release readiness. Upgrade `next` and `eslint-config-next` together from 16.1.3 to exact 16.3.5, then refresh the affected transitive packages within their existing parent ranges. No new application feature, direct dependency, UI behavior or cloud deployment is proposed.

The npm registry returned the exact Next packages under the official vercel/next.js repository with MIT licensing and integrity metadata. Next 16.3.5 requires Node >=20.9.0 and accepts React/React DOM 19; current deployment Node 24 and current React 19.2.3 satisfy those declared peers. Registry compatibility is not a substitute for behavioral regression testing. The [official Next.js AVIF advisory](https://github.com/vercel/next.js/security/advisories/GHSA-2xp9-vwfh-vxw4) lists the affected 16.x versions below 16.3.3. The application uses next/image; no claim of observed exploitation is made.

## Concrete candidate set

| Package | Verified candidate | Constraint |
|---|---|---|
| `next`, `eslint-config-next`, `@next/eslint-plugin-next` | 16.3.5 | First two are direct pins; plugin follows matching config |
| `postcss` | 8.5.23 | Next's new declared pin; refresh other compatible copies too |
| `sharp` | 0.35.4 | Satisfies Next's optional range; inspect all resolved platform packages |
| `nanoid` | 3.3.18 | Fits existing PostCSS 3.x ranges |
| `baseline-browser-mapping` | 2.11.0 | Fits existing Next/Browserslist 2.x ranges |
| `brace-expansion` | 1.1.18 and 5.0.9 | Keep separate major lines required by the two minimatch parents |
| `browserslist` | 4.28.7 | Fits Babel's existing 4.x range |
| `js-yaml` | 4.3.2 | Fits ESLint's existing 4.x range |
| `@babel/core` | 7.29.7 | Fits React-hooks lint plugin's existing 7.x range; do not adopt Babel 8 |

All listed candidate versions were found in the live npm registry with the expected upstream repository and integrity metadata. An initially guessed Babel 7.29.1 does not exist; the full registry version list identified 7.29.7 instead. It was not installed or added to the manifest. The approved compatible-range refresh subsequently resolved newer versions: nanoid 3.3.19, baseline-browser-mapping 2.11.24, brace-expansion 1.1.21/5.0.12 and browserslist 4.29.0. Babel core stays 7.29.7; several Babel siblings resolved 7.29.8. No Babel 8 or other unexpected major-line change was adopted.

## Executed evidence

All 70 changed unique package/version artifacts were matched to fresh npm metadata, exact tarball URLs and integrity hashes, with repository/license/deprecation/install-script metadata reviewed before installation. The only newly introduced package names are official Sharp optional platform artifacts `@img/sharp-freebsd-wasm32` and `@img/sharp-webcontainers-wasm32`. The obsolete nested Next PostCSS copy was deduplicated. Installation used the reviewed lock with lifecycle scripts disabled in a dedicated Node 24 container/dependency volume.

- npm audit: **0 affected packages**, compared with the unchanged pre-auth/post-auth baseline of **9** (1 critical, 6 high, 1 moderate, 1 low). No introduced or residual advisory was reported by this scanner at this checkpoint; this is not a blanket security guarantee.
- Node 24.21.0, Next 16.3.5 production build and TypeScript: pass. This Docker run is Linux on the local Docker architecture; it does not claim Vercel execution or architecture parity.
- Lifecycle, shared limits, import/export, runtime mail/admission, recovery and client-race proofs: **65 test entries passed** (includes parent entries).
- Focused lint of server auth, client auth/stream, auth UI/routes and test/tools: pass. Previously recorded unrelated full-lint failures remain separate.
- Actual upgraded standalone server on localhost:3430, separate PostgreSQL database and fixture inbox on 3431: **6 HTTP test entries passed**, including method/origin/alias/oversize/scanner/sanitization checks.
- Browser: explicit login confirmation cleared the fragment; account A's exact multiline draft was saved and explicitly reopened after reload; logout from another tab stopped an active slow stream and retained the mounted editor; account B's draft list was empty while account A's old editor retained its text. No real email or model request was sent.

The prior proof service on 3420/3421 remains intact. Candidate fixture copies changed only their test ports. Evidence is retained under `/tmp/tcw-auth042/security-upgrade/` and dedicated Docker volumes. Named code/security-review tools remain unavailable; these focused checks do not represent those named gates passing.

## Authorized sequence if approved

1. Preserve the current manifests/audit evidence and use a separate container workspace/dependency volume for the candidate. Do not replace the currently running proof environment.
2. Resolve the proposed exact direct pins and compatible transitive updates without lifecycle scripts; inspect the complete lockfile diff. Verify every newly resolved package/version against the live registry and upstream provenance before installation. If a new major, unexpected source or incompatible peer is needed, stop for a separate decision.
3. Install only the reviewed lockfile in the container, using the minimal necessary lifecycle behavior. Keep Better Auth 1.7.5, pg 8.23.0 and @types/pg 8.23.1 pinned.
4. Compare npm audit results to the recorded baseline; list residual and introduced advisories explicitly. Do not equate package count with exploitability or hide non-production tooling findings.
5. Run Node 24 production build/TypeScript, focused lint, auth lifecycle/runtime/recovery/HTTP proofs and browser login/account/draft/stream regression checks against the recreated candidate service. Existing unrelated full-lint failures remain separately identified.
6. Apply the validated manifest/lock changes locally and update evidence. Git mutations, cloud deployment and production cutover still require their own scope.

## Acceptance and fallback

No newly introduced advisory; each original finding is removed or has an explicitly reviewed residual disposition. Build and auth/browser behavior must pass with the candidate artifact actually running. A framework upgrade cannot be considered safe solely because the new version is outside an advisory range.

If verification fails, preserve the failed candidate/evidence and keep the prior local proof service intact. Do not publish the candidate. Any Git rollback, file deletion, volume deletion or production reversal remains subject to its applicable approval. There is no automatic production update.

Local execution is approved. Do not commit or push until the user reviews and explicitly confirms. Production cutover remains dependent on the full migration/recovery/release checks; local upgrade approval is not evidence that those checks passed.
