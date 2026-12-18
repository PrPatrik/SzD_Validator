CREATE TABLE [dbo].[OEXP_MeterReadingRead]
(
	[ReadID]		INT IDENTITY(1,1)	NOT NULL,
	[PreviousValue]		INT			NULL,
	[PreviousValueInput]	NVARCHAR(64)		NULL,
	[CurrentValue]		INT			NULL,
	[CurrentValueInput]	NVARCHAR(64)		NULL,
	[UnitPrice]		DECIMAL(9,4)		NULL,
	[UnitPriceInput]	NVARCHAR(64)		NULL,
	[Consumption]		INT			NULL,
	[Cost]			DECIMAL(18,4)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_MeterReadingRead_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_MeterReadingRead] PRIMARY KEY CLUSTERED ([ReadID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_MeterReadingRead] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_MeterReadingRead_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_MeterReadingRead] NOCHECK CONSTRAINT [FK_OEXP_MeterReadingRead_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_MeterReadingRead] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_MeterReadingRead_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_MeterReadingRead] NOCHECK CONSTRAINT [FK_OEXP_MeterReadingRead_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_MeterReadingRead_ReadID]
    ON [dbo].[OEXP_MeterReadingRead] ([ReadID] DESC)
    WHERE [Deleted] = 0
GO
