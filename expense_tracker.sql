CREATE DATABASE expense_tracker;

-- Table for the type of account (credit card, checking, savings)
CREATE TABLE accounts(
    id              SERIAL PRIMARY KEY,
    name            TEXT NOT NULL UNIQUE,
    institution     TEXT NOT NULL,
    account_type    TEXT NOT NULL CHECK(account_type IN ('checking', 'savings', 'credit_card')),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- table for each CSV file imported 
CREATE TABLE import_batches(
    id              SERIAL PRIMARY KEY,
    account_id      INTEGER NOT NULL REFERENCES accounts(id),
    filename        TEXT NOT NULL,
    imported_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    rows_in_file    INTEGER NOT NULL DEFAULT 0,
    rows_inserted   INTEGER NOT NULL DEFAULT 0,
    rows_skipped_duplicate   INTEGER NOT NULL DEFAULT 0
);

-- Table for each category
CREATE TABLE categories(
    id      SERIAL PRIMARY KEY,
    name    TEXT NOT NULL UNIQUE
);
-- Insert each category into the category table
INSERT INTO categories(name)
VALUES('Entertainment'),('Transport'), ('Dining'), ('Shopping'), ('Groceries'), ('Bills/Utilities'), ('Medical'), ('Travel/Vacation'),('Income'),('Transfer');


CREATE TABLE transactions(
    id              SERIAL PRIMARY KEY,
    account_id      INTEGER NOT NULL REFERENCES accounts(id),
    import_batch_id INTEGER REFERENCES import_batches(id) ON DELETE CASCADE,
    posted_date     DATE NOT NULL,
    amount          NUMERIC(12,2) NOT NULL,
    raw_description TEXT NOT NULL,
    description     TEXT NOT NULL,
    category_id     INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    category_source TEXT CHECK (category_source IN ('rule', 'manual')),
    fingerprint     TEXT NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (account_id, fingerprint)

);

CREATE INDEX idx_transactions_date ON transactions (posted_date);
CREATE INDEX idx_transactions_category ON transactions (category_id);

CREATE TABLE category_rules (
    id          SERIAL PRIMARY KEY,
    pattern     TEXT NOT NULL,
    match_type  TEXT NOT NULL DEFAULT 'contains' CHECK (match_type IN ('contains', 'starts_with', 'regex')),
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    priority    INTEGER NOT NULL DEFAULT 100
);

-- Inserts values of name, institution, and what type of account into the accounts table
INSERT INTO accounts (name, institution, account_type)
VALUES ('Chase Card', 'Chase', 'credit_card')


-- Inserts starter values for the rules table
INSERT INTO category_rules (pattern, category_id)
SELECT v.pattern, c.id
FROM (VALUES
    ('PIZZA HUT', 'Dining'),
    ('JIMMY JOHN', 'Dining'),
    ('LITTLE CAESARS', 'Dining'),
    ('WENDY', 'Dining'),
    ('DOORDASH', 'Dining'),
    ('GRUBHUB', 'Dining'),
    ('SUNOCO', 'Transport')
) AS v(pattern, category_name)
JOIN categories c ON lower(c.name) = lower(v.category_name);

SELECT id, name FROM accounts;



SELECT id, name, institution, account_type FROM accounts;

SELECT r.pattern, c.name AS category
FROM category_rules r
JOIN categories c ON c.id = r.category_id
ORDER BY c.name, r.pattern;