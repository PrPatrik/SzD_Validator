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
    (N'OEXP_DonationDrive_BusinessObject', N'Donation', N'HU', N'Adomány', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'Donation', N'EN', N'Donation', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'Donation_Invalid', N'HU', N'Az adomány adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'Donation_Invalid', N'EN', N'The donation data is invalid.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'RequiredDonorName', N'HU', N'Az adományozó nevének megadása kötelező, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'RequiredDonorName', N'EN', N'Enter the donor''s name; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'InvalidAmount', N'HU', N'Az összeg 0,01 és 9999999,99 közötti, legfeljebb két tizedesjegyű érték legyen.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'InvalidAmount', N'EN', N'Amount must be from 0.01 to 9999999.99 with at most two decimals.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'InvalidCurrency', N'HU', N'Válasszon érvényes pénznemet.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'InvalidCurrency', N'EN', N'Select a valid currency.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'InvalidPurpose', N'HU', N'Válasszon érvényes célt.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'InvalidPurpose', N'EN', N'Select a valid purpose.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'RequiredDonatedOn', N'HU', N'Érvényes dátum megadása kötelező.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'RequiredDonatedOn', N'EN', N'Enter a valid date.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'InvalidIsAnonymous', N'HU', N'A névtelen jelölő értéke érvénytelen.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'InvalidIsAnonymous', N'EN', N'The anonymous flag value is invalid.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'InvalidAmountHuf', N'HU', N'A forintösszeg nem számítható vagy eltér a várt értéktől.', 0, 0, 0),
    (N'OEXP_DonationDrive_BusinessObject', N'InvalidAmountHuf', N'EN', N'The HUF amount could not be computed or does not match the expected value.', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'HUF', N'HU', N'HUF', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'HUF', N'EN', N'HUF', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'EUR', N'HU', N'EUR', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'EUR', N'EN', N'EUR', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'USD', N'HU', N'USD', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'USD', N'EN', N'USD', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'Education', N'HU', N'Oktatás', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'Education', N'EN', N'Education', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'Health', N'HU', N'Egészség', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'Health', N'EN', N'Health', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'Environment', N'HU', N'Környezet', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'Environment', N'EN', N'Environment', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'Other', N'HU', N'Egyéb', 0, 0, 0),
    (N'OEXP_DonationDrive_Enum', N'Other', N'EN', N'Other', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Caption', N'HU', N'Adomány', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Caption', N'EN', N'Donation', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_DonorName', N'HU', N'Adományozó', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_DonorName', N'EN', N'Donor', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Amount', N'HU', N'Összeg', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Amount', N'EN', N'Amount', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Currency', N'HU', N'Pénznem', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Currency', N'EN', N'Currency', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Purpose', N'HU', N'Cél', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Purpose', N'EN', N'Purpose', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_DonatedOn', N'HU', N'Dátum', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_DonatedOn', N'EN', N'Date', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_IsAnonymous', N'HU', N'Névtelen', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_IsAnonymous', N'EN', N'Anonymous', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_AmountHuf', N'HU', N'Összeg forintban', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_AmountHuf', N'EN', N'Amount in HUF', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_DonationDrive_EditForm', N'Donation_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_Caption', N'HU', N'Adományok', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_Caption', N'EN', N'Donations', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_DonorName', N'HU', N'Adományozó', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_DonorName', N'EN', N'Donor', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_Amount', N'HU', N'Összeg', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_Amount', N'EN', N'Amount', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_Currency', N'HU', N'Pénznem', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_Currency', N'EN', N'Currency', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_AmountHuf', N'HU', N'Összeg forintban', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_AmountHuf', N'EN', N'Amount in HUF', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_Purpose', N'HU', N'Cél', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_Purpose', N'EN', N'Purpose', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_DonatedOn', N'HU', N'Dátum', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_DonatedOn', N'EN', N'Date', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_IsAnonymous', N'HU', N'Névtelen', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_IsAnonymous', N'EN', N'Anonymous', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_New', N'HU', N'Új adomány', 0, 0, 0),
    (N'OEXP_DonationDrive_DisplayDefinition', N'DonationList_New', N'EN', N'New donation', 0, 0, 0),
    (N'OEXP_DonationDrive_Component', N'DonationList_Tab', N'HU', N'Adományok', 0, 0, 0),
    (N'OEXP_DonationDrive_Component', N'DonationList_Tab', N'EN', N'Donations', 0, 0, 0),
    (N'OEXP_DonationDrive_Component', N'DonationEdit_Tab', N'HU', N'Adomány', 0, 0, 0),
    (N'OEXP_DonationDrive_Component', N'DonationEdit_Tab', N'EN', N'Donation', 0, 0, 0),
    (N'OEXP_DonationDrive_Screen', N'DonationList', N'HU', N'Adományok', 0, 0, 0),
    (N'OEXP_DonationDrive_Screen', N'DonationList', N'EN', N'Donations', 0, 0, 0),
    (N'OEXP_DonationDrive_Screen', N'DonationEdit', N'HU', N'Adomány', 0, 0, 0),
    (N'OEXP_DonationDrive_Screen', N'DonationEdit', N'EN', N'Donation', 0, 0, 0),
    (N'OEXP_DonationDrive_MM', N'DonationList', N'HU', N'Adományok', 0, 0, 0),
    (N'OEXP_DonationDrive_MM', N'DonationList', N'EN', N'Donations', 0, 0, 0),
    (N'OEXP_DonationDrive_MM', N'Application', N'HU', N'AdományGyűjtés', 0, 0, 0),
    (N'OEXP_DonationDrive_MM', N'Application', N'EN', N'DonationDrive', 0, 0, 0)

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
