create table "auth_journal_cursor" (
  "singleton" boolean primary key default true check ("singleton"),
  "revision" bigint not null check ("revision" > 0),
  "operation_id" uuid not null
);
