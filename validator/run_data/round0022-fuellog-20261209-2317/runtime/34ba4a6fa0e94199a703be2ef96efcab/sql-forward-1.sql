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
    (N'OEXP_FuelLog_BusinessObject', N'Fill', N'HU', N'Tankolás', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'Fill', N'EN', N'Fill-up', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'Fill_Invalid', N'HU', N'A tankolás adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'Fill_Invalid', N'EN', N'The fill-up data is invalid.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'RequiredFilledOn', N'HU', N'Érvényes tankolási nap megadása kötelező.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'RequiredFilledOn', N'EN', N'Enter a valid fill-up date.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'InvalidOdometerKm', N'HU', N'A km-óra 0 és 2000000 közötti egész szám legyen.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'InvalidOdometerKm', N'EN', N'Odometer must be an integer from 0 to 2000000.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'InvalidLiters', N'HU', N'A literek száma 0,01 és 999,99 közötti, legfeljebb két tizedesjegyű érték legyen.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'InvalidLiters', N'EN', N'Liters must be from 0.01 to 999.99 with at most two decimals.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'InvalidTotalPrice', N'HU', N'A teljes ár 0,01 és 9999999,99 közötti, legfeljebb két tizedesjegyű érték legyen.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'InvalidTotalPrice', N'EN', N'Total price must be from 0.01 to 9999999.99 with at most two decimals.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'InvalidUnitPrice', N'HU', N'Az egységár nem számítható vagy eltér a várt értéktől.', 0, 0, 0),
    (N'OEXP_FuelLog_BusinessObject', N'InvalidUnitPrice', N'EN', N'The unit price could not be computed or does not match the expected value.', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_Caption', N'HU', N'Tankolás', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_Caption', N'EN', N'Fill-up', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_FilledOn', N'HU', N'Tankolás napja', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_FilledOn', N'EN', N'Filled on', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_OdometerKm', N'HU', N'Km-óra', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_OdometerKm', N'EN', N'Odometer', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_Liters', N'HU', N'Liter', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_Liters', N'EN', N'Liters', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_TotalPrice', N'HU', N'Teljes ár (Ft)', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_TotalPrice', N'EN', N'Total price', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_UnitPrice', N'HU', N'Egységár', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_UnitPrice', N'EN', N'Unit price', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_FuelLog_EditForm', N'Fill_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_Caption', N'HU', N'Tankolások', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_Caption', N'EN', N'Fill-ups', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_FilledOn', N'HU', N'Tankolás napja', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_FilledOn', N'EN', N'Filled on', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_OdometerKm', N'HU', N'Km-óra', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_OdometerKm', N'EN', N'Odometer', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_Liters', N'HU', N'Liter', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_Liters', N'EN', N'Liters', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_TotalPrice', N'HU', N'Teljes ár (Ft)', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_TotalPrice', N'EN', N'Total price', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_UnitPrice', N'HU', N'Egységár', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_UnitPrice', N'EN', N'Unit price', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_New', N'HU', N'Új tankolás', 0, 0, 0),
    (N'OEXP_FuelLog_DisplayDefinition', N'FillList_New', N'EN', N'New fill-up', 0, 0, 0),
    (N'OEXP_FuelLog_Component', N'FillList_Tab', N'HU', N'Tankolások', 0, 0, 0),
    (N'OEXP_FuelLog_Component', N'FillList_Tab', N'EN', N'Fill-ups', 0, 0, 0),
    (N'OEXP_FuelLog_Component', N'FillEdit_Tab', N'HU', N'Tankolás', 0, 0, 0),
    (N'OEXP_FuelLog_Component', N'FillEdit_Tab', N'EN', N'Fill-up', 0, 0, 0),
    (N'OEXP_FuelLog_Screen', N'FillList', N'HU', N'Tankolások', 0, 0, 0),
    (N'OEXP_FuelLog_Screen', N'FillList', N'EN', N'Fill-ups', 0, 0, 0),
    (N'OEXP_FuelLog_Screen', N'FillEdit', N'HU', N'Tankolás', 0, 0, 0),
    (N'OEXP_FuelLog_Screen', N'FillEdit', N'EN', N'Fill-up', 0, 0, 0),
    (N'OEXP_FuelLog_MM', N'FillList', N'HU', N'Tankolások', 0, 0, 0),
    (N'OEXP_FuelLog_MM', N'FillList', N'EN', N'Fill-ups', 0, 0, 0),
    (N'OEXP_FuelLog_MM', N'Application', N'HU', N'TankNapló', 0, 0, 0),
    (N'OEXP_FuelLog_MM', N'Application', N'EN', N'FuelLog', 0, 0, 0)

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
