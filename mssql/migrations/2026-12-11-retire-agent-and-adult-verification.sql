-- Apply after deploying Spring/C++ versions that no longer reference AI agent terms or adult verification columns.
IF OBJECT_ID(N'dbo.agent_term_decisions', N'U') IS NOT NULL
    DROP TABLE dbo.agent_term_decisions;
IF OBJECT_ID(N'dbo.agent_terms', N'U') IS NOT NULL
    DROP TABLE dbo.agent_terms;
IF COL_LENGTH(N'dbo.[$(TABLE_USERS)]', N'adult_verified_at') IS NOT NULL
    ALTER TABLE dbo.[$(TABLE_USERS)] DROP COLUMN adult_verified_at;
IF COL_LENGTH(N'dbo.[$(TABLE_USERS)]', N'adult_verification_attempt') IS NOT NULL
    ALTER TABLE dbo.[$(TABLE_USERS)] DROP COLUMN adult_verification_attempt;
IF COL_LENGTH(N'dbo.[$(TABLE_USERS)]', N'adult_verification_expires_at') IS NOT NULL
    ALTER TABLE dbo.[$(TABLE_USERS)] DROP COLUMN adult_verification_expires_at;
GO
