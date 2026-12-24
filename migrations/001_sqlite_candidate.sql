PRAGMA foreign_keys=ON;
CREATE TABLE document_revision(document_key TEXT NOT NULL, revision INTEGER NOT NULL CHECK(revision>0), raw_sha256 TEXT NOT NULL, payload TEXT NOT NULL, is_current INTEGER NOT NULL CHECK(is_current IN (0,1)), PRIMARY KEY(document_key,revision));
CREATE UNIQUE INDEX one_current ON document_revision(document_key) WHERE is_current=1;
CREATE TABLE outbox(event_id TEXT PRIMARY KEY, document_key TEXT NOT NULL, revision INTEGER NOT NULL, FOREIGN KEY(document_key,revision) REFERENCES document_revision(document_key,revision));
