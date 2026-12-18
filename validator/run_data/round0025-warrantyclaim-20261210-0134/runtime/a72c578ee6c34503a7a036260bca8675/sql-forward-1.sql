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
    (N'OEXP_WarrantyClaim_BusinessObject', N'Claim', N'HU', N'Garanciaügy', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'Claim', N'EN', N'Warranty claim', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'Claim_Invalid', N'HU', N'A garanciaügy adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'Claim_Invalid', N'EN', N'The warranty claim data is invalid.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'RequiredProductName', N'HU', N'A termék nevének megadása kötelező, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'RequiredProductName', N'EN', N'Enter the product name; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'RequiredPurchasedOn', N'HU', N'Érvényes vásárlási nap megadása kötelező.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'RequiredPurchasedOn', N'EN', N'Enter a valid purchase date.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'RequiredReportedOn', N'HU', N'Érvényes bejelentési nap megadása kötelező.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'RequiredReportedOn', N'EN', N'Enter a valid report date.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'InvalidDateOrder', N'HU', N'A vásárlás napja nem lehet később a bejelentés napjánál.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'InvalidDateOrder', N'EN', N'The purchase date cannot be after the report date.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'RequiredDescription', N'HU', N'A hiba leírásának megadása kötelező, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'RequiredDescription', N'EN', N'Enter a description; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'InvalidStatus', N'HU', N'Válasszon érvényes státuszt.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'InvalidStatus', N'EN', N'Select a valid status.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'InvalidEstimatedCost', N'HU', N'A becsült költség 0,00 és 9999999,99 közötti, legfeljebb két tizedesjegyű érték legyen.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_BusinessObject', N'InvalidEstimatedCost', N'EN', N'Estimated cost must be from 0.00 to 9999999.99 with at most two decimals.', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Enum', N'New', N'HU', N'Új', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Enum', N'New', N'EN', N'New', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Enum', N'InReview', N'HU', N'Vizsgálat alatt', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Enum', N'InReview', N'EN', N'In review', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Enum', N'Accepted', N'HU', N'Elfogadva', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Enum', N'Accepted', N'EN', N'Accepted', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Enum', N'Rejected', N'HU', N'Elutasítva', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Enum', N'Rejected', N'EN', N'Rejected', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_Caption', N'HU', N'Garanciaügy', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_Caption', N'EN', N'Warranty claim', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_ProductName', N'HU', N'Termék', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_ProductName', N'EN', N'Product', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_PurchasedOn', N'HU', N'Vásárlás napja', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_PurchasedOn', N'EN', N'Purchased on', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_ReportedOn', N'HU', N'Bejelentés napja', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_ReportedOn', N'EN', N'Reported on', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_Description', N'HU', N'Hiba leírása', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_Description', N'EN', N'Description', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_Status', N'HU', N'Státusz', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_Status', N'EN', N'Status', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_EstimatedCost', N'HU', N'Becsült költség', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_EstimatedCost', N'EN', N'Estimated cost', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_WarrantyClaim_EditForm', N'Claim_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_Caption', N'HU', N'Bejelentések', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_Caption', N'EN', N'Claims', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_ProductName', N'HU', N'Termék', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_ProductName', N'EN', N'Product', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_PurchasedOn', N'HU', N'Vásárlás napja', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_PurchasedOn', N'EN', N'Purchased on', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_ReportedOn', N'HU', N'Bejelentés napja', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_ReportedOn', N'EN', N'Reported on', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_Status', N'HU', N'Státusz', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_Status', N'EN', N'Status', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_EstimatedCost', N'HU', N'Becsült költség', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_EstimatedCost', N'EN', N'Estimated cost', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_New', N'HU', N'Új bejelentés', 0, 0, 0),
    (N'OEXP_WarrantyClaim_DisplayDefinition', N'ClaimList_New', N'EN', N'New claim', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Component', N'ClaimList_Tab', N'HU', N'Bejelentések', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Component', N'ClaimList_Tab', N'EN', N'Claims', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Component', N'ClaimEdit_Tab', N'HU', N'Garanciaügy', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Component', N'ClaimEdit_Tab', N'EN', N'Warranty claim', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Screen', N'ClaimList', N'HU', N'Bejelentések', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Screen', N'ClaimList', N'EN', N'Claims', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Screen', N'ClaimEdit', N'HU', N'Garanciaügy', 0, 0, 0),
    (N'OEXP_WarrantyClaim_Screen', N'ClaimEdit', N'EN', N'Warranty claim', 0, 0, 0),
    (N'OEXP_WarrantyClaim_MM', N'ClaimList', N'HU', N'Bejelentések', 0, 0, 0),
    (N'OEXP_WarrantyClaim_MM', N'ClaimList', N'EN', N'Claims', 0, 0, 0),
    (N'OEXP_WarrantyClaim_MM', N'Application', N'HU', N'GaranciaÜgy', 0, 0, 0),
    (N'OEXP_WarrantyClaim_MM', N'Application', N'EN', N'WarrantyClaim', 0, 0, 0)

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
