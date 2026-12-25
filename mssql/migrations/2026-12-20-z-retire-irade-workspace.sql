-- Apply after deploying Spring/C++ versions that no longer reference IRADE workspaces.
-- Refuses to run while a workspace or a pending VM cleanup still exists. ORCID login data is kept.
SET XACT_ABORT ON;
IF OBJECT_ID(N'dbo.workspace_info', N'U') IS NOT NULL
 EXEC(N'IF EXISTS(SELECT 1 FROM dbo.workspace_info) THROW 51000, ''dbo.workspace_info is not empty'', 1;');
IF OBJECT_ID(N'dbo.workspace_runtime_cleanup', N'U') IS NOT NULL
 EXEC(N'IF EXISTS(SELECT 1 FROM dbo.workspace_runtime_cleanup) THROW 51000, ''dbo.workspace_runtime_cleanup is not empty'', 1;');
DROP TABLE IF EXISTS dbo.workspace_runtime_cleanup;
DROP TABLE IF EXISTS dbo.workspace_info;
IF COL_LENGTH(N'dbo.auth_orcid_attempts', N'workspace_id') IS NOT NULL
 ALTER TABLE dbo.auth_orcid_attempts DROP COLUMN workspace_id;
GO
