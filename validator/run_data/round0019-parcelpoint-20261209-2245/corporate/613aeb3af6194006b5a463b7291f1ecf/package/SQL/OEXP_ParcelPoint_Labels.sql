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
    (N'OEXP_ParcelPoint_BusinessObject', N'Parcel', N'HU', N'Csomag', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'Parcel', N'EN', N'Parcel', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'Parcel_Invalid', N'HU', N'A csomag adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'Parcel_Invalid', N'EN', N'The parcel data is invalid.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'RequiredTrackingNumber', N'HU', N'A követési szám megadása kötelező, legfeljebb 40 karakterrel, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'RequiredTrackingNumber', N'EN', N'Enter a tracking number of at most 40 characters; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'RequiredRecipientName', N'HU', N'A címzett nevének megadása kötelező.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'RequiredRecipientName', N'EN', N'Enter the recipient''s name.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'RequiredReceivedOn', N'HU', N'Érvényes beérkezési nap megadása kötelező.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'RequiredReceivedOn', N'EN', N'Enter a valid received date.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'InvalidWeightGrams', N'HU', N'A súly 1 és 50000 közötti egész gramm legyen.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'InvalidWeightGrams', N'EN', N'Weight must be an integer from 1 to 50000 grams.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'InvalidNotes', N'HU', N'A megjegyzés legfeljebb 500 karakter lehet.', 0, 0, 0),
    (N'OEXP_ParcelPoint_BusinessObject', N'InvalidNotes', N'EN', N'Notes must not exceed 500 characters.', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_Caption', N'HU', N'Csomag', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_Caption', N'EN', N'Parcel', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_TrackingNumber', N'HU', N'Követési szám', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_TrackingNumber', N'EN', N'Tracking number', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_RecipientName', N'HU', N'Címzett', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_RecipientName', N'EN', N'Recipient', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_ReceivedOn', N'HU', N'Beérkezés napja', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_ReceivedOn', N'EN', N'Received on', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_WeightGrams', N'HU', N'Súly (g)', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_WeightGrams', N'EN', N'Weight (g)', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_Notes', N'HU', N'Megjegyzés', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_Notes', N'EN', N'Notes', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_ParcelPoint_EditForm', N'Parcel_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_Caption', N'HU', N'Csomagok', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_Caption', N'EN', N'Parcels', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_TrackingNumber', N'HU', N'Követési szám', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_TrackingNumber', N'EN', N'Tracking number', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_RecipientName', N'HU', N'Címzett', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_RecipientName', N'EN', N'Recipient', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_ReceivedOn', N'HU', N'Beérkezés napja', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_ReceivedOn', N'EN', N'Received on', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_WeightGrams', N'HU', N'Súly (g)', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_WeightGrams', N'EN', N'Weight (g)', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_New', N'HU', N'Új csomag', 0, 0, 0),
    (N'OEXP_ParcelPoint_DisplayDefinition', N'ParcelList_New', N'EN', N'New parcel', 0, 0, 0),
    (N'OEXP_ParcelPoint_Component', N'ParcelList_Tab', N'HU', N'Csomagok', 0, 0, 0),
    (N'OEXP_ParcelPoint_Component', N'ParcelList_Tab', N'EN', N'Parcels', 0, 0, 0),
    (N'OEXP_ParcelPoint_Component', N'ParcelEdit_Tab', N'HU', N'Csomag', 0, 0, 0),
    (N'OEXP_ParcelPoint_Component', N'ParcelEdit_Tab', N'EN', N'Parcel', 0, 0, 0),
    (N'OEXP_ParcelPoint_Screen', N'ParcelList', N'HU', N'Csomagok', 0, 0, 0),
    (N'OEXP_ParcelPoint_Screen', N'ParcelList', N'EN', N'Parcels', 0, 0, 0),
    (N'OEXP_ParcelPoint_Screen', N'ParcelEdit', N'HU', N'Csomag', 0, 0, 0),
    (N'OEXP_ParcelPoint_Screen', N'ParcelEdit', N'EN', N'Parcel', 0, 0, 0),
    (N'OEXP_ParcelPoint_MM', N'ParcelList', N'HU', N'Csomagok', 0, 0, 0),
    (N'OEXP_ParcelPoint_MM', N'ParcelList', N'EN', N'Parcels', 0, 0, 0),
    (N'OEXP_ParcelPoint_MM', N'Application', N'HU', N'CsomagPont', 0, 0, 0),
    (N'OEXP_ParcelPoint_MM', N'Application', N'EN', N'ParcelPoint', 0, 0, 0)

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
