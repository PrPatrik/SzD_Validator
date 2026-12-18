CREATE TABLE [dbo].[OEXP_TimeSheetEntry]
(
	[EntryID]		INT IDENTITY(1,1)	NOT NULL,
	[ProjectID]		INT			NULL,
	[WorkedOn]		DATE			NULL,
	[Hours]			DECIMAL(5,2)		NULL,
	[HoursInput]		NVARCHAR(64)		NULL,
	[Activity]		NVARCHAR(20)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_TimeSheetEntry_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_TimeSheetEntry] PRIMARY KEY CLUSTERED ([EntryID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_TimeSheetEntry] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TimeSheetEntry_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_TimeSheetEntry] NOCHECK CONSTRAINT [FK_OEXP_TimeSheetEntry_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_TimeSheetEntry] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TimeSheetEntry_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_TimeSheetEntry] NOCHECK CONSTRAINT [FK_OEXP_TimeSheetEntry_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_TimeSheetEntry] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TimeSheetEntry_ProjectID_OEXP_TimeSheetProject_ProjectID]
    FOREIGN KEY ([ProjectID]) REFERENCES [dbo].[OEXP_TimeSheetProject] ([ProjectID])
GO
ALTER TABLE [dbo].[OEXP_TimeSheetEntry]
    NOCHECK CONSTRAINT [FK_OEXP_TimeSheetEntry_ProjectID_OEXP_TimeSheetProject_ProjectID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_TimeSheetEntry_ProjectID_WorkedOn_EntryID]
    ON [dbo].[OEXP_TimeSheetEntry] ([ProjectID], [WorkedOn] DESC, [EntryID])
    INCLUDE ([Hours])
    WHERE [Deleted] = 0
GO
