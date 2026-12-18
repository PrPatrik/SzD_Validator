CREATE TABLE [dbo].[OEXP_StockGuardItem]
(
	[ItemID]		INT IDENTITY(1,1)	NOT NULL,
	[ItemCode]		NVARCHAR(30)		NULL,
	[ItemName]		NVARCHAR(120)		NULL,
	[MinStock]		INT			NULL,
	[MinStockInput]		NVARCHAR(64)		NULL,
	[CurrentStock]		INT			NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_StockGuardItem_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_StockGuardItem] PRIMARY KEY CLUSTERED ([ItemID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_StockGuardItem] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_StockGuardItem_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_StockGuardItem] NOCHECK CONSTRAINT [FK_OEXP_StockGuardItem_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_StockGuardItem] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_StockGuardItem_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_StockGuardItem] NOCHECK CONSTRAINT [FK_OEXP_StockGuardItem_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_StockGuardItem_ItemCode_ItemID]
    ON [dbo].[OEXP_StockGuardItem] ([ItemCode], [ItemID])
    WHERE [Deleted] = 0
GO
