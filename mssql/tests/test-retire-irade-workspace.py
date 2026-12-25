#!/usr/bin/env python3
"""SQL Server regression: retiring IRADE workspaces refuses to lose data, can be re-run and keeps ORCID logins."""
import argparse
from pathlib import Path
import subprocess
import uuid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--container', default='agora-mssql')
    args = parser.parse_args()
    migrations = Path(__file__).resolve().parents[1] / 'migrations'
    retire = (migrations / '2026-12-20-z-retire-irade-workspace.sql').read_text()
    name = 'retire_irade_workspace_' + uuid.uuid4().hex[:12]
    command = [
        'docker', 'exec', '-i', args.container, '/bin/bash', '-lc',
        'export SQLCMDPASSWORD="$MSSQL_SA_PASSWORD"; exec /opt/mssql-tools18/bin/sqlcmd "$@"',
        'sqlcmd', '-S', 'localhost', '-U', 'sa', '-C', '-b', '-I', '-v', 'TABLE_USERS=users',
    ]

    def sql(text, database='master'):
        result = subprocess.run(command + ['-d', database], input=text, text=True, capture_output=True)
        if result.returncode:
            raise RuntimeError((result.stdout + result.stderr)[-2000:])
        return result.stdout

    created = False
    try:
        sql(f"CREATE DATABASE [{name}];\nGO\n")
        created = True
        sql("""
CREATE TABLE dbo.redis_server (redis_id INT NOT NULL PRIMARY KEY);
CREATE TABLE dbo.cpp_server (server_id INT NOT NULL PRIMARY KEY);
CREATE TABLE dbo.users (user_id INT NOT NULL PRIMARY KEY, email VARCHAR(255) NULL);
GO
""", name)
        sql((migrations / '2026-11-13-irade-orcid.sql').read_text(), name)
        sql((migrations / '2026-11-13-irade-workspace.sql').read_text(), name)
        sql("""
INSERT INTO dbo.workspace_info DEFAULT VALUES;
INSERT INTO dbo.auth_orcid_attempts(id,browser_hash,expires_at,consumed) VALUES('a','b',SYSUTCDATETIME(),0);
GO
""", name)
        try:
            sql(retire, name)
        except RuntimeError as refused:
            assert 'workspace_info is not empty' in str(refused), refused
        else:
            raise AssertionError('Dropped a table that still held a workspace')
        sql("IF OBJECT_ID(N'dbo.workspace_info',N'U') IS NULL THROW 51001,'Table lost',1;\nDELETE FROM dbo.workspace_info;\nGO\n", name)
        for _ in range(2):
            sql(retire, name)
        sql("""
IF OBJECT_ID(N'dbo.workspace_info',N'U') IS NOT NULL OR OBJECT_ID(N'dbo.workspace_runtime_cleanup',N'U') IS NOT NULL THROW 51002,'Workspace table left',1;
IF COL_LENGTH(N'dbo.auth_orcid_attempts',N'workspace_id') IS NOT NULL THROW 51003,'Column left',1;
IF (SELECT COUNT(*) FROM dbo.auth_orcid_attempts)<>1 OR COL_LENGTH(N'dbo.users',N'orcid') IS NULL THROW 51004,'ORCID data lost',1;
GO
""", name)
    finally:
        if created:
            sql(f"ALTER DATABASE [{name}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [{name}];\nGO\n")
    print('PASS IRADE workspace retirement')


if __name__ == '__main__':
    main()
