CREATE TABLE [dbo].[OEXP_StockGuardMovement]
(
	[MovementID]		INT IDENTITY(1,1)	NOT NULL,
	[ItemID]		INT			NULL,
	[Direction]		NVARCHAR(3)		NULL,
	[Quantity]		INT			NULL,
	[QuantityInput]		NVARCHAR(64)		NULL,
	[MovedOn]		DATE			NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_StockGuardMovement_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_StockGuardMovement] PRIMARY KEY CLUSTERED ([MovementID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_StockGuardMovement] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_StockGuardMovement_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_StockGuardMovement] NOCHECK CONSTRAINT [FK_OEXP_StockGuardMovement_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_StockGuardMovement] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_StockGuardMovement_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_StockGuardMovement] NOCHECK CONSTRAINT [FK_OEXP_StockGuardMovement_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_StockGuardMovement] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_StockGuardMovement_ItemID_OEXP_StockGuardItem_ItemID]
    FOREIGN KEY ([ItemID]) REFERENCES [dbo].[OEXP_StockGuardItem] ([ItemID])
GO
ALTER TABLE [dbo].[OEXP_StockGuardMovement]
    NOCHECK CONSTRAINT [FK_OEXP_StockGuardMovement_ItemID_OEXP_StockGuardItem_ItemID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_StockGuardMovement_ItemID_MovedOn_MovementID]
    ON [dbo].[OEXP_StockGuardMovement] ([ItemID], [MovedOn] DESC, [MovementID] DESC)
    INCLUDE ([Direction], [Quantity])
    WHERE [Deleted] = 0
GO
