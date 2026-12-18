CREATE TABLE [dbo].[OEXP_SeatPlanEvent]
(
	[EventID]		INT IDENTITY(1,1)	NOT NULL,
	[EventName]		NVARCHAR(150)		NULL,
	[Seats]			INT			NULL,
	[SeatsInput]		NVARCHAR(64)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_SeatPlanEvent_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_SeatPlanEvent] PRIMARY KEY CLUSTERED ([EventID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_SeatPlanEvent] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_SeatPlanEvent_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_SeatPlanEvent] NOCHECK CONSTRAINT [FK_OEXP_SeatPlanEvent_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_SeatPlanEvent] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_SeatPlanEvent_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_SeatPlanEvent] NOCHECK CONSTRAINT [FK_OEXP_SeatPlanEvent_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_SeatPlanEvent_EventName_EventID]
    ON [dbo].[OEXP_SeatPlanEvent] ([EventName], [EventID])
    WHERE [Deleted] = 0
GO
