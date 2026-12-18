IF OBJECT_ID(N'[dbo].[OEXP_Game]', N'U') IS NULL
BEGIN
	CREATE TABLE [dbo].[OEXP_Game]
	(
		[GameID]			INT IDENTITY(1,1)	NOT NULL,
		[Name]				NVARCHAR(200)		NULL,
		[Amount]			INT					NULL,
		[State]				NVARCHAR(20)		NULL CONSTRAINT [DF_OEXP_Game_State] DEFAULT (N'OutOfStock'),
		[WorkflowID]		INT					NULL,
		[Created]			DATETIME			NULL,
		[CreatedByID]		INT					NULL,
		[LastModified]		DATETIME			NULL,
		[LastModifiedByID]	INT					NULL,
		[Deleted]			TINYINT				NULL CONSTRAINT [DF_OEXP_Game_Deleted] DEFAULT (0),
		CONSTRAINT [FK_OEXP_Game_CreatedByID_FSYS_User_ID] FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID]),
		CONSTRAINT [FK_OEXP_Game_LastModifiedByID_FSYS_User_ID] FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID]),
		CONSTRAINT [PK_OEXP_Game] PRIMARY KEY CLUSTERED ([GameID] ASC)
	)

	ALTER TABLE [dbo].[OEXP_Game] NOCHECK CONSTRAINT [FK_OEXP_Game_CreatedByID_FSYS_User_ID]
	ALTER TABLE [dbo].[OEXP_Game] NOCHECK CONSTRAINT [FK_OEXP_Game_LastModifiedByID_FSYS_User_ID]
END
GO