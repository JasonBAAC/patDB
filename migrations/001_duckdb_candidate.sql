CREATE TABLE document_revision(document_key VARCHAR, revision INTEGER, raw_sha256 VARCHAR NOT NULL, payload VARCHAR NOT NULL, is_current BOOLEAN NOT NULL, PRIMARY KEY(document_key,revision));
CREATE TABLE applied_events(event_id VARCHAR PRIMARY KEY, applied_at TIMESTAMP NOT NULL);
