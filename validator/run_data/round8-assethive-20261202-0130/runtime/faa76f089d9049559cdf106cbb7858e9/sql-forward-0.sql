SET XACT_ABORT ON; BEGIN TRY BEGIN TRANSACTION; IF OBJECT_ID(N'dbo.OEXP_Asset') IS NOT NULL THROW 51000,'Target table already exists',1;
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
EXEC sys.sp_addextendedproperty @name=N'OrianaCodeGenRun', @value=N'61ce83f823954a4688e54ccf0d4e52b4', @level0type=N'SCHEMA',@level0name=N'dbo',@level1type=N'TABLE',@level1name=N'OEXP_Asset'; COMMIT; END TRY BEGIN CATCH IF @@TRANCOUNT>0 ROLLBACK; THROW; END CATCH;