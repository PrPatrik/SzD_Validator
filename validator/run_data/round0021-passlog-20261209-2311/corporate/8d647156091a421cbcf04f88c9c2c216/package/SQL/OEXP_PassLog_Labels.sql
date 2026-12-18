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
    (N'OEXP_PassLog_BusinessObject', N'Pass', N'HU', N'Bérlet', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'Pass', N'EN', N'Pass', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'Pass_Invalid', N'HU', N'A bérlet adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'Pass_Invalid', N'EN', N'The pass data is invalid.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'RequiredHolderName', N'HU', N'A birtokos nevének megadása kötelező, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'RequiredHolderName', N'EN', N'Enter the holder''s name; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'RequiredPassName', N'HU', N'A bérlet nevének megadása kötelező.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'RequiredPassName', N'EN', N'Enter the pass name.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'RequiredValidFrom', N'HU', N'Érvényes kezdő nap megadása kötelező.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'RequiredValidFrom', N'EN', N'Enter a valid start date.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'RequiredValidTo', N'HU', N'Érvényes záró nap megadása kötelező.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'RequiredValidTo', N'EN', N'Enter a valid end date.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'InvalidDateOrder', N'HU', N'Az érvényesség záró napja nem lehet korábbi a kezdő napnál.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'InvalidDateOrder', N'EN', N'The end date cannot be earlier than the start date.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'InvalidPrice', N'HU', N'Az ár 0,00 és 9999999,99 közötti, legfeljebb két tizedesjegyű érték legyen.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'InvalidPrice', N'EN', N'Price must be from 0.00 to 9999999.99 with at most two decimals.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'InvalidValidDays', N'HU', N'Az érvényes napok száma nem számítható vagy eltér a várt értéktől.', 0, 0, 0),
    (N'OEXP_PassLog_BusinessObject', N'InvalidValidDays', N'EN', N'The number of valid days could not be computed or does not match the expected value.', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_Caption', N'HU', N'Bérlet', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_Caption', N'EN', N'Pass', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_HolderName', N'HU', N'Birtokos', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_HolderName', N'EN', N'Holder', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_PassName', N'HU', N'Bérlet', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_PassName', N'EN', N'Pass name', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_ValidFrom', N'HU', N'Érvényes-tól', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_ValidFrom', N'EN', N'Valid from', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_ValidTo', N'HU', N'Érvényes-ig', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_ValidTo', N'EN', N'Valid to', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_Price', N'HU', N'Ár', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_Price', N'EN', N'Price', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_ValidDays', N'HU', N'Érvényes napok', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_ValidDays', N'EN', N'Valid days', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_PassLog_EditForm', N'Pass_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_Caption', N'HU', N'Bérletek', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_Caption', N'EN', N'Passes', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_HolderName', N'HU', N'Birtokos', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_HolderName', N'EN', N'Holder', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_PassName', N'HU', N'Bérlet', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_PassName', N'EN', N'Pass name', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_ValidFrom', N'HU', N'Érvényes-tól', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_ValidFrom', N'EN', N'Valid from', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_ValidTo', N'HU', N'Érvényes-ig', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_ValidTo', N'EN', N'Valid to', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_Price', N'HU', N'Ár', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_Price', N'EN', N'Price', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_ValidDays', N'HU', N'Érvényes napok', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_ValidDays', N'EN', N'Valid days', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_New', N'HU', N'Új bérlet', 0, 0, 0),
    (N'OEXP_PassLog_DisplayDefinition', N'PassList_New', N'EN', N'New pass', 0, 0, 0),
    (N'OEXP_PassLog_Component', N'PassList_Tab', N'HU', N'Bérletek', 0, 0, 0),
    (N'OEXP_PassLog_Component', N'PassList_Tab', N'EN', N'Passes', 0, 0, 0),
    (N'OEXP_PassLog_Component', N'PassEdit_Tab', N'HU', N'Bérlet', 0, 0, 0),
    (N'OEXP_PassLog_Component', N'PassEdit_Tab', N'EN', N'Pass', 0, 0, 0),
    (N'OEXP_PassLog_Screen', N'PassList', N'HU', N'Bérletek', 0, 0, 0),
    (N'OEXP_PassLog_Screen', N'PassList', N'EN', N'Passes', 0, 0, 0),
    (N'OEXP_PassLog_Screen', N'PassEdit', N'HU', N'Bérlet', 0, 0, 0),
    (N'OEXP_PassLog_Screen', N'PassEdit', N'EN', N'Pass', 0, 0, 0),
    (N'OEXP_PassLog_MM', N'PassList', N'HU', N'Bérletek', 0, 0, 0),
    (N'OEXP_PassLog_MM', N'PassList', N'EN', N'Passes', 0, 0, 0),
    (N'OEXP_PassLog_MM', N'Application', N'HU', N'BérletNapló', 0, 0, 0),
    (N'OEXP_PassLog_MM', N'Application', N'EN', N'PassLog', 0, 0, 0)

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
