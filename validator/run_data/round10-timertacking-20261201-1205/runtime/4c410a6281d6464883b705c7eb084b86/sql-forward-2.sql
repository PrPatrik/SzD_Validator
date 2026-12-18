SET XACT_ABORT ON
BEGIN TRANSACTION

DECLARE @Keys TABLE
(
    [TableName] NVARCHAR(200) NOT NULL,
    [FieldName] NVARCHAR(200) NOT NULL,
    [HU] NVARCHAR(1000) NOT NULL,
    [EN] NVARCHAR(1000) NOT NULL,
    PRIMARY KEY ([TableName], [FieldName])
)

INSERT INTO @Keys ([TableName], [FieldName], [HU], [EN])
VALUES
    (N'OEXP_BusinessObject', N'Employee', N'Alkalmazott', N'Employee'),
    (N'OEXP_BusinessObject', N'TimeEntry', N'Munkaidőlap', N'Time entry'),
    (N'OEXP_EditForm', N'Employee_Caption', N'Alkalmazott', N'Employee'),
    (N'OEXP_EditForm', N'Employee_Name', N'Név', N'Name'),
    (N'OEXP_EditForm', N'Employee_Email', N'E-mail', N'Email'),
    (N'OEXP_EditForm', N'Employee_Department', N'Szervezeti egység', N'Department'),
    (N'OEXP_EditForm', N'Employee_UserID', N'Felhasználóazonosító', N'User ID'),
    (N'OEXP_EditForm', N'Employee_Manager', N'Közvetlen vezető', N'Manager'),
    (N'OEXP_EditForm', N'Employee_Target', N'Heti célóraszám', N'Weekly target hours'),
    (N'OEXP_EditForm', N'Employee_Save', N'Mentés', N'Save'),
    (N'OEXP_EditForm', N'Employee_Cancel', N'Mégse', N'Cancel'),
    (N'OEXP_EditForm', N'TimeEntry_Caption', N'Heti munkaidőlap', N'Weekly timesheet'),
    (N'OEXP_EditForm', N'TimeEntry_Employee', N'Alkalmazott', N'Employee'),
    (N'OEXP_EditForm', N'TimeEntry_Week', N'Hét kezdete', N'Week start date'),
    (N'OEXP_EditForm', N'TimeEntry_Hours', N'Összes óraszám', N'Total hours'),
    (N'OEXP_EditForm', N'TimeEntry_Note', N'Megjegyzés', N'Note'),
    (N'OEXP_EditForm', N'TimeEntry_Rejection', N'Elutasítás indoka', N'Rejection note'),
    (N'OEXP_EditForm', N'TimeEntry_Status', N'Állapot', N'Status'),
    (N'OEXP_EditForm', N'TimeEntry_Save', N'Mentés', N'Save'),
    (N'OEXP_EditForm', N'TimeEntry_Cancel', N'Bezárás', N'Close'),
    (N'OEXP_DisplayDefinition', N'Employee_Caption', N'Alkalmazottak', N'Employees'),
    (N'OEXP_DisplayDefinition', N'Employee_Name', N'Név', N'Name'),
    (N'OEXP_DisplayDefinition', N'Employee_Email', N'E-mail', N'Email'),
    (N'OEXP_DisplayDefinition', N'Employee_Department', N'Szervezeti egység', N'Department'),
    (N'OEXP_DisplayDefinition', N'Employee_Manager', N'Közvetlen vezető', N'Manager'),
    (N'OEXP_DisplayDefinition', N'Employee_Target', N'Heti célóraszám', N'Weekly target hours'),
    (N'OEXP_DisplayDefinition', N'Employee_New', N'Új alkalmazott', N'New employee'),
    (N'OEXP_DisplayDefinition', N'TimeEntry_Caption', N'Munkaidőlapok', N'Time entries'),
    (N'OEXP_DisplayDefinition', N'TimeEntry_Employee', N'Alkalmazott', N'Employee'),
    (N'OEXP_DisplayDefinition', N'TimeEntry_Week', N'Hét kezdete', N'Week start date'),
    (N'OEXP_DisplayDefinition', N'TimeEntry_Hours', N'Összes óraszám', N'Total hours'),
    (N'OEXP_DisplayDefinition', N'TimeEntry_Note', N'Megjegyzés', N'Note'),
    (N'OEXP_DisplayDefinition', N'TimeEntry_Rejection', N'Elutasítás indoka', N'Rejection note'),
    (N'OEXP_DisplayDefinition', N'TimeEntry_Status', N'Állapot', N'Status'),
    (N'OEXP_DisplayDefinition', N'TimeEntry_New', N'Új munkaidőlap', N'New time entry'),
    (N'OEXP_DisplayDefinition', N'TimeEntry_Submit', N'Beküldés', N'Submit'),
    (N'OEXP_DisplayDefinition', N'Approval_Caption', N'Elbírálásra váró munkaidőlapok', N'Approval queue'),
    (N'OEXP_DisplayDefinition', N'Approval_Employee', N'Alkalmazott', N'Employee'),
    (N'OEXP_DisplayDefinition', N'Approval_Week', N'Hét kezdete', N'Week start date'),
    (N'OEXP_DisplayDefinition', N'Approval_Hours', N'Összes óraszám', N'Total hours'),
    (N'OEXP_DisplayDefinition', N'Approval_Note', N'Megjegyzés', N'Note'),
    (N'OEXP_DisplayDefinition', N'Approval_Status', N'Állapot', N'Status'),
    (N'OEXP_DisplayDefinition', N'Approval_Comment', N'Elutasítás indoka', N'Rejection comment'),
    (N'OEXP_DisplayDefinition', N'Approval_Approve', N'Jóváhagyás', N'Approve'),
    (N'OEXP_DisplayDefinition', N'Approval_Reject', N'Elutasítás', N'Reject'),
    (N'OEXP_Component', N'Employee', N'Alkalmazottak', N'Employees'),
    (N'OEXP_Component', N'EmployeeEdit', N'Alkalmazott', N'Employee'),
    (N'OEXP_Component', N'TimeEntry', N'Munkaidőlapok', N'Time entries'),
    (N'OEXP_Component', N'WeeklyTimesheet', N'Heti munkaidőlap', N'Weekly timesheet'),
    (N'OEXP_Component', N'ApprovalQueue', N'Elbírálás', N'Approval queue'),
    (N'OEXP_Screen', N'Employee', N'Alkalmazottak', N'Employees'),
    (N'OEXP_Screen', N'EmployeeEdit', N'Alkalmazott', N'Employee'),
    (N'OEXP_Screen', N'TimeEntry', N'Munkaidőlapok', N'Time entries'),
    (N'OEXP_Screen', N'WeeklyTimesheet', N'Heti munkaidőlap', N'Weekly timesheet'),
    (N'OEXP_Screen', N'ApprovalQueue', N'Elbírálás', N'Approval queue'),
    (N'OEXP_Status', N'Draft', N'Piszkozat', N'Draft'),
    (N'OEXP_Status', N'Submitted', N'Beküldve', N'Submitted'),
    (N'OEXP_Status', N'Approved', N'Jóváhagyva', N'Approved'),
    (N'OEXP_Status', N'Rejected', N'Elutasítva', N'Rejected'),
    (N'OEXP_Message', N'InvalidEmployee', N'A kötelező alkalmazottadatok vagy a felhasználó-/vezetőkapcsolat hibásak.', N'Required employee data or the user/manager mapping is invalid.'),
    (N'OEXP_Message', N'TimeEntryLocked', N'A kötelező munkaidőlapadatok hibásak, vagy a rekord nem saját, szerkeszthető piszkozat.', N'Required timesheet data is invalid, or this record is not your editable draft.'),
    (N'OEXP_Message', N'InvalidAction', N'Érvénytelen művelet.', N'Invalid action.'),
    (N'OEXP_Message', N'InvalidPayload', N'A művelet adatcsomagja érvénytelen.', N'The action payload is invalid.'),
    (N'OEXP_Message', N'MissingEmployeeMapping', N'Nincs egyértelmű, aktív alkalmazottkapcsolat a felhasználóhoz.', N'The user has no unambiguous active employee mapping.'),
    (N'OEXP_Message', N'NoSelection', N'Nincs kijelölt munkaidőlap.', N'No time entry is selected.'),
    (N'OEXP_Message', N'RejectionCommentRequired', N'Az elutasítás indoka kötelező, és legfeljebb 500 karakter lehet.', N'A rejection comment is required and must not exceed 500 characters.'),
    (N'OEXP_Message', N'NoAuthorizedRows', N'Egyetlen kijelölt rekordra sem engedélyezett ez a művelet.', N'This action is not permitted for any selected record.'),
    (N'OEXP_Message', N'WorkflowIntegrationRequired', N'A művelet nem érhető el: a natív workflow-integráció még nincs bekötve. Adatmódosítás nem történt.', N'This action is unavailable: native workflow integration is not connected. No data was changed.')

DECLARE @LabelLookups TABLE
(
    [TableName] NVARCHAR(200) NOT NULL,
    [FieldName] NVARCHAR(200) NOT NULL,
    [Lang] NVARCHAR(10) NOT NULL,
    [Label] NVARCHAR(1000) NOT NULL,
    [LookupID] INT NOT NULL,
    [LookupQuery] NVARCHAR(MAX) NULL,
    [Department] INT NOT NULL,
    [Deleted] TINYINT NOT NULL,
    PRIMARY KEY ([TableName], [FieldName], [Lang])
)

INSERT INTO @LabelLookups ([TableName], [FieldName], [Lang], [Label], [LookupID], [LookupQuery], [Department], [Deleted])
SELECT [keys].[TableName], [keys].[FieldName], [translation].[Lang], [translation].[Label], 0, NULL, 0, 0
FROM @Keys AS [keys]
CROSS APPLY (VALUES (N'HU', [keys].[HU]), (N'EN', [keys].[EN])) AS [translation]([Lang], [Label])

DELETE [existing]
FROM [dbo].[FSYS_LabelLookup] AS [existing]
INNER JOIN @LabelLookups AS [new]
    ON [new].[TableName] = [existing].[TableName]
    AND [new].[FieldName] = [existing].[FieldName]
    AND [new].[Lang] = [existing].[Lang]
WHERE [existing].[LookupID] = 0 AND [existing].[Department] = 0

INSERT INTO [dbo].[FSYS_LabelLookup] ([TableName], [FieldName], [Lang], [Label], [LookupID], [LookupQuery], [Department], [Deleted])
SELECT [TableName], [FieldName], [Lang], [Label], [LookupID], [LookupQuery], [Department], [Deleted]
FROM @LabelLookups

COMMIT TRANSACTION
GO