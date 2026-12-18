CREATE TABLE [dbo].[OEXP_RoomPlannerRoom]
(
	[RoomID]		INT IDENTITY(1,1)	NOT NULL,
	[RoomName]		NVARCHAR(80)		NULL,
	[Floor]			INT			NULL,
	[FloorInput]		NVARCHAR(64)		NULL,
	[Capacity]		INT			NULL,
	[CapacityInput]		NVARCHAR(64)		NULL,
	[Equipment]		NVARCHAR(20)		NULL,
	[IsAccessible]		BIT			NOT NULL CONSTRAINT [DF_OEXP_RoomPlannerRoom_IsAccessible] DEFAULT (1),
	[Status]		NVARCHAR(20)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_RoomPlannerRoom_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_RoomPlannerRoom] PRIMARY KEY CLUSTERED ([RoomID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_RoomPlannerRoom] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_RoomPlannerRoom_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_RoomPlannerRoom] NOCHECK CONSTRAINT [FK_OEXP_RoomPlannerRoom_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_RoomPlannerRoom] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_RoomPlannerRoom_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_RoomPlannerRoom] NOCHECK CONSTRAINT [FK_OEXP_RoomPlannerRoom_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_RoomPlannerRoom_Floor_Equipment_Status_Capacity]
    ON [dbo].[OEXP_RoomPlannerRoom] ([Floor], [Equipment], [Status], [Capacity])
    WHERE [Deleted] = 0
GO
