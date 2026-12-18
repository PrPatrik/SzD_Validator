SET XACT_ABORT ON
BEGIN TRY
    BEGIN TRANSACTION
    DECLARE @LabelLookups TABLE
    (
        [TableName] NVARCHAR(100),
        [FieldName] NVARCHAR(100),
        [Lang] NCHAR(2),
        [Label] NVARCHAR(MAX),
        [LookupID] INT,
        [Department] INT,
        [Deleted] TINYINT,
        PRIMARY KEY ([TableName], [FieldName], [Lang])
    )
    INSERT INTO @LabelLookups
        ([TableName], [FieldName], [Lang], [Label], [LookupID], [Department], [Deleted])
    VALUES
    (N'OEXP_TrainingCatalog_BusinessObject', N'Course', N'HU', N'Képzés', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'Course', N'EN', N'Course', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'Course_Invalid', N'HU', N'A képzés adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'Course_Invalid', N'EN', N'The course data is invalid.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'RequiredTitle', N'HU', N'A cím megadása kötelező, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'RequiredTitle', N'EN', N'Enter a title; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'InvalidLevel', N'HU', N'Válasszon érvényes szintet.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'InvalidLevel', N'EN', N'Select a valid level.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'InvalidFormat', N'HU', N'Válasszon érvényes formát.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'InvalidFormat', N'EN', N'Select a valid format.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'InvalidDurationMinutes', N'HU', N'Az időtartam 15 és 2400 közötti egész perc legyen.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'InvalidDurationMinutes', N'EN', N'Duration must be an integer from 15 to 2400 minutes.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'InvalidPrice', N'HU', N'Az ár 0,00 és 9999999,99 közötti, legfeljebb két tizedesjegyű érték legyen.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'InvalidPrice', N'EN', N'Price must be from 0.00 to 9999999.99 with at most two decimals.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'InvalidIsActive', N'HU', N'Az aktív jelölő értéke érvénytelen.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_BusinessObject', N'InvalidIsActive', N'EN', N'The active flag value is invalid.', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'Beginner', N'HU', N'Kezdő', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'Beginner', N'EN', N'Beginner', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'Advanced', N'HU', N'Haladó', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'Advanced', N'EN', N'Advanced', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'Expert', N'HU', N'Szakértő', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'Expert', N'EN', N'Expert', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'InPerson', N'HU', N'Jelenléti', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'InPerson', N'EN', N'In-person', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'Online', N'HU', N'Online', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'Online', N'EN', N'Online', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'Blended', N'HU', N'Vegyes', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Enum', N'Blended', N'EN', N'Blended', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Caption', N'HU', N'Képzés', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Caption', N'EN', N'Course', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Title', N'HU', N'Cím', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Title', N'EN', N'Title', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Level', N'HU', N'Szint', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Level', N'EN', N'Level', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Format', N'HU', N'Forma', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Format', N'EN', N'Format', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_DurationMinutes', N'HU', N'Időtartam (perc)', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_DurationMinutes', N'EN', N'Duration (min)', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Price', N'HU', N'Ár', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Price', N'EN', N'Price', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_IsActive', N'HU', N'Aktív', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_IsActive', N'EN', N'Active', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_TrainingCatalog_EditForm', N'Course_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_Caption', N'HU', N'Képzések', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_Caption', N'EN', N'Courses', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_Title', N'HU', N'Cím', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_Title', N'EN', N'Title', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_Level', N'HU', N'Szint', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_Level', N'EN', N'Level', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_Format', N'HU', N'Forma', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_Format', N'EN', N'Format', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_DurationMinutes', N'HU', N'Időtartam (perc)', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_DurationMinutes', N'EN', N'Duration (min)', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_Price', N'HU', N'Ár', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_Price', N'EN', N'Price', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_IsActive', N'HU', N'Aktív', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_IsActive', N'EN', N'Active', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_New', N'HU', N'Új képzés', 0, 0, 0),
    (N'OEXP_TrainingCatalog_DisplayDefinition', N'CourseList_New', N'EN', N'New course', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Component', N'CourseList_Tab', N'HU', N'Képzések', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Component', N'CourseList_Tab', N'EN', N'Courses', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Component', N'CourseEdit_Tab', N'HU', N'Képzés', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Component', N'CourseEdit_Tab', N'EN', N'Course', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Screen', N'CourseList', N'HU', N'Képzések', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Screen', N'CourseList', N'EN', N'Courses', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Screen', N'CourseEdit', N'HU', N'Képzés', 0, 0, 0),
    (N'OEXP_TrainingCatalog_Screen', N'CourseEdit', N'EN', N'Course', 0, 0, 0),
    (N'OEXP_TrainingCatalog_MM', N'CourseList', N'HU', N'Képzések', 0, 0, 0),
    (N'OEXP_TrainingCatalog_MM', N'CourseList', N'EN', N'Courses', 0, 0, 0),
    (N'OEXP_TrainingCatalog_MM', N'Application', N'HU', N'KépzésKatalógus', 0, 0, 0),
    (N'OEXP_TrainingCatalog_MM', N'Application', N'EN', N'TrainingCatalog', 0, 0, 0)

    DELETE target
    FROM [dbo].[FSYS_LabelLookup] AS target
    INNER JOIN @LabelLookups AS source
        ON source.[TableName] = target.[TableName]
        AND source.[FieldName] = target.[FieldName]
        AND source.[Lang] = target.[Lang]

    INSERT INTO [dbo].[FSYS_LabelLookup]
        ([TableName], [FieldName], [Lang], [Label], [LookupID], [Department], [Deleted])
    SELECT source.[TableName], source.[FieldName], source.[Lang], source.[Label],
        source.[LookupID], source.[Department], source.[Deleted]
    FROM @LabelLookups AS source
    COMMIT TRANSACTION
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;
    THROW;
END CATCH
GO
