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
    (N'OEXP_SupplierBook_BusinessObject', N'Supplier', N'HU', N'Szállító', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'Supplier', N'EN', N'Supplier', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'Supplier_Invalid', N'HU', N'A szállító adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'Supplier_Invalid', N'EN', N'The supplier data is invalid.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'RequiredSupplierName', N'HU', N'A szállító nevének megadása kötelező, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'RequiredSupplierName', N'EN', N'Enter the supplier name; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'InvalidTaxNumber', N'HU', N'Az adószám pontosan NNNNNNNN-N-NN formátumú legyen.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'InvalidTaxNumber', N'EN', N'Tax number must be in the exact NNNNNNNN-N-NN format.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'InvalidEmail', N'HU', N'Az e-mail cím formátuma érvénytelen.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'InvalidEmail', N'EN', N'The email address format is invalid.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'InvalidRating', N'HU', N'Az értékelés 1 és 5 közötti egész szám legyen.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'InvalidRating', N'EN', N'Rating must be an integer from 1 to 5.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'InvalidStatus', N'HU', N'Válasszon érvényes állapotot.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'InvalidStatus', N'EN', N'Select a valid status.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'InvalidPaymentDays', N'HU', N'A fizetési határidő 0 és 180 közötti egész nap legyen.', 0, 0, 0),
    (N'OEXP_SupplierBook_BusinessObject', N'InvalidPaymentDays', N'EN', N'Payment days must be an integer from 0 to 180.', 0, 0, 0),
    (N'OEXP_SupplierBook_Enum', N'Candidate', N'HU', N'Jelölt', 0, 0, 0),
    (N'OEXP_SupplierBook_Enum', N'Candidate', N'EN', N'Candidate', 0, 0, 0),
    (N'OEXP_SupplierBook_Enum', N'Approved', N'HU', N'Jóváhagyott', 0, 0, 0),
    (N'OEXP_SupplierBook_Enum', N'Approved', N'EN', N'Approved', 0, 0, 0),
    (N'OEXP_SupplierBook_Enum', N'Blocked', N'HU', N'Tiltott', 0, 0, 0),
    (N'OEXP_SupplierBook_Enum', N'Blocked', N'EN', N'Blocked', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_Caption', N'HU', N'Szállító', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_Caption', N'EN', N'Supplier', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_SupplierName', N'HU', N'Név', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_SupplierName', N'EN', N'Name', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_TaxNumber', N'HU', N'Adószám', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_TaxNumber', N'EN', N'Tax number', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_ContactEmail', N'HU', N'E-mail', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_ContactEmail', N'EN', N'Email', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_Rating', N'HU', N'Értékelés', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_Rating', N'EN', N'Rating', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_Status', N'HU', N'Állapot', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_Status', N'EN', N'Status', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_PaymentDays', N'HU', N'Fizetési határidő (nap)', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_PaymentDays', N'EN', N'Payment days', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_SupplierBook_EditForm', N'Supplier_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_Caption', N'HU', N'Szállítók', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_Caption', N'EN', N'Suppliers', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_SupplierName', N'HU', N'Név', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_SupplierName', N'EN', N'Name', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_TaxNumber', N'HU', N'Adószám', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_TaxNumber', N'EN', N'Tax number', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_ContactEmail', N'HU', N'E-mail', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_ContactEmail', N'EN', N'Email', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_Rating', N'HU', N'Értékelés', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_Rating', N'EN', N'Rating', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_Status', N'HU', N'Állapot', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_Status', N'EN', N'Status', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_PaymentDays', N'HU', N'Fizetési határidő (nap)', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_PaymentDays', N'EN', N'Payment days', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_New', N'HU', N'Új szállító', 0, 0, 0),
    (N'OEXP_SupplierBook_DisplayDefinition', N'SupplierList_New', N'EN', N'New supplier', 0, 0, 0),
    (N'OEXP_SupplierBook_Component', N'SupplierList_Tab', N'HU', N'Szállítók', 0, 0, 0),
    (N'OEXP_SupplierBook_Component', N'SupplierList_Tab', N'EN', N'Suppliers', 0, 0, 0),
    (N'OEXP_SupplierBook_Component', N'SupplierEdit_Tab', N'HU', N'Szállító', 0, 0, 0),
    (N'OEXP_SupplierBook_Component', N'SupplierEdit_Tab', N'EN', N'Supplier', 0, 0, 0),
    (N'OEXP_SupplierBook_Screen', N'SupplierList', N'HU', N'Szállítók', 0, 0, 0),
    (N'OEXP_SupplierBook_Screen', N'SupplierList', N'EN', N'Suppliers', 0, 0, 0),
    (N'OEXP_SupplierBook_Screen', N'SupplierEdit', N'HU', N'Szállító', 0, 0, 0),
    (N'OEXP_SupplierBook_Screen', N'SupplierEdit', N'EN', N'Supplier', 0, 0, 0),
    (N'OEXP_SupplierBook_MM', N'SupplierList', N'HU', N'Szállítók', 0, 0, 0),
    (N'OEXP_SupplierBook_MM', N'SupplierList', N'EN', N'Suppliers', 0, 0, 0),
    (N'OEXP_SupplierBook_MM', N'Application', N'HU', N'SzállítóKönyv', 0, 0, 0),
    (N'OEXP_SupplierBook_MM', N'Application', N'EN', N'SupplierBook', 0, 0, 0)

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
