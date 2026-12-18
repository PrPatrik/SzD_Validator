IF OBJECT_ID(N'[dbo].[OEXP_TimeEntry]', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[OEXP_TimeEntry]
    (
        [TimeEntryID]       INT IDENTITY(1,1) NOT NULL,
        [EmployeeID]        INT NULL,
        [WeekStartDate]     DATETIME NULL,
        [TotalHours]        DECIMAL(5,2) NULL,
        [Note]              NVARCHAR(500) NULL,
        [RejectionNote]     NVARCHAR(500) NULL,
        [Status]            NVARCHAR(20) NULL CONSTRAINT [DF_OEXP_TimeEntry_Status] DEFAULT (N'Piszkozat'),
        [Created]           DATETIME NULL,
        [CreatedByID]       INT NULL,
        [LastModified]      DATETIME NULL,
        [LastModifiedByID]  INT NULL,
        [Deleted]           TINYINT NULL CONSTRAINT [DF_OEXP_TimeEntry_Deleted] DEFAULT (0),
        CONSTRAINT [FK_OEXP_TimeEntry_EmployeeID_OEXP_Employee_EmployeeID] FOREIGN KEY ([EmployeeID]) REFERENCES [dbo].[OEXP_Employee] ([EmployeeID]),
        CONSTRAINT [FK_OEXP_TimeEntry_CreatedByID_FSYS_User_ID] FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID]),
        CONSTRAINT [FK_OEXP_TimeEntry_LastModifiedByID_FSYS_User_ID] FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID]),
        CONSTRAINT [CK_OEXP_TimeEntry_Status] CHECK ([Status] IN (N'Piszkozat', N'Beküldve', N'Jóváhagyva', N'Elutasítva')),
        CONSTRAINT [PK_OEXP_TimeEntry] PRIMARY KEY CLUSTERED ([TimeEntryID] ASC)
    )

    ALTER TABLE [dbo].[OEXP_TimeEntry] NOCHECK CONSTRAINT [FK_OEXP_TimeEntry_EmployeeID_OEXP_Employee_EmployeeID]
    ALTER TABLE [dbo].[OEXP_TimeEntry] NOCHECK CONSTRAINT [FK_OEXP_TimeEntry_CreatedByID_FSYS_User_ID]
    ALTER TABLE [dbo].[OEXP_TimeEntry] NOCHECK CONSTRAINT [FK_OEXP_TimeEntry_LastModifiedByID_FSYS_User_ID]

    CREATE INDEX [IX_OEXP_TimeEntry_EmployeeID_Status]
        ON [dbo].[OEXP_TimeEntry] ([EmployeeID], [Status])
        INCLUDE ([WeekStartDate], [TotalHours]) WHERE [Deleted] = 0
END
ELSE IF COL_LENGTH(N'dbo.OEXP_TimeEntry', N'TimeEntryID') IS NULL
    OR COL_LENGTH(N'dbo.OEXP_TimeEntry', N'LastModifiedByID') IS NULL
BEGIN
    ;THROW 51001, 'Existing OEXP_TimeEntry schema requires a separately reviewed migration.', 1
END
GO