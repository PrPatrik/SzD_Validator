CREATE TABLE [dbo].[OEXP_ParkingSpotSpot]
(
	[SpotID]		INT IDENTITY(1,1)	NOT NULL,
	[SpotCode]		NVARCHAR(10)		NULL,
	[Level]			INT			NULL,
	[LevelInput]		NVARCHAR(64)		NULL,
	[HasCharger]		BIT			NOT NULL CONSTRAINT [DF_OEXP_ParkingSpotSpot_HasCharger] DEFAULT (0),
	[MonthlyFee]		DECIMAL(9,2)		NULL,
	[MonthlyFeeInput]	NVARCHAR(64)		NULL,
	[Notes]			NVARCHAR(500)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_ParkingSpotSpot_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_ParkingSpotSpot] PRIMARY KEY CLUSTERED ([SpotID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_ParkingSpotSpot] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_ParkingSpotSpot_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_ParkingSpotSpot] NOCHECK CONSTRAINT [FK_OEXP_ParkingSpotSpot_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_ParkingSpotSpot] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_ParkingSpotSpot_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_ParkingSpotSpot] NOCHECK CONSTRAINT [FK_OEXP_ParkingSpotSpot_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_ParkingSpotSpot_SpotCode_SpotID]
    ON [dbo].[OEXP_ParkingSpotSpot] ([SpotCode], [SpotID])
    WHERE [Deleted] = 0
GO
