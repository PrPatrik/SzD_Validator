CREATE TABLE [dbo].[OEXP_PassLogPass]
(
	[PassID]		INT IDENTITY(1,1)	NOT NULL,
	[HolderName]		NVARCHAR(100)		NULL,
	[PassName]		NVARCHAR(100)		NULL,
	[ValidFrom]		DATE			NULL,
	[ValidTo]		DATE			NULL,
	[Price]			DECIMAL(9,2)		NULL,
	[PriceInput]		NVARCHAR(64)		NULL,
	[ValidDays]		INT			NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_PassLogPass_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_PassLogPass] PRIMARY KEY CLUSTERED ([PassID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_PassLogPass] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_PassLogPass_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_PassLogPass] NOCHECK CONSTRAINT [FK_OEXP_PassLogPass_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_PassLogPass] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_PassLogPass_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_PassLogPass] NOCHECK CONSTRAINT [FK_OEXP_PassLogPass_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_PassLogPass_ValidFrom_PassID]
    ON [dbo].[OEXP_PassLogPass] ([ValidFrom] DESC, [PassID] DESC)
    WHERE [Deleted] = 0
GO
