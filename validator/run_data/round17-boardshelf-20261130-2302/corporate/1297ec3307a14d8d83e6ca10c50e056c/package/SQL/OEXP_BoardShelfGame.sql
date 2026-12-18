IF OBJECT_ID(N'[dbo].[OEXP_BoardShelfGame]', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[OEXP_BoardShelfGame]
    (
        [GameID] INT IDENTITY(1,1) NOT NULL,
        -- Native forms persist inactive drafts before validating the completed record.
        [Name] NVARCHAR(200) NULL,
        [Category] NVARCHAR(20) NULL,
        [MinPlayers] INT NULL,
        [MinPlayersInput] NVARCHAR(64) NULL,
        [MaxPlayers] INT NULL,
        [MaxPlayersInput] NVARCHAR(64) NULL,
        [DurationMinutes] INT NULL,
        [DurationMinutesInput] NVARCHAR(64) NULL,
        [Owned] BIT NOT NULL CONSTRAINT [DF_OEXP_BoardShelfGame_Owned] DEFAULT (0),
        [Notes] NVARCHAR(1000) NULL,
        [Created] DATETIME NULL,
        [CreatedByID] INT NULL,
        [LastModified] DATETIME NULL,
        [LastModifiedByID] INT NULL,
        [Deleted] TINYINT NOT NULL CONSTRAINT [DF_OEXP_BoardShelfGame_Deleted] DEFAULT (0),
        CONSTRAINT [PK_OEXP_BoardShelfGame] PRIMARY KEY CLUSTERED ([GameID] ASC),
        CONSTRAINT [CK_OEXP_BoardShelfGame_Name] CHECK ([Deleted] <> 0 OR ([Name] IS NOT NULL AND LEN(LTRIM(RTRIM([Name]))) > 0)),
        CONSTRAINT [CK_OEXP_BoardShelfGame_Category] CHECK ([Deleted] <> 0 OR ([Category] IS NOT NULL AND [Category] COLLATE Latin1_General_100_BIN2 IN (N'Family', N'Strategy', N'Party') AND DATALENGTH([Category]) = 2 * LEN([Category]))),
        CONSTRAINT [CK_OEXP_BoardShelfGame_MinPlayers] CHECK ([Deleted] <> 0 OR ([MinPlayers] IS NOT NULL AND [MinPlayers] BETWEEN 1 AND 20)),
        CONSTRAINT [CK_OEXP_BoardShelfGame_MaxPlayers] CHECK ([Deleted] <> 0 OR ([MaxPlayers] IS NOT NULL AND [MaxPlayers] BETWEEN 1 AND 20)),
        CONSTRAINT [CK_OEXP_BoardShelfGame_DurationMinutes] CHECK ([Deleted] <> 0 OR ([DurationMinutes] IS NOT NULL AND [DurationMinutes] BETWEEN 1 AND 600)),
        CONSTRAINT [CK_OEXP_BoardShelfGame_PlayerRange] CHECK ([Deleted] <> 0 OR [MinPlayers] <= [MaxPlayers])
    )
END
GO

IF NOT EXISTS
(
    SELECT 1 FROM [sys].[foreign_keys]
    WHERE [parent_object_id] = OBJECT_ID(N'[dbo].[OEXP_BoardShelfGame]', N'U')
        AND [name] = N'FK_OEXP_BoardShelfGame_CreatedByID_FSYS_User_ID'
)
BEGIN
    ALTER TABLE [dbo].[OEXP_BoardShelfGame]
        ADD CONSTRAINT [FK_OEXP_BoardShelfGame_CreatedByID_FSYS_User_ID]
        FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
END
GO

IF NOT EXISTS
(
    SELECT 1 FROM [sys].[foreign_keys]
    WHERE [parent_object_id] = OBJECT_ID(N'[dbo].[OEXP_BoardShelfGame]', N'U')
        AND [name] = N'FK_OEXP_BoardShelfGame_LastModifiedByID_FSYS_User_ID'
)
BEGIN
    ALTER TABLE [dbo].[OEXP_BoardShelfGame]
        ADD CONSTRAINT [FK_OEXP_BoardShelfGame_LastModifiedByID_FSYS_User_ID]
        FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
END
GO
