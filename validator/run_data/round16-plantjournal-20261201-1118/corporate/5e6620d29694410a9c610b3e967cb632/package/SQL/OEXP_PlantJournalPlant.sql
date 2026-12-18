IF OBJECT_ID(N'[dbo].[OEXP_PlantJournalPlant]', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[OEXP_PlantJournalPlant]
    (
        [PlantID] INT IDENTITY(1,1) NOT NULL,
        -- Native forms persist inactive drafts before validating the completed record.
        [Name] NVARCHAR(200) NULL,
        [Variety] NVARCHAR(200) NULL,
        [Location] NVARCHAR(200) NULL,
        [Created] DATETIME NULL,
        [CreatedByID] INT NULL,
        [LastModified] DATETIME NULL,
        [LastModifiedByID] INT NULL,
        [Deleted] TINYINT NOT NULL CONSTRAINT [DF_OEXP_PlantJournalPlant_Deleted] DEFAULT (0),
        CONSTRAINT [PK_OEXP_PlantJournalPlant] PRIMARY KEY CLUSTERED ([PlantID] ASC),
        CONSTRAINT [CK_OEXP_PlantJournalPlant_Name] CHECK ([Deleted] <> 0 OR ([Name] IS NOT NULL AND LEN(LTRIM(RTRIM([Name]))) > 0))
    )
END
GO

IF NOT EXISTS
(
    SELECT 1 FROM [sys].[foreign_keys]
    WHERE [parent_object_id] = OBJECT_ID(N'[dbo].[OEXP_PlantJournalPlant]', N'U')
        AND [name] = N'FK_OEXP_PlantJournalPlant_CreatedByID_FSYS_User_ID'
)
BEGIN
    ALTER TABLE [dbo].[OEXP_PlantJournalPlant]
        ADD CONSTRAINT [FK_OEXP_PlantJournalPlant_CreatedByID_FSYS_User_ID]
        FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
END
GO

IF NOT EXISTS
(
    SELECT 1 FROM [sys].[foreign_keys]
    WHERE [parent_object_id] = OBJECT_ID(N'[dbo].[OEXP_PlantJournalPlant]', N'U')
        AND [name] = N'FK_OEXP_PlantJournalPlant_LastModifiedByID_FSYS_User_ID'
)
BEGIN
    ALTER TABLE [dbo].[OEXP_PlantJournalPlant]
        ADD CONSTRAINT [FK_OEXP_PlantJournalPlant_LastModifiedByID_FSYS_User_ID]
        FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
END
GO
