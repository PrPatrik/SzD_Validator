CREATE TABLE [dbo].[OEXP_CourseDeskCourse]
(
	[CourseID]		INT IDENTITY(1,1)	NOT NULL,
	[CourseName]		NVARCHAR(120)		NULL,
	[CourseCode]		NVARCHAR(20)		NULL,
	[MaxParticipants]	INT			NULL,
	[MaxParticipantsInput]	NVARCHAR(64)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_CourseDeskCourse_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_CourseDeskCourse] PRIMARY KEY CLUSTERED ([CourseID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_CourseDeskCourse] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_CourseDeskCourse_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_CourseDeskCourse] NOCHECK CONSTRAINT [FK_OEXP_CourseDeskCourse_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_CourseDeskCourse] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_CourseDeskCourse_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_CourseDeskCourse] NOCHECK CONSTRAINT [FK_OEXP_CourseDeskCourse_LastModifiedByID_FSYS_User_ID]
GO
