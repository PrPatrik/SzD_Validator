CREATE TABLE [dbo].[OEXP_PurchaseApproval_ManagerApproval]
(
	[ManagerApprovalID]	INT IDENTITY(1,1)	NOT NULL,
	[RequestID]		INT			NULL,
	[Decision]		NVARCHAR(20)		NULL,
	[Comment]		NVARCHAR(1000)		NULL,
	[Done]			BIT			NOT NULL CONSTRAINT [DF_OEXP_PurchaseApproval_ManagerApproval_Done] DEFAULT (0),
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_PurchaseApproval_ManagerApproval_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_PurchaseApproval_ManagerApproval] PRIMARY KEY CLUSTERED ([ManagerApprovalID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_PurchaseApproval_ManagerApproval] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_PurchaseApproval_ManagerApproval_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_PurchaseApproval_ManagerApproval] NOCHECK CONSTRAINT [FK_OEXP_PurchaseApproval_ManagerApproval_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_PurchaseApproval_ManagerApproval] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_PurchaseApproval_ManagerApproval_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_PurchaseApproval_ManagerApproval] NOCHECK CONSTRAINT [FK_OEXP_PurchaseApproval_ManagerApproval_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_PurchaseApproval_ManagerApproval] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_PurchaseApproval_ManagerApproval_RequestID_OEXP_PurchaseApproval_Head_RequestID]
    FOREIGN KEY ([RequestID]) REFERENCES [dbo].[OEXP_PurchaseApproval_Head] ([RequestID])
GO
ALTER TABLE [dbo].[OEXP_PurchaseApproval_ManagerApproval]
    NOCHECK CONSTRAINT [FK_OEXP_PurchaseApproval_ManagerApproval_RequestID_OEXP_PurchaseApproval_Head_RequestID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_PurchaseApproval_ManagerApproval_RequestID_Done]
    ON [dbo].[OEXP_PurchaseApproval_ManagerApproval] ([RequestID], [Done])
    WHERE [Deleted] = 0
GO
