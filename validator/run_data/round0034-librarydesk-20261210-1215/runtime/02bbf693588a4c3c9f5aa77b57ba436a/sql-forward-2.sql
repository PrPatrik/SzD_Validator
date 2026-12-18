CREATE TABLE [dbo].[OEXP_LibraryDeskReturn]
(
	[ReturnID]		INT IDENTITY(1,1)	NOT NULL,
	[LoanID]		INT			NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_LibraryDeskReturn_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_LibraryDeskReturn] PRIMARY KEY CLUSTERED ([ReturnID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_LibraryDeskReturn] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_LibraryDeskReturn_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskReturn] NOCHECK CONSTRAINT [FK_OEXP_LibraryDeskReturn_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskReturn] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_LibraryDeskReturn_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskReturn] NOCHECK CONSTRAINT [FK_OEXP_LibraryDeskReturn_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskReturn] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_LibraryDeskReturn_LoanID_OEXP_LibraryDeskLoan_LoanID]
    FOREIGN KEY ([LoanID]) REFERENCES [dbo].[OEXP_LibraryDeskLoan] ([LoanID])
GO
ALTER TABLE [dbo].[OEXP_LibraryDeskReturn]
    NOCHECK CONSTRAINT [FK_OEXP_LibraryDeskReturn_LoanID_OEXP_LibraryDeskLoan_LoanID]
GO
