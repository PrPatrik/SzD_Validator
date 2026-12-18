CREATE TABLE [dbo].[OEXP_FuelLogFill]
(
	[FillID]		INT IDENTITY(1,1)	NOT NULL,
	[FilledOn]		DATE			NULL,
	[OdometerKm]		INT			NULL,
	[OdometerKmInput]	NVARCHAR(64)		NULL,
	[Liters]		DECIMAL(7,2)		NULL,
	[LitersInput]		NVARCHAR(64)		NULL,
	[TotalPrice]		DECIMAL(9,2)		NULL,
	[TotalPriceInput]	NVARCHAR(64)		NULL,
	[UnitPrice]		DECIMAL(12,4)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_FuelLogFill_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_FuelLogFill] PRIMARY KEY CLUSTERED ([FillID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_FuelLogFill] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_FuelLogFill_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_FuelLogFill] NOCHECK CONSTRAINT [FK_OEXP_FuelLogFill_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_FuelLogFill] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_FuelLogFill_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_FuelLogFill] NOCHECK CONSTRAINT [FK_OEXP_FuelLogFill_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_FuelLogFill_FilledOn_FillID]
    ON [dbo].[OEXP_FuelLogFill] ([FilledOn] DESC, [FillID] DESC)
    WHERE [Deleted] = 0
GO
