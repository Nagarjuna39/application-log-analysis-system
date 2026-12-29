-- Optional SQL Server schema equivalent.
-- The application uses SQLAlchemy and can connect to SQL Server via DATABASE_URL.
CREATE TABLE log_events (
    id INT IDENTITY(1,1) PRIMARY KEY,
    [timestamp] DATETIME2 NULL,
    [level] VARCHAR(20) NOT NULL,
    service VARCHAR(100) NULL,
    message NVARCHAR(MAX) NOT NULL,
    source_file VARCHAR(255) NOT NULL,
    fingerprint CHAR(64) NOT NULL,
    is_resolved BIT NOT NULL DEFAULT 0,
    resolution_note NVARCHAR(MAX) NULL
);

CREATE INDEX IX_log_events_level_timestamp ON log_events([level], [timestamp]);
CREATE INDEX IX_log_events_fingerprint ON log_events(fingerprint);
