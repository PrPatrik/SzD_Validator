CREATE TABLE [dbo].[OEXP_TimeSheetProject]
(
	[ProjectID]		INT IDENTITY(1,1)	NOT NULL,
	[ProjectName]		NVARCHAR(120)		NULL,
	[HourBudget]		INT			NULL,
	[HourBudgetInput]	NVARCHAR(64)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_TimeSheetProject_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_TimeSheetProject] PRIMARY KEY CLUSTERED ([ProjectID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_TimeSheetProject] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TimeSheetProject_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_TimeSheetProject] NOCHECK CONSTRAINT [FK_OEXP_TimeSheetProject_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_TimeSheetProject] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TimeSheetProject_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_TimeSheetProject] NOCHECK CONSTRAINT [FK_OEXP_TimeSheetProject_LastModifiedByID_FSYS_User_ID]
GO
