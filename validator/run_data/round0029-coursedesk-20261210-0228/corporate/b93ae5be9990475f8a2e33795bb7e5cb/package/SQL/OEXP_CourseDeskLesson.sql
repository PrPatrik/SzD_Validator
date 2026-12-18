CREATE TABLE [dbo].[OEXP_CourseDeskLesson]
(
	[LessonID]		INT IDENTITY(1,1)	NOT NULL,
	[CourseID]		INT			NULL,
	[Position]		INT			NULL,
	[PositionInput]		NVARCHAR(64)		NULL,
	[Title]			NVARCHAR(150)		NULL,
	[DurationMinutes]	INT			NULL,
	[DurationMinutesInput]	NVARCHAR(64)		NULL,
	[LessonType]		NVARCHAR(20)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_CourseDeskLesson_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_CourseDeskLesson] PRIMARY KEY CLUSTERED ([LessonID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_CourseDeskLesson] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_CourseDeskLesson_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_CourseDeskLesson] NOCHECK CONSTRAINT [FK_OEXP_CourseDeskLesson_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_CourseDeskLesson] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_CourseDeskLesson_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_CourseDeskLesson] NOCHECK CONSTRAINT [FK_OEXP_CourseDeskLesson_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_CourseDeskLesson] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_CourseDeskLesson_CourseID_OEXP_CourseDeskCourse_CourseID]
    FOREIGN KEY ([CourseID]) REFERENCES [dbo].[OEXP_CourseDeskCourse] ([CourseID])
GO
ALTER TABLE [dbo].[OEXP_CourseDeskLesson]
    NOCHECK CONSTRAINT [FK_OEXP_CourseDeskLesson_CourseID_OEXP_CourseDeskCourse_CourseID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_CourseDeskLesson_CourseID_Position_LessonID]
    ON [dbo].[OEXP_CourseDeskLesson] ([CourseID], [Position], [LessonID])
    INCLUDE ([DurationMinutes], [LessonType])
    WHERE [Deleted] = 0
GO
