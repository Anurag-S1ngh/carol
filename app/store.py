"""One SQLite file. The event log is append only and never holds mail text."""
import sqlite3

SCHEMA = """
create table if not exists person (
  id integer primary key,
  email text not null unique,   -- Gmail needs it to look for your reply. Kept nowhere else
  display_name text not null,
  created_at text not null);
create table if not exists waiting (
  id integer primary key,
  person_id integer not null references person(id),
  thread_id text not null,
  message_id text not null,
  waiting_since text not null,
  quote text not null,
  topic text not null,
  letters integer not null default 1,
  signals text not null default '',
  status text not null check (status in ('audition', 'singing', 'wings', 'quiet',
    'answered', 'let_go', 'elsewhere', 'not_a_person')),
  status_reason text not null default '',
  closed_at text);
create unique index if not exists one_open_each on waiting(person_id) where closed_at is null;
create table if not exists asked (  -- the model has judged this thread, as far as this message
  thread_id text primary key,
  message_id text not null,
  verdict text not null check (verdict in ('no', 'useless')));
create table if not exists event (
  id integer primary key,
  at text not null,
  kind text not null,
  waiting_id integer,
  detail text not null default '');
create table if not exists programme (
  id integer primary key,
  night text not null,
  started_at text not null,
  finished_at text,
  seconds real,
  ok integer not null default 0,
  error text not null default '',
  calls text not null default '{}',
  body text);
create table if not exists draft (
  id integer primary key,
  waiting_id integer not null references waiting(id),
  body text not null,
  gmail_draft_id text not null,
  view_url text not null,
  created_at text not null);
create table if not exists stage_try (session text not null, day text not null);
create table if not exists stage_sent (
  session text not null, day text not null, waiting_id integer not null, body text not null);
"""


def connect(path):
    db = sqlite3.connect(path, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("pragma foreign_keys = on")
    db.executescript(SCHEMA)
    return db


def log(db, at, kind, waiting_id=None, detail=""):
    db.execute("insert into event (at, kind, waiting_id, detail) values (?, ?, ?, ?)",
               (at, kind, waiting_id, detail))
