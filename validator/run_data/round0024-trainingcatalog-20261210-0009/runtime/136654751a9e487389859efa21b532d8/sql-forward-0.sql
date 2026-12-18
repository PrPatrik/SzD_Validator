CREATE TABLE [dbo].[OEXP_TrainingCatalogCourse]
(
	[CourseID]		INT IDENTITY(1,1)	NOT NULL,
	[Title]			NVARCHAR(150)		NULL,
	[Level]			NVARCHAR(20)		NULL,
	[Format]		NVARCHAR(20)		NULL,
	[DurationMinutes]	INT			NULL,
	[DurationMinutesInput]	NVARCHAR(64)		NULL,
	[Price]			DECIMAL(9,2)		NULL,
	[PriceInput]		NVARCHAR(64)		NULL,
	[IsActive]		BIT			NOT NULL CONSTRAINT [DF_OEXP_TrainingCatalogCourse_IsActive] DEFAULT (1),
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_TrainingCatalogCourse_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_TrainingCatalogCourse] PRIMARY KEY CLUSTERED ([CourseID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_TrainingCatalogCourse] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TrainingCatalogCourse_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_TrainingCatalogCourse] NOCHECK CONSTRAINT [FK_OEXP_TrainingCatalogCourse_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_TrainingCatalogCourse] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TrainingCatalogCourse_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_TrainingCatalogCourse] NOCHECK CONSTRAINT [FK_OEXP_TrainingCatalogCourse_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_TrainingCatalogCourse_Level_Format_IsActive]
    ON [dbo].[OEXP_TrainingCatalogCourse] ([Level], [Format], [IsActive])
    WHERE [Deleted] = 0
GO
