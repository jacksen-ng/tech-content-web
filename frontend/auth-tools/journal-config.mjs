import { createJournalTransport, createRecoveryJournal } from './recovery-journal.mjs'

export function journalFromEnvironment(pool) {
  const key = process.env.AUTH_JOURNAL_KEY ?? ''
  const transportSecret = process.env.AUTH_JOURNAL_TRANSPORT_SECRET ?? ''
  if (key === process.env.BETTER_AUTH_SECRET || transportSecret === process.env.BETTER_AUTH_SECRET || key === transportSecret) throw new Error('Independent recovery secrets required')
  return createRecoveryJournal({
    pool,
    origin: process.env.BETTER_AUTH_URL,
    environment: process.env.AUTH_JOURNAL_ENVIRONMENT,
    key,
    store: createJournalTransport({ backendURL: process.env.AUTH_BACKEND_URL, secret: transportSecret, allowLocalHttp: process.env.AUTH_JOURNAL_ENVIRONMENT === 'test' && /^http:\/\/localhost(?::[0-9]+)?$/.test(process.env.BETTER_AUTH_URL ?? '') }),
  })
}
