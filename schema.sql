CREATE TABLE IF NOT EXISTS code (
    ngram TEXT,
    file TEXT,
    lines_text TEXT,
    repo TEXT,
    PRIMARY KEY (ngram, file, repo)
);
