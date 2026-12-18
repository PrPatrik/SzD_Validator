CREATE TABLE [dbo].[OEXP_ParcelPointParcel]
(
	[ParcelID]		INT IDENTITY(1,1)	NOT NULL,
	[TrackingNumber]	NVARCHAR(40)		NULL,
	[RecipientName]		NVARCHAR(100)		NULL,
	[ReceivedOn]		DATE			NULL,
	[WeightGrams]		INT			NULL,
	[WeightGramsInput]	NVARCHAR(64)		NULL,
	[Notes]			NVARCHAR(500)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_ParcelPointParcel_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_ParcelPointParcel] PRIMARY KEY CLUSTERED ([ParcelID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_ParcelPointParcel] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_ParcelPointParcel_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_ParcelPointParcel] NOCHECK CONSTRAINT [FK_OEXP_ParcelPointParcel_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_ParcelPointParcel] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_ParcelPointParcel_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_ParcelPointParcel] NOCHECK CONSTRAINT [FK_OEXP_ParcelPointParcel_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_ParcelPointParcel_ReceivedOn_ParcelID]
    ON [dbo].[OEXP_ParcelPointParcel] ([ReceivedOn] DESC, [ParcelID] DESC)
    WHERE [Deleted] = 0
GO
