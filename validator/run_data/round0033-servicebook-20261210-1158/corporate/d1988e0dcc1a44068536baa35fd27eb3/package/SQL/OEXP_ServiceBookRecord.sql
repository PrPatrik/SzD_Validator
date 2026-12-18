CREATE TABLE [dbo].[OEXP_ServiceBookRecord]
(
	[RecordID]		INT IDENTITY(1,1)	NOT NULL,
	[VehicleID]		INT			NULL,
	[ServicedOn]		DATE			NULL,
	[WorkType]		NVARCHAR(20)		NULL,
	[OdometerKm]		INT			NULL,
	[OdometerKmInput]	NVARCHAR(64)		NULL,
	[Cost]			DECIMAL(9,2)		NULL,
	[CostInput]		NVARCHAR(64)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_ServiceBookRecord_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_ServiceBookRecord] PRIMARY KEY CLUSTERED ([RecordID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_ServiceBookRecord] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_ServiceBookRecord_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_ServiceBookRecord] NOCHECK CONSTRAINT [FK_OEXP_ServiceBookRecord_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_ServiceBookRecord] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_ServiceBookRecord_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_ServiceBookRecord] NOCHECK CONSTRAINT [FK_OEXP_ServiceBookRecord_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_ServiceBookRecord] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_ServiceBookRecord_VehicleID_OEXP_ServiceBookVehicle_VehicleID]
    FOREIGN KEY ([VehicleID]) REFERENCES [dbo].[OEXP_ServiceBookVehicle] ([VehicleID])
GO
ALTER TABLE [dbo].[OEXP_ServiceBookRecord]
    NOCHECK CONSTRAINT [FK_OEXP_ServiceBookRecord_VehicleID_OEXP_ServiceBookVehicle_VehicleID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_ServiceBookRecord_VehicleID_ServicedOn_RecordID]
    ON [dbo].[OEXP_ServiceBookRecord] ([VehicleID], [ServicedOn] DESC, [RecordID] DESC)
    INCLUDE ([OdometerKm], [Cost])
    WHERE [Deleted] = 0
GO
