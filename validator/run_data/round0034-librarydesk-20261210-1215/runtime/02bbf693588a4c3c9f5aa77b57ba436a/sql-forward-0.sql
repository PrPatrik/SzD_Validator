CREATE TABLE [dbo].[OEXP_LibraryDeskBook]
(
	[BookID]		INT IDENTITY(1,1)	NOT NULL,
	[Title]			NVARCHAR(200)		NULL,
	[Author]		NVARCHAR(120)		NULL,
	[Status]		NVARCHAR(20)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_LibraryDeskBook_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_LibraryDeskBook] PRIMARY KEY CLUSTERED ([BookID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_LibraryDeskBook] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_LibraryDeskBook_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskBook] NOCHECK CONSTRAINT [FK_OEXP_LibraryDeskBook_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskBook] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_LibraryDeskBook_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskBook] NOCHECK CONSTRAINT [FK_OEXP_LibraryDeskBook_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_LibraryDeskBook_Title_BookID]
    ON [dbo].[OEXP_LibraryDeskBook] ([Title], [BookID])
    WHERE [Deleted] = 0
GO
