CREATE TABLE [dbo].[OEXP_TripPlannerTrip]
(
	[TripID]		INT IDENTITY(1,1)	NOT NULL,
	[TripName]		NVARCHAR(120)		NULL,
	[Budget]		DECIMAL(9,2)		NULL,
	[BudgetInput]		NVARCHAR(64)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_TripPlannerTrip_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_TripPlannerTrip] PRIMARY KEY CLUSTERED ([TripID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_TripPlannerTrip] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TripPlannerTrip_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_TripPlannerTrip] NOCHECK CONSTRAINT [FK_OEXP_TripPlannerTrip_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_TripPlannerTrip] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_TripPlannerTrip_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_TripPlannerTrip] NOCHECK CONSTRAINT [FK_OEXP_TripPlannerTrip_LastModifiedByID_FSYS_User_ID]
GO
