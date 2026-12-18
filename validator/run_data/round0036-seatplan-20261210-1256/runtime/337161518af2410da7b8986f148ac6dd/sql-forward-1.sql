CREATE TABLE [dbo].[OEXP_SeatPlanBooking]
(
	[BookingID]		INT IDENTITY(1,1)	NOT NULL,
	[EventID]		INT			NULL,
	[GuestName]		NVARCHAR(100)		NULL,
	[SeatNumber]		INT			NULL,
	[SeatNumberInput]	NVARCHAR(64)		NULL,
	[Status]		NVARCHAR(20)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_SeatPlanBooking_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_SeatPlanBooking] PRIMARY KEY CLUSTERED ([BookingID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_SeatPlanBooking] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_SeatPlanBooking_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_SeatPlanBooking] NOCHECK CONSTRAINT [FK_OEXP_SeatPlanBooking_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_SeatPlanBooking] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_SeatPlanBooking_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_SeatPlanBooking] NOCHECK CONSTRAINT [FK_OEXP_SeatPlanBooking_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_SeatPlanBooking] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_SeatPlanBooking_EventID_OEXP_SeatPlanEvent_EventID]
    FOREIGN KEY ([EventID]) REFERENCES [dbo].[OEXP_SeatPlanEvent] ([EventID])
GO
ALTER TABLE [dbo].[OEXP_SeatPlanBooking]
    NOCHECK CONSTRAINT [FK_OEXP_SeatPlanBooking_EventID_OEXP_SeatPlanEvent_EventID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_SeatPlanBooking_EventID_SeatNumber_Status]
    ON [dbo].[OEXP_SeatPlanBooking] ([EventID], [SeatNumber], [Status])
    INCLUDE ([GuestName])
    WHERE [Deleted] = 0
GO
