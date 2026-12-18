CREATE TABLE [dbo].[OEXP_LibraryDeskLoan]
(
	[LoanID]		INT IDENTITY(1,1)	NOT NULL,
	[BookID]		INT			NULL,
	[ReaderName]		NVARCHAR(100)		NULL,
	[LoanedOn]		DATE			NULL,
	[DueOn]			DATE			NULL,
	[ReturnedOn]		DATE			NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_LibraryDeskLoan_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_LibraryDeskLoan] PRIMARY KEY CLUSTERED ([LoanID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_LibraryDeskLoan] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_LibraryDeskLoan_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskLoan] NOCHECK CONSTRAINT [FK_OEXP_LibraryDeskLoan_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskLoan] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_LibraryDeskLoan_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskLoan] NOCHECK CONSTRAINT [FK_OEXP_LibraryDeskLoan_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskLoan] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_LibraryDeskLoan_BookID_OEXP_LibraryDeskBook_BookID]
    FOREIGN KEY ([BookID]) REFERENCES [dbo].[OEXP_LibraryDeskBook] ([BookID])
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskLoan]
    NOCHECK CONSTRAINT [FK_OEXP_LibraryDeskLoan_BookID_OEXP_LibraryDeskBook_BookID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_LibraryDeskLoan_BookID_ReturnedOn_LoanID]
    ON [dbo].[OEXP_LibraryDeskLoan] ([BookID], [ReturnedOn], [LoanID])
    INCLUDE ([DueOn])
    WHERE [Deleted] = 0
GO
