CREATE TABLE [dbo].[OEXP_PurchaseApproval_Head]
(
	[RequestID]		INT IDENTITY(1,1)	NOT NULL,
	[Subject]		NVARCHAR(200)		NULL,
	[Amount]		DECIMAL(12,2)		NULL,
	[AmountInput]		NVARCHAR(64)		NULL,
	[Currency]		NVARCHAR(3)		NULL,
	[Justification]		NVARCHAR(1000)		NULL,
	[Done]			BIT			NOT NULL CONSTRAINT [DF_OEXP_PurchaseApproval_Head_Done] DEFAULT (0),
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_PurchaseApproval_Head_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_PurchaseApproval_Head] PRIMARY KEY CLUSTERED ([RequestID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_PurchaseApproval_Head] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_PurchaseApproval_Head_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_PurchaseApproval_Head] NOCHECK CONSTRAINT [FK_OEXP_PurchaseApproval_Head_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_PurchaseApproval_Head] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_PurchaseApproval_Head_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_PurchaseApproval_Head] NOCHECK CONSTRAINT [FK_OEXP_PurchaseApproval_Head_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_PurchaseApproval_Head_RequestID]
    ON [dbo].[OEXP_PurchaseApproval_Head] ([RequestID])
    INCLUDE ([Amount])
    WHERE [Deleted] = 0
GO
