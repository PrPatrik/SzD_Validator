IF OBJECT_ID(N'[dbo].[OEXP_Purchase]', N'U') IS NULL
BEGIN
	CREATE TABLE [dbo].[OEXP_Purchase]
	(
		[PurchaseID]		INT IDENTITY(1,1)	NOT NULL,
		[GameID]			INT					NULL,
		[Status]			NVARCHAR(20)		NULL CONSTRAINT [DF_OEXP_Purchase_Status] DEFAULT (N'Pending'),
		[WorkflowID]		INT					NULL,
		[Created]			DATETIME			NULL,
		[CreatedByID]		INT					NULL,
		[LastModified]		DATETIME			NULL,
		[LastModifiedByID]	INT					NULL,
		[Deleted]			TINYINT				NULL CONSTRAINT [DF_OEXP_Purchase_Deleted] DEFAULT (0),
		CONSTRAINT [FK_OEXP_Purchase_GameID_OEXP_Game_GameID] FOREIGN KEY ([GameID]) REFERENCES [dbo].[OEXP_Game] ([GameID]),
		CONSTRAINT [FK_OEXP_Purchase_CreatedByID_FSYS_User_ID] FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID]),
		CONSTRAINT [FK_OEXP_Purchase_LastModifiedByID_FSYS_User_ID] FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID]),
		CONSTRAINT [PK_OEXP_Purchase] PRIMARY KEY CLUSTERED ([PurchaseID] ASC)
	)

	ALTER TABLE [dbo].[OEXP_Purchase] NOCHECK CONSTRAINT [FK_OEXP_Purchase_GameID_OEXP_Game_GameID]
	ALTER TABLE [dbo].[OEXP_Purchase] NOCHECK CONSTRAINT [FK_OEXP_Purchase_CreatedByID_FSYS_User_ID]
	ALTER TABLE [dbo].[OEXP_Purchase] NOCHECK CONSTRAINT [FK_OEXP_Purchase_LastModifiedByID_FSYS_User_ID]

	CREATE INDEX [IX_OEXP_Purchase_GameID]
		ON [dbo].[OEXP_Purchase] ([GameID])
		WHERE [Deleted] = 0
END
GO