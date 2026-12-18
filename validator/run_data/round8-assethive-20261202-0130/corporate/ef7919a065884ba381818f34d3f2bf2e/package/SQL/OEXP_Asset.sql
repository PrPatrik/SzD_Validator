IF OBJECT_ID(N'dbo.OEXP_Asset', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.OEXP_Asset (
        Id uniqueidentifier NOT NULL PRIMARY KEY DEFAULT NEWID(),
        CategoryId uniqueidentifier NOT NULL REFERENCES dbo.OEXP_AssetCategory(Id),
        Name nvarchar(200) NOT NULL,
        Manufacturer nvarchar(200) NULL,
        Model nvarchar(200) NULL,
        SerialNumber nvarchar(200) NULL,
        ServiceTag nvarchar(200) NULL,
        PurchaseDate datetime2 NULL,
        WarrantyExpiry datetime2 NULL,
        Status nvarchar(30) NOT NULL DEFAULT N'Available',
        LicenseQuantity int NULL,
        CreatedAt datetime2 NOT NULL DEFAULT GETUTCDATE(),
        UpdatedAt datetime2 NOT NULL DEFAULT GETUTCDATE(),
        Deleted tinyint NOT NULL DEFAULT 0
    );
END;