IF OBJECT_ID(N'[dbo].[OEXP_ExpenseNoteEntry]', N'U') IS NULL
BEGIN
	CREATE TABLE [dbo].[OEXP_ExpenseNoteEntry]
	(
		[EntryID]			INT IDENTITY(1,1)	NOT NULL,
		[Title]				NVARCHAR(200)		NULL,
		[ExpenseDate]		DATE				NULL,
		[Category]			NVARCHAR(20)		NULL,
		[NetAmount]			DECIMAL(12,2)		NULL,
		[NetAmountInput]		NVARCHAR(64)		NULL,
		[VatRate]			INT					NULL,
		[VatAmount]			DECIMAL(12,2)		NULL,
		[GrossAmount]		DECIMAL(12,2)		NULL,
		[Notes]				NVARCHAR(500)		NULL,
		[Created]			DATETIME			NULL,
		[CreatedByID]		INT					NULL,
		[LastModified]		DATETIME			NULL,
		[LastModifiedByID]	INT					NULL,
		[Deleted]			TINYINT				NOT NULL CONSTRAINT [DF_OEXP_ExpenseNoteEntry_Deleted] DEFAULT (0),
		CONSTRAINT [PK_OEXP_ExpenseNoteEntry] PRIMARY KEY CLUSTERED ([EntryID] ASC)
	)
END
GO

IF NOT EXISTS
(
	SELECT 1
	FROM [sys].[foreign_keys]
	WHERE [parent_object_id] = OBJECT_ID(N'[dbo].[OEXP_ExpenseNoteEntry]', N'U')
		AND [name] = N'FK_OEXP_ExpenseNoteEntry_CreatedByID_FSYS_User_ID'
)
BEGIN
	ALTER TABLE [dbo].[OEXP_ExpenseNoteEntry]
		ADD CONSTRAINT [FK_OEXP_ExpenseNoteEntry_CreatedByID_FSYS_User_ID]
		FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
END
GO
ALTER TABLE [dbo].[OEXP_ExpenseNoteEntry] NOCHECK CONSTRAINT [FK_OEXP_ExpenseNoteEntry_CreatedByID_FSYS_User_ID]
GO

IF NOT EXISTS
(
	SELECT 1
	FROM [sys].[foreign_keys]
	WHERE [parent_object_id] = OBJECT_ID(N'[dbo].[OEXP_ExpenseNoteEntry]', N'U')
		AND [name] = N'FK_OEXP_ExpenseNoteEntry_LastModifiedByID_FSYS_User_ID'
)
BEGIN
	ALTER TABLE [dbo].[OEXP_ExpenseNoteEntry]
		ADD CONSTRAINT [FK_OEXP_ExpenseNoteEntry_LastModifiedByID_FSYS_User_ID]
		FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
END
GO
ALTER TABLE [dbo].[OEXP_ExpenseNoteEntry] NOCHECK CONSTRAINT [FK_OEXP_ExpenseNoteEntry_LastModifiedByID_FSYS_User_ID]
GO