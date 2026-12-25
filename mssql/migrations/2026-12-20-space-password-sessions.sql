-- One row per canvas password entry, behind rotating password grants. Holds no usable secret.
SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
SET ANSI_PADDING ON;
SET ANSI_WARNINGS ON;
SET ARITHABORT ON;
SET CONCAT_NULL_YIELDS_NULL ON;
SET NUMERIC_ROUNDABORT OFF;
SET XACT_ABORT ON;
IF OBJECT_ID(N'dbo.space_password_sessions',N'U') IS NULL
BEGIN
 CREATE TABLE dbo.space_password_sessions (
  id VARCHAR(36) NOT NULL PRIMARY KEY,
  user_id INT NOT NULL REFERENCES dbo.[$(TABLE_USERS)](user_id),
  scope VARCHAR(16) NOT NULL,
  space_id INT NOT NULL,
  auth_session_id VARCHAR(36) NULL,
  rotation BIGINT NOT NULL CONSTRAINT DF_SpacePasswordSession_Rotation DEFAULT 0,
  rotated_at DATETIME2 NULL,
  verified_at DATETIME2 NOT NULL,
  expires_at DATETIME2 NOT NULL,
  revoked_at DATETIME2 NULL
 );
 CREATE INDEX IX_SpacePasswordSession_User ON dbo.space_password_sessions(user_id);
 CREATE INDEX IX_SpacePasswordSession_Expiry ON dbo.space_password_sessions(expires_at);
END;
GO
