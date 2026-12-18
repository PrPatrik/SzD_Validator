CREATE TABLE [dbo].[OEXP_OrderPadOrder]
(
	[OrderID]		INT IDENTITY(1,1)	NOT NULL,
	[OrderNumber]		NVARCHAR(30)		NULL,
	[CustomerName]		NVARCHAR(120)		NULL,
	[Status]		NVARCHAR(20)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_OrderPadOrder_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_OrderPadOrder] PRIMARY KEY CLUSTERED ([OrderID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_OrderPadOrder] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_OrderPadOrder_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_OrderPadOrder] NOCHECK CONSTRAINT [FK_OEXP_OrderPadOrder_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_OrderPadOrder] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_OrderPadOrder_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_OrderPadOrder] NOCHECK CONSTRAINT [FK_OEXP_OrderPadOrder_LastModifiedByID_FSYS_User_ID]
GO
