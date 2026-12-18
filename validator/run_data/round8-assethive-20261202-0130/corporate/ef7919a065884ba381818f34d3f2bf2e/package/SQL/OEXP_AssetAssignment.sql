IF OBJECT_ID(N'dbo.OEXP_AssetAssignment', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.OEXP_AssetAssignment (
        Id uniqueidentifier NOT NULL PRIMARY KEY DEFAULT NEWID(),
        AssetId uniqueidentifier NOT NULL REFERENCES dbo.OEXP_Asset(Id),
        EmployeeName nvarchar(200) NOT NULL,
        IssuedAt datetime2 NOT NULL DEFAULT GETUTCDATE(),
        ReturnedAt datetime2 NULL,
        CreatedAt datetime2 NOT NULL DEFAULT GETUTCDATE(),
        UpdatedAt datetime2 NOT NULL DEFAULT GETUTCDATE(),
        Deleted tinyint NOT NULL DEFAULT 0
    );
END;