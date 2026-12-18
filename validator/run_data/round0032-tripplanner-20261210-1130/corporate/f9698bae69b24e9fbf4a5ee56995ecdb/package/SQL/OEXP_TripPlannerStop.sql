CREATE TABLE [dbo].[OEXP_TripPlannerStop]
(
	[StopID]		INT IDENTITY(1,1)	NOT NULL,
	[TripID]		INT			NULL,
	[Position]		INT			NULL,
	[PositionInput]		NVARCHAR(64)		NULL,
	[PlaceName]		NVARCHAR(120)		NULL,
	[Nights]		INT			NULL,
	[NightsInput]		NVARCHAR(64)		NULL,
	[Cost]			DECIMAL(9,2)		NULL,
	[CostInput]		NVARCHAR(64)		NULL,
	[Transport]		NVARCHAR(20)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_TripPlannerStop_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_TripPlannerStop] PRIMARY KEY CLUSTERED ([StopID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_TripPlannerStop] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TripPlannerStop_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_TripPlannerStop] NOCHECK CONSTRAINT [FK_OEXP_TripPlannerStop_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_TripPlannerStop] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TripPlannerStop_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_TripPlannerStop] NOCHECK CONSTRAINT [FK_OEXP_TripPlannerStop_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_TripPlannerStop] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TripPlannerStop_TripID_OEXP_TripPlannerTrip_TripID]
    FOREIGN KEY ([TripID]) REFERENCES [dbo].[OEXP_TripPlannerTrip] ([TripID])
GO
ALTER TABLE [dbo].[OEXP_TripPlannerStop]
    NOCHECK CONSTRAINT [FK_OEXP_TripPlannerStop_TripID_OEXP_TripPlannerTrip_TripID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_TripPlannerStop_TripID_Position_StopID]
    ON [dbo].[OEXP_TripPlannerStop] ([TripID], [Position], [StopID])
    INCLUDE ([Nights], [Cost])
    WHERE [Deleted] = 0
GO
