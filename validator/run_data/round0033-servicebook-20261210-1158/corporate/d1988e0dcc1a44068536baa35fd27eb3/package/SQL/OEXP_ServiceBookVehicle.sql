CREATE TABLE [dbo].[OEXP_ServiceBookVehicle]
(
	[VehicleID]		INT IDENTITY(1,1)	NOT NULL,
	[Plate]			NVARCHAR(15)		NULL,
	[Model]			NVARCHAR(80)		NULL,
	[ManufactureYear]	INT			NULL,
	[ManufactureYearInput]	NVARCHAR(64)		NULL,
	[OdometerKm]		INT			NULL,
	[OdometerKmInput]	NVARCHAR(64)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_ServiceBookVehicle_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_ServiceBookVehicle] PRIMARY KEY CLUSTERED ([VehicleID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_ServiceBookVehicle] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_ServiceBookVehicle_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_ServiceBookVehicle] NOCHECK CONSTRAINT [FK_OEXP_ServiceBookVehicle_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_ServiceBookVehicle] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_ServiceBookVehicle_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_ServiceBookVehicle] NOCHECK CONSTRAINT [FK_OEXP_ServiceBookVehicle_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_ServiceBookVehicle_Plate_VehicleID]
    ON [dbo].[OEXP_ServiceBookVehicle] ([Plate], [VehicleID])
    WHERE [Deleted] = 0
GO
