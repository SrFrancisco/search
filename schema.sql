CREATE TABLE IF NOT EXISTS code (
    ngram TEXT,
    file TEXT,
    lines_text INT,
    repo TEXT,
    PRIMARY KEY (ngram, file, repo)
);


CREATE TABLE IF NOT EXISTS code_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    lines_text TEXT
);