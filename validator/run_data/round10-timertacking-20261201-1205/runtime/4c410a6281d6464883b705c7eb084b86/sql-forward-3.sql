CREATE OR ALTER PROCEDURE [dbo].[OEXP_prs_TimeEntryAction]
    @PrsID INT,
    @Action NVARCHAR(10)
AS
BEGIN
    SET NOCOUNT ON
    SET XACT_ABORT ON

    DECLARE @Payload XML
    DECLARE @UserID INT
    DECLARE @EmployeeID INT
    DECLARE @Comment NVARCHAR(MAX)
    DECLARE @Language NVARCHAR(10) = N'EN'
    DECLARE @MessageKey NVARCHAR(100)
    DECLARE @Message NVARCHAR(2048)
    DECLARE @AllowedCount INT = 0
    DECLARE @Selected TABLE ([TimeEntryID] INT NOT NULL PRIMARY KEY)

    SELECT @Payload = [Data]
    FROM [dbo].[ProcessResultSet]
    WHERE [ProcessResultSetID] = @PrsID

    IF @Action IS NULL OR @Action NOT IN (N'Submit', N'Approve', N'Reject')
        SET @MessageKey = N'InvalidAction'
    ELSE IF @Payload IS NULL OR @Payload.value(N'count(/Grid/UserSession/UserID)', N'INT') <> 1
        SET @MessageKey = N'InvalidPayload'
    ELSE
    BEGIN
        SET @UserID = TRY_CONVERT(INT, @Payload.value(N'(/Grid/UserSession/UserID/text())[1]', N'NVARCHAR(50)'))
        SET @Language = COALESCE(NULLIF(@Payload.value(N'(/Grid/UserSession/Language/text())[1]', N'NVARCHAR(10)'), N''), N'EN')

        IF @UserID IS NULL OR NOT EXISTS (SELECT 1 FROM [dbo].[FSYS_User] WHERE [ID] = @UserID)
            SET @MessageKey = N'InvalidPayload'
        ELSE IF (SELECT COUNT(*) FROM [dbo].[OEXP_Employee] WHERE [UserID] = @UserID AND [Deleted] = 0) <> 1
            SET @MessageKey = N'MissingEmployeeMapping'
        ELSE
        BEGIN
            SELECT @EmployeeID = [EmployeeID]
            FROM [dbo].[OEXP_Employee]
            WHERE [UserID] = @UserID AND [Deleted] = 0

            IF @Payload.exist(N'/Grid/Rows/OneRow') = 0
                SET @MessageKey = N'NoSelection'
            ELSE IF EXISTS
            (
                SELECT 1
                FROM @Payload.nodes(N'/Grid/Rows/OneRow') AS [rows]([item])
                WHERE [rows].[item].value(N'count(TimeEntryID)', N'INT') <> 1
                    OR TRY_CONVERT(INT, [rows].[item].value(N'(TimeEntryID/text())[1]', N'NVARCHAR(50)')) IS NULL
            )
                SET @MessageKey = N'InvalidPayload'
            ELSE
            BEGIN
                INSERT INTO @Selected ([TimeEntryID])
                SELECT DISTINCT TRY_CONVERT(INT, [rows].[item].value(N'(TimeEntryID/text())[1]', N'NVARCHAR(50)'))
                FROM @Payload.nodes(N'/Grid/Rows/OneRow') AS [rows]([item])

                IF @Action = N'Reject'
                BEGIN
                    IF @Payload.value(N'count(/Grid/ornPSearches/ornPSearch[ornID="RejectionComment"])', N'INT') <> 1
                        SET @MessageKey = N'RejectionCommentRequired'
                    ELSE
                    BEGIN
                        SET @Comment = @Payload.value(N'(/Grid/ornPSearches/ornPSearch[ornID="RejectionComment"]/ornValue/text())[1]', N'NVARCHAR(MAX)')
                        SET @Comment = LTRIM(RTRIM(REPLACE(REPLACE(REPLACE(@Comment, NCHAR(9), N' '), NCHAR(10), N' '), NCHAR(13), N' ')))
                        IF NULLIF(@Comment, N'') IS NULL OR DATALENGTH(@Comment) > 1000
                            SET @MessageKey = N'RejectionCommentRequired'
                    END
                END

                IF @MessageKey IS NULL
                BEGIN
                    IF @Action = N'Submit'
                    BEGIN
                        SELECT @AllowedCount = COUNT(*)
                        FROM @Selected AS [selected]
                        INNER JOIN [dbo].[OEXP_TimeEntry] AS [entry] ON [entry].[TimeEntryID] = [selected].[TimeEntryID]
                        WHERE [entry].[Deleted] = 0 AND [entry].[Status] = N'Piszkozat'
                            AND [entry].[EmployeeID] = @EmployeeID
                            AND [entry].[WeekStartDate] IS NOT NULL AND [entry].[TotalHours] IS NOT NULL
                    END
                    ELSE
                    BEGIN
                        SELECT @AllowedCount = COUNT(*)
                        FROM @Selected AS [selected]
                        INNER JOIN [dbo].[OEXP_TimeEntry] AS [entry] ON [entry].[TimeEntryID] = [selected].[TimeEntryID]
                        INNER JOIN [dbo].[OEXP_Employee] AS [employee] ON [employee].[EmployeeID] = [entry].[EmployeeID]
                        WHERE [entry].[Deleted] = 0 AND [entry].[Status] = N'Beküldve'
                            AND [employee].[Deleted] = 0 AND [employee].[ManagerID] = @EmployeeID
                            AND [employee].[EmployeeID] <> @EmployeeID
                    END

                    SET @MessageKey = CASE WHEN @AllowedCount = 0 THEN N'NoAuthorizedRows' ELSE N'WorkflowIntegrationRequired' END
                END
            END
        END
    END

    SELECT @Message = [Label]
    FROM [dbo].[FSYS_LabelLookup]
    WHERE [TableName] = N'OEXP_Message' AND [FieldName] = @MessageKey AND [Lang] = @Language
        AND [Deleted] = 0 AND [LookupID] = 0 AND [Department] = 0

    IF NULLIF(@Message, N'') IS NULL
        SELECT @Message = [Label]
        FROM [dbo].[FSYS_LabelLookup]
        WHERE [TableName] = N'OEXP_Message' AND [FieldName] = @MessageKey AND [Lang] = N'EN'
            AND [Deleted] = 0 AND [LookupID] = 0 AND [Department] = 0

    SET @Message = COALESCE(NULLIF(@Message, N''), N'[#OEXP_Message.' + @MessageKey + N'#]');
    THROW 51010, @Message, 1
END
GO