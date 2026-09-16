create table "auth_import" (
  "source_id" text primary key,
  "user_id" text not null unique references "user" ("id"),
  "record_hash" text not null,
  "snapshot_at" timestamptz not null,
  "imported_at" timestamptz not null default CURRENT_TIMESTAMP
);
