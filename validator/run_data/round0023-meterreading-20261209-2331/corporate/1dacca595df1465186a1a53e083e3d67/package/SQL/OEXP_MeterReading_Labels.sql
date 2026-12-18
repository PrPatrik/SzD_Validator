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
    (N'OEXP_MeterReading_BusinessObject', N'Read', N'HU', N'Leolvasás', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'Read', N'EN', N'Reading', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'Read_Invalid', N'HU', N'A leolvasás adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'Read_Invalid', N'EN', N'The reading data is invalid.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidPreviousValue', N'HU', N'Az előző állás 0 és 99999999 közötti egész szám legyen.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidPreviousValue', N'EN', N'Previous reading must be an integer from 0 to 99999999.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidCurrentValue', N'HU', N'A jelenlegi állás 0 és 99999999 közötti egész szám legyen.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidCurrentValue', N'EN', N'Current reading must be an integer from 0 to 99999999.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidOrder', N'HU', N'A jelenlegi állás nem lehet kisebb az előző állásnál.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidOrder', N'EN', N'The current reading cannot be less than the previous reading.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidUnitPrice', N'HU', N'Az egységár 0 és 99999,9999 közötti, legfeljebb négy tizedesjegyű érték legyen.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidUnitPrice', N'EN', N'Unit price must be from 0 to 99999.9999 with at most four decimals.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidConsumption', N'HU', N'A fogyasztás nem számítható vagy eltér a várt értéktől.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidConsumption', N'EN', N'Consumption could not be computed or does not match the expected value.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidCost', N'HU', N'A költség nem számítható vagy eltér a várt értéktől.', 0, 0, 0),
    (N'OEXP_MeterReading_BusinessObject', N'InvalidCost', N'EN', N'Cost could not be computed or does not match the expected value.', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_Caption', N'HU', N'Leolvasás', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_Caption', N'EN', N'Reading', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_PreviousValue', N'HU', N'Előző állás', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_PreviousValue', N'EN', N'Previous', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_CurrentValue', N'HU', N'Jelenlegi állás', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_CurrentValue', N'EN', N'Current', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_UnitPrice', N'HU', N'Egységár', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_UnitPrice', N'EN', N'Unit price', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_Consumption', N'HU', N'Fogyasztás', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_Consumption', N'EN', N'Consumption', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_Cost', N'HU', N'Költség', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_Cost', N'EN', N'Cost', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_MeterReading_EditForm', N'Read_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_Caption', N'HU', N'Leolvasások', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_Caption', N'EN', N'Readings', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_PreviousValue', N'HU', N'Előző állás', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_PreviousValue', N'EN', N'Previous', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_CurrentValue', N'HU', N'Jelenlegi állás', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_CurrentValue', N'EN', N'Current', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_UnitPrice', N'HU', N'Egységár', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_UnitPrice', N'EN', N'Unit price', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_Consumption', N'HU', N'Fogyasztás', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_Consumption', N'EN', N'Consumption', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_Cost', N'HU', N'Költség', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_Cost', N'EN', N'Cost', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_New', N'HU', N'Új leolvasás', 0, 0, 0),
    (N'OEXP_MeterReading_DisplayDefinition', N'ReadList_New', N'EN', N'New reading', 0, 0, 0),
    (N'OEXP_MeterReading_Component', N'ReadList_Tab', N'HU', N'Leolvasások', 0, 0, 0),
    (N'OEXP_MeterReading_Component', N'ReadList_Tab', N'EN', N'Readings', 0, 0, 0),
    (N'OEXP_MeterReading_Component', N'ReadEdit_Tab', N'HU', N'Leolvasás', 0, 0, 0),
    (N'OEXP_MeterReading_Component', N'ReadEdit_Tab', N'EN', N'Reading', 0, 0, 0),
    (N'OEXP_MeterReading_Screen', N'ReadList', N'HU', N'Leolvasások', 0, 0, 0),
    (N'OEXP_MeterReading_Screen', N'ReadList', N'EN', N'Readings', 0, 0, 0),
    (N'OEXP_MeterReading_Screen', N'ReadEdit', N'HU', N'Leolvasás', 0, 0, 0),
    (N'OEXP_MeterReading_Screen', N'ReadEdit', N'EN', N'Reading', 0, 0, 0),
    (N'OEXP_MeterReading_MM', N'ReadList', N'HU', N'Leolvasások', 0, 0, 0),
    (N'OEXP_MeterReading_MM', N'ReadList', N'EN', N'Readings', 0, 0, 0),
    (N'OEXP_MeterReading_MM', N'Application', N'HU', N'MérőÓra', 0, 0, 0),
    (N'OEXP_MeterReading_MM', N'Application', N'EN', N'MeterReading', 0, 0, 0)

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
