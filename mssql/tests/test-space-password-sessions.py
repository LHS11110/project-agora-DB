#!/usr/bin/env python3
"""SQL Server regression: the password session migration matches what Spring validates and can be re-run."""
import argparse
from pathlib import Path
import subprocess
import uuid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--container', default='agora-mssql')
    args = parser.parse_args()
    migration = (Path(__file__).resolve().parents[1] / 'migrations/2026-12-20-space-password-sessions.sql').read_text()
    name = 'space_password_sessions_' + uuid.uuid4().hex[:12]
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
        sql("CREATE TABLE dbo.users (user_id INT IDENTITY(1,1) NOT NULL PRIMARY KEY);\nINSERT INTO dbo.users DEFAULT VALUES;\nGO\n", name)
        sql(migration, name)
        sql("""
INSERT INTO dbo.space_password_sessions(id,user_id,scope,space_id,verified_at,expires_at)
 VALUES('a',1,'canvas',12,SYSUTCDATETIME(),DATEADD(HOUR,4,SYSUTCDATETIME()));
GO
""", name)
        sql(migration, name)
        sql("""
IF (SELECT COUNT(*) FROM dbo.space_password_sessions WHERE rotation=0 AND revoked_at IS NULL)<>1 THROW 51000,'Row lost on re-run',1;
BEGIN TRY
 INSERT INTO dbo.space_password_sessions(id,user_id,scope,space_id,verified_at,expires_at) VALUES('b',99,'canvas',1,SYSUTCDATETIME(),SYSUTCDATETIME());
 THROW 51001,'Unknown user accepted',1;
END TRY
BEGIN CATCH
 IF ERROR_NUMBER()<>547 THROW;
END CATCH;
GO
""", name)
    finally:
        if created:
            sql(f"ALTER DATABASE [{name}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [{name}];\nGO\n")
    print('PASS password session migration')


if __name__ == '__main__':
    main()
