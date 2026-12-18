IF OBJECT_ID(N'[dbo].[OEXP_PlantJournalCare]', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[OEXP_PlantJournalCare]
    (
        [CareID] INT IDENTITY(1,1) NOT NULL,
        -- Native forms persist inactive drafts before validating the completed record.
        [PlantID] INT NULL,
        [CareDate] DATE NULL,
        [Activity] NVARCHAR(20) NULL,
        [WaterMl] DECIMAL(8,2) NULL,
        [WaterMlInput] NVARCHAR(64) NULL,
        [Notes] NVARCHAR(1000) NULL,
        [Created] DATETIME NULL,
        [CreatedByID] INT NULL,
        [LastModified] DATETIME NULL,
        [LastModifiedByID] INT NULL,
        [Deleted] TINYINT NOT NULL CONSTRAINT [DF_OEXP_PlantJournalCare_Deleted] DEFAULT (0),
        CONSTRAINT [PK_OEXP_PlantJournalCare] PRIMARY KEY CLUSTERED ([CareID] ASC),
        CONSTRAINT [CK_OEXP_PlantJournalCare_PlantID] CHECK ([Deleted] <> 0 OR [PlantID] IS NOT NULL),
        CONSTRAINT [CK_OEXP_PlantJournalCare_CareDate] CHECK ([Deleted] <> 0 OR [CareDate] IS NOT NULL),
        CONSTRAINT [CK_OEXP_PlantJournalCare_Activity] CHECK ([Deleted] <> 0 OR ([Activity] IS NOT NULL AND [Activity] COLLATE Latin1_General_100_BIN2 IN (N'Watering', N'Feeding', N'Repotting') AND DATALENGTH([Activity]) = 2 * LEN([Activity]))),
        CONSTRAINT [CK_OEXP_PlantJournalCare_WaterMl] CHECK ([WaterMl] IS NULL OR [WaterMl] BETWEEN 0.01 AND 10000.00),
        CONSTRAINT [FK_OEXP_PlantJournalCare_PlantID] FOREIGN KEY ([PlantID]) REFERENCES [dbo].[OEXP_PlantJournalPlant] ([PlantID])
    )
END
GO

IF NOT EXISTS
(
    SELECT 1 FROM [sys].[foreign_keys]
    WHERE [parent_object_id] = OBJECT_ID(N'[dbo].[OEXP_PlantJournalCare]', N'U')
        AND [name] = N'FK_OEXP_PlantJournalCare_CreatedByID_FSYS_User_ID'
)
BEGIN
    ALTER TABLE [dbo].[OEXP_PlantJournalCare]
        ADD CONSTRAINT [FK_OEXP_PlantJournalCare_CreatedByID_FSYS_User_ID]
        FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
END
GO

IF NOT EXISTS
(
    SELECT 1 FROM [sys].[foreign_keys]
    WHERE [parent_object_id] = OBJECT_ID(N'[dbo].[OEXP_PlantJournalCare]', N'U')
        AND [name] = N'FK_OEXP_PlantJournalCare_LastModifiedByID_FSYS_User_ID'
)
BEGIN
    ALTER TABLE [dbo].[OEXP_PlantJournalCare]
        ADD CONSTRAINT [FK_OEXP_PlantJournalCare_LastModifiedByID_FSYS_User_ID]
        FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
END
GO
