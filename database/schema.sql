
CREATE TABLE IF NOT EXISTS conversations (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name   TEXT     NOT NULL,
    query           TEXT     NOT NULL,
    intent          TEXT     NOT NULL,
    department      TEXT     NOT NULL DEFAULT '',
    response        TEXT     NOT NULL,
    timestamp       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
