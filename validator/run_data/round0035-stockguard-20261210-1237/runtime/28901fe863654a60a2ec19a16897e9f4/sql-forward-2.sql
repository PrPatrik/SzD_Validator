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
    (N'OEXP_StockGuard_BusinessObject', N'Item', N'HU', N'Cikk', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'Item', N'EN', N'Item', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'Item_Invalid', N'HU', N'A cikk adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'Item_Invalid', N'EN', N'The item data is invalid.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'RequiredItemCode', N'HU', N'A kód megadása kötelező, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'RequiredItemCode', N'EN', N'Enter the item code; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'RequiredItemName', N'HU', N'A név megadása kötelező, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'RequiredItemName', N'EN', N'Enter the item name; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'InvalidMinStock', N'HU', N'A minimum készlet 0 és 99999 közötti egész szám legyen.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'InvalidMinStock', N'EN', N'Minimum stock must be an integer from 0 to 99999.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'Movement', N'HU', N'Készletmozgás', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'Movement', N'EN', N'Movement', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'Movement_Invalid', N'HU', N'A mozgás adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'Movement_Invalid', N'EN', N'The movement data is invalid.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'InvalidItem', N'HU', N'Válasszon egy létező, nem törölt cikket.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'InvalidItem', N'EN', N'Select an existing, active item.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'InvalidDirection', N'HU', N'Válasszon érvényes irányt.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'InvalidDirection', N'EN', N'Select a valid direction.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'InvalidQuantity', N'HU', N'A mennyiség 1 és 99999 közötti egész szám legyen.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'InvalidQuantity', N'EN', N'Quantity must be an integer from 1 to 99999.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'RequiredMovedOn', N'HU', N'A dátum megadása kötelező.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'RequiredMovedOn', N'EN', N'Enter the moved-on date.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'InsufficientStock', N'HU', N'A készlet nem elegendő ehhez a kiadáshoz.', 0, 0, 0),
    (N'OEXP_StockGuard_BusinessObject', N'InsufficientStock', N'EN', N'Insufficient stock for this withdrawal.', 0, 0, 0),
    (N'OEXP_StockGuard_Enum', N'In', N'HU', N'Bevétel', 0, 0, 0),
    (N'OEXP_StockGuard_Enum', N'In', N'EN', N'In', 0, 0, 0),
    (N'OEXP_StockGuard_Enum', N'Out', N'HU', N'Kiadás', 0, 0, 0),
    (N'OEXP_StockGuard_Enum', N'Out', N'EN', N'Out', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_Caption', N'HU', N'Cikk', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_Caption', N'EN', N'Item', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_ItemCode', N'HU', N'Kód', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_ItemCode', N'EN', N'Code', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_ItemName', N'HU', N'Név', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_ItemName', N'EN', N'Name', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_MinStock', N'HU', N'Minimum készlet', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_MinStock', N'EN', N'Minimum stock', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_CurrentStock', N'HU', N'Aktuális készlet', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_CurrentStock', N'EN', N'Current stock', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Item_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Caption', N'HU', N'Készletmozgás', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Caption', N'EN', N'Movement', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Item', N'HU', N'Cikk', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Item', N'EN', N'Item', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Direction', N'HU', N'Irány', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Direction', N'EN', N'Direction', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Quantity', N'HU', N'Mennyiség', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Quantity', N'EN', N'Quantity', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_MovedOn', N'HU', N'Dátum', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_MovedOn', N'EN', N'Date', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_StockGuard_EditForm', N'Movement_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_Caption', N'HU', N'Cikkek', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_Caption', N'EN', N'Items', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_ItemCode', N'HU', N'Kód', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_ItemCode', N'EN', N'Code', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_ItemName', N'HU', N'Név', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_ItemName', N'EN', N'Name', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_MinStock', N'HU', N'Minimum készlet', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_MinStock', N'EN', N'Minimum stock', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_CurrentStock', N'HU', N'Aktuális készlet', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_CurrentStock', N'EN', N'Current stock', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_NeedsReorder', N'HU', N'Utánrendelendő', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_NeedsReorder', N'EN', N'Needs reorder', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_New', N'HU', N'Új cikk', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemList_New', N'EN', N'New item', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemQTB_Caption', N'HU', N'Cikkek', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemQTB_Caption', N'EN', N'Items', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemQTB_ItemID', N'HU', N'Cikk azonosító', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemQTB_ItemID', N'EN', N'Item ID', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemQTB_ItemName', N'HU', N'Név', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'ItemQTB_ItemName', N'EN', N'Name', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_Caption', N'HU', N'Mozgások', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_Caption', N'EN', N'Movements', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_Item', N'HU', N'Cikk', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_Item', N'EN', N'Item', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_Direction', N'HU', N'Irány', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_Direction', N'EN', N'Direction', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_Quantity', N'HU', N'Mennyiség', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_Quantity', N'EN', N'Quantity', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_MovedOn', N'HU', N'Dátum', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_MovedOn', N'EN', N'Date', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_New', N'HU', N'Új mozgás', 0, 0, 0),
    (N'OEXP_StockGuard_DisplayDefinition', N'MovementList_New', N'EN', N'New movement', 0, 0, 0),
    (N'OEXP_StockGuard_Component', N'ItemList_Tab', N'HU', N'Cikkek', 0, 0, 0),
    (N'OEXP_StockGuard_Component', N'ItemList_Tab', N'EN', N'Items', 0, 0, 0),
    (N'OEXP_StockGuard_Component', N'ItemEdit_Tab', N'HU', N'Cikk', 0, 0, 0),
    (N'OEXP_StockGuard_Component', N'ItemEdit_Tab', N'EN', N'Item', 0, 0, 0),
    (N'OEXP_StockGuard_Component', N'ItemQTB_Tab', N'HU', N'Cikkek', 0, 0, 0),
    (N'OEXP_StockGuard_Component', N'ItemQTB_Tab', N'EN', N'Items', 0, 0, 0),
    (N'OEXP_StockGuard_Component', N'MovementList_Tab', N'HU', N'Mozgások', 0, 0, 0),
    (N'OEXP_StockGuard_Component', N'MovementList_Tab', N'EN', N'Movements', 0, 0, 0),
    (N'OEXP_StockGuard_Component', N'MovementEdit_Tab', N'HU', N'Mozgás', 0, 0, 0),
    (N'OEXP_StockGuard_Component', N'MovementEdit_Tab', N'EN', N'Movement', 0, 0, 0),
    (N'OEXP_StockGuard_Screen', N'ItemList', N'HU', N'Cikkek', 0, 0, 0),
    (N'OEXP_StockGuard_Screen', N'ItemList', N'EN', N'Items', 0, 0, 0),
    (N'OEXP_StockGuard_Screen', N'ItemEdit', N'HU', N'Cikk', 0, 0, 0),
    (N'OEXP_StockGuard_Screen', N'ItemEdit', N'EN', N'Item', 0, 0, 0),
    (N'OEXP_StockGuard_Screen', N'ItemQTB', N'HU', N'Cikkek', 0, 0, 0),
    (N'OEXP_StockGuard_Screen', N'ItemQTB', N'EN', N'Items', 0, 0, 0),
    (N'OEXP_StockGuard_Screen', N'MovementList', N'HU', N'Mozgások', 0, 0, 0),
    (N'OEXP_StockGuard_Screen', N'MovementList', N'EN', N'Movements', 0, 0, 0),
    (N'OEXP_StockGuard_Screen', N'MovementEdit', N'HU', N'Mozgás', 0, 0, 0),
    (N'OEXP_StockGuard_Screen', N'MovementEdit', N'EN', N'Movement', 0, 0, 0),
    (N'OEXP_StockGuard_MM', N'ItemList', N'HU', N'Cikkek', 0, 0, 0),
    (N'OEXP_StockGuard_MM', N'ItemList', N'EN', N'Items', 0, 0, 0),
    (N'OEXP_StockGuard_MM', N'MovementList', N'HU', N'Mozgások', 0, 0, 0),
    (N'OEXP_StockGuard_MM', N'MovementList', N'EN', N'Movements', 0, 0, 0),
    (N'OEXP_StockGuard_MM', N'Application', N'HU', N'KészletŐr', 0, 0, 0),
    (N'OEXP_StockGuard_MM', N'Application', N'EN', N'StockGuard', 0, 0, 0)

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
