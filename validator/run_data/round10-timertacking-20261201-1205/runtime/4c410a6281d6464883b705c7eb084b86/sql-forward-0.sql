IF OBJECT_ID(N'[dbo].[OEXP_Employee]', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[OEXP_Employee]
    (
        [EmployeeID]        INT IDENTITY(1,1) NOT NULL,
        [UserID]            INT NULL,
        [Name]              NVARCHAR(200) NULL,
        [Email]             NVARCHAR(200) NULL,
        [Department]        NVARCHAR(100) NULL,
        [ManagerID]         INT NULL,
        [WeeklyTargetHours] INT NULL,
        [Created]           DATETIME NULL,
        [CreatedByID]       INT NULL,
        [LastModified]      DATETIME NULL,
        [LastModifiedByID]  INT NULL,
        [Deleted]           TINYINT NULL CONSTRAINT [DF_OEXP_Employee_Deleted] DEFAULT (0),
        CONSTRAINT [FK_OEXP_Employee_UserID_FSYS_User_ID] FOREIGN KEY ([UserID]) REFERENCES [dbo].[FSYS_User] ([ID]),
        CONSTRAINT [FK_OEXP_Employee_ManagerID_OEXP_Employee_EmployeeID] FOREIGN KEY ([ManagerID]) REFERENCES [dbo].[OEXP_Employee] ([EmployeeID]),
        CONSTRAINT [FK_OEXP_Employee_CreatedByID_FSYS_User_ID] FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID]),
        CONSTRAINT [FK_OEXP_Employee_LastModifiedByID_FSYS_User_ID] FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID]),
        CONSTRAINT [PK_OEXP_Employee] PRIMARY KEY CLUSTERED ([EmployeeID] ASC)
    )

    ALTER TABLE [dbo].[OEXP_Employee] NOCHECK CONSTRAINT [FK_OEXP_Employee_UserID_FSYS_User_ID]
    ALTER TABLE [dbo].[OEXP_Employee] NOCHECK CONSTRAINT [FK_OEXP_Employee_ManagerID_OEXP_Employee_EmployeeID]
    ALTER TABLE [dbo].[OEXP_Employee] NOCHECK CONSTRAINT [FK_OEXP_Employee_CreatedByID_FSYS_User_ID]
    ALTER TABLE [dbo].[OEXP_Employee] NOCHECK CONSTRAINT [FK_OEXP_Employee_LastModifiedByID_FSYS_User_ID]

    CREATE UNIQUE INDEX [UIX_OEXP_Employee_UserID]
        ON [dbo].[OEXP_Employee] ([UserID])
        WHERE [Deleted] = 0 AND [UserID] IS NOT NULL

    CREATE INDEX [IX_OEXP_Employee_ManagerID]
        ON [dbo].[OEXP_Employee] ([ManagerID])
        INCLUDE ([UserID], [Name]) WHERE [Deleted] = 0
END
ELSE IF COL_LENGTH(N'dbo.OEXP_Employee', N'EmployeeID') IS NULL
    OR COL_LENGTH(N'dbo.OEXP_Employee', N'UserID') IS NULL
    OR COL_LENGTH(N'dbo.OEXP_Employee', N'LastModifiedByID') IS NULL
BEGIN
    ;THROW 51000, 'Existing OEXP_Employee schema requires a separately reviewed migration.', 1
END
GO