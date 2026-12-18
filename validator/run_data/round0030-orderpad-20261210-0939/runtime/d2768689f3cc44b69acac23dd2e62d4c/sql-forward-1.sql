CREATE TABLE [dbo].[OEXP_OrderPadLine]
(
	[LineID]		INT IDENTITY(1,1)	NOT NULL,
	[OrderID]		INT			NULL,
	[ProductName]		NVARCHAR(120)		NULL,
	[Quantity]		INT			NULL,
	[QuantityInput]		NVARCHAR(64)		NULL,
	[UnitPrice]		DECIMAL(9,2)		NULL,
	[UnitPriceInput]	NVARCHAR(64)		NULL,
	[LineTotal]		DECIMAL(18,2)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_OrderPadLine_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_OrderPadLine] PRIMARY KEY CLUSTERED ([LineID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_OrderPadLine] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_OrderPadLine_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_OrderPadLine] NOCHECK CONSTRAINT [FK_OEXP_OrderPadLine_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_OrderPadLine] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_OrderPadLine_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_OrderPadLine] NOCHECK CONSTRAINT [FK_OEXP_OrderPadLine_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_OrderPadLine] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_OrderPadLine_OrderID_OEXP_OrderPadOrder_OrderID]
    FOREIGN KEY ([OrderID]) REFERENCES [dbo].[OEXP_OrderPadOrder] ([OrderID])
GO
ALTER TABLE [dbo].[OEXP_OrderPadLine]
    NOCHECK CONSTRAINT [FK_OEXP_OrderPadLine_OrderID_OEXP_OrderPadOrder_OrderID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_OrderPadLine_OrderID_LineTotal_LineID]
    ON [dbo].[OEXP_OrderPadLine] ([OrderID], [LineTotal] DESC, [LineID])
    WHERE [Deleted] = 0
GO
