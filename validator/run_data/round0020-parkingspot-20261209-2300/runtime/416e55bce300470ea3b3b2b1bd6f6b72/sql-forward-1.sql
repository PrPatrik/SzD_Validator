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
    (N'OEXP_ParkingSpot_BusinessObject', N'Spot', N'HU', N'Parkolóhely', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'Spot', N'EN', N'Parking spot', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'Spot_Invalid', N'HU', N'A parkolóhely adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'Spot_Invalid', N'EN', N'The parking spot data is invalid.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'RequiredSpotCode', N'HU', N'A helyjel megadása kötelező, legfeljebb 10 karakterrel, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'RequiredSpotCode', N'EN', N'Enter a spot code of at most 10 characters; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'InvalidLevel', N'HU', N'A szint −3 és 12 közötti egész szám legyen.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'InvalidLevel', N'EN', N'Level must be an integer from -3 to 12.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'InvalidHasCharger', N'HU', N'A tölthető jelölő értéke érvénytelen.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'InvalidHasCharger', N'EN', N'The EV charging flag value is invalid.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'InvalidMonthlyFee', N'HU', N'A havi díj 0,00 és 99999,99 közötti, legfeljebb két tizedesjegyű érték legyen.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'InvalidMonthlyFee', N'EN', N'Monthly fee must be from 0.00 to 99999.99 with at most two decimals.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'InvalidNotes', N'HU', N'A megjegyzés legfeljebb 500 karakter lehet.', 0, 0, 0),
    (N'OEXP_ParkingSpot_BusinessObject', N'InvalidNotes', N'EN', N'Notes must not exceed 500 characters.', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_Caption', N'HU', N'Parkolóhely', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_Caption', N'EN', N'Parking spot', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_SpotCode', N'HU', N'Helyjel', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_SpotCode', N'EN', N'Spot code', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_Level', N'HU', N'Szint', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_Level', N'EN', N'Level', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_HasCharger', N'HU', N'Tölthető', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_HasCharger', N'EN', N'EV charging', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_MonthlyFee', N'HU', N'Havi díj', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_MonthlyFee', N'EN', N'Monthly fee', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_Notes', N'HU', N'Megjegyzés', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_Notes', N'EN', N'Notes', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_ParkingSpot_EditForm', N'Spot_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_Caption', N'HU', N'Parkolóhelyek', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_Caption', N'EN', N'Parking spots', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_SpotCode', N'HU', N'Helyjel', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_SpotCode', N'EN', N'Spot code', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_Level', N'HU', N'Szint', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_Level', N'EN', N'Level', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_HasCharger', N'HU', N'Tölthető', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_HasCharger', N'EN', N'EV charging', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_MonthlyFee', N'HU', N'Havi díj', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_MonthlyFee', N'EN', N'Monthly fee', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_New', N'HU', N'Új hely', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_New', N'EN', N'New spot', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_Yes', N'HU', N'Igen', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_Yes', N'EN', N'Yes', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_No', N'HU', N'Nem', 0, 0, 0),
    (N'OEXP_ParkingSpot_DisplayDefinition', N'SpotList_No', N'EN', N'No', 0, 0, 0),
    (N'OEXP_ParkingSpot_Component', N'SpotList_Tab', N'HU', N'Parkolóhelyek', 0, 0, 0),
    (N'OEXP_ParkingSpot_Component', N'SpotList_Tab', N'EN', N'Parking spots', 0, 0, 0),
    (N'OEXP_ParkingSpot_Component', N'SpotEdit_Tab', N'HU', N'Parkolóhely', 0, 0, 0),
    (N'OEXP_ParkingSpot_Component', N'SpotEdit_Tab', N'EN', N'Parking spot', 0, 0, 0),
    (N'OEXP_ParkingSpot_Screen', N'SpotList', N'HU', N'Parkolóhelyek', 0, 0, 0),
    (N'OEXP_ParkingSpot_Screen', N'SpotList', N'EN', N'Parking spots', 0, 0, 0),
    (N'OEXP_ParkingSpot_Screen', N'SpotEdit', N'HU', N'Parkolóhely', 0, 0, 0),
    (N'OEXP_ParkingSpot_Screen', N'SpotEdit', N'EN', N'Parking spot', 0, 0, 0),
    (N'OEXP_ParkingSpot_MM', N'SpotList', N'HU', N'Parkolóhelyek', 0, 0, 0),
    (N'OEXP_ParkingSpot_MM', N'SpotList', N'EN', N'Parking spots', 0, 0, 0),
    (N'OEXP_ParkingSpot_MM', N'Application', N'HU', N'ParkolóHely', 0, 0, 0),
    (N'OEXP_ParkingSpot_MM', N'Application', N'EN', N'ParkingSpot', 0, 0, 0)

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
