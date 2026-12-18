DECLARE @LabelLookups TABLE
(
    [TableName] NVARCHAR(100),
    [FieldName] NVARCHAR(100),
    [Lang] NVARCHAR(5),
    [Label] NVARCHAR(MAX),
    [LookupID] INT,
    [LookupQuery] NVARCHAR(MAX),
    [Department] INT,
    [Deleted] TINYINT
)

INSERT INTO @LabelLookups
    ([TableName], [FieldName], [Lang], [Label], [LookupID], [LookupQuery], [Department], [Deleted])
VALUES
    (N'OEXP_ExpenseNote_BusinessObject', N'Entry', N'HU', N'Kiadás', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'Entry', N'EN', N'Expense', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'RequiredTitle', N'HU', N'A megnevezés megadása kötelező.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'RequiredTitle', N'EN', N'Description is required.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'RequiredDate', N'HU', N'A kiadás napjának megadása kötelező.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'RequiredDate', N'EN', N'Expense date is required.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'InvalidCategory', N'HU', N'Válasszon érvényes kategóriát.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'InvalidCategory', N'EN', N'Select a valid category.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'InvalidNetAmount', N'HU', N'Adjon meg 0,01 és 1000000,00 közötti összeget, legfeljebb két tizedesjeggyel.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'InvalidNetAmount', N'EN', N'Enter an amount between 0.01 and 1000000.00 with at most two decimal places.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'InvalidVatRate', N'HU', N'Az áfa értéke 0 vagy 27 lehet.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'InvalidVatRate', N'EN', N'VAT must be 0 or 27.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'InvalidCalculatedAmounts', N'HU', N'A számított összegek hiányoznak vagy eltérnek. Próbálja újra.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_BusinessObject', N'InvalidCalculatedAmounts', N'EN', N'Calculated amounts are missing or inconsistent. Try again.', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Caption', N'HU', N'Kiadás', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Caption', N'EN', N'Expense', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Title', N'HU', N'Megnevezés', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Title', N'EN', N'Description', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_ExpenseDate', N'HU', N'Kiadás napja', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_ExpenseDate', N'EN', N'Expense date', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Category', N'HU', N'Kategória', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Category', N'EN', N'Category', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_NetAmount', N'HU', N'Nettó összeg (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_NetAmount', N'EN', N'Net amount (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_VatRate', N'HU', N'Áfa (%)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_VatRate', N'EN', N'VAT (%)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_VatAmount', N'HU', N'Áfaösszeg (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_VatAmount', N'EN', N'VAT amount (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_GrossAmount', N'HU', N'Bruttó összeg (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_GrossAmount', N'EN', N'Gross amount (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Notes', N'HU', N'Megjegyzés', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Notes', N'EN', N'Notes', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Save', N'HU', N'Mentés', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Save', N'EN', N'Save', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Cancel', N'HU', N'Mégse', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_EditForm', N'Entry_Cancel', N'EN', N'Cancel', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_Caption', N'HU', N'Kiadások', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_Caption', N'EN', N'Expenses', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_Title', N'HU', N'Megnevezés', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_Title', N'EN', N'Description', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_ExpenseDate', N'HU', N'Kiadás napja', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_ExpenseDate', N'EN', N'Expense date', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_Category', N'HU', N'Kategória', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_Category', N'EN', N'Category', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_NetAmount', N'HU', N'Nettó összeg (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_NetAmount', N'EN', N'Net amount (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_VatRate', N'HU', N'Áfa (%)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_VatRate', N'EN', N'VAT (%)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_VatAmount', N'HU', N'Áfaösszeg (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_VatAmount', N'EN', N'VAT amount (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_GrossAmount', N'HU', N'Bruttó összeg (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_GrossAmount', N'EN', N'Gross amount (HUF)', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_FilterCategory', N'HU', N'Kategória', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_FilterCategory', N'EN', N'Category', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_New', N'HU', N'Új', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_DisplayDefinition', N'List_New', N'EN', N'New', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Screen', N'List', N'HU', N'Kiadások', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Screen', N'List', N'EN', N'Expenses', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Screen', N'Edit', N'HU', N'Kiadás', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Screen', N'Edit', N'EN', N'Expense', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Component', N'List', N'HU', N'Kiadások', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Component', N'List', N'EN', N'Expenses', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Component', N'Edit', N'HU', N'Kiadás', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Component', N'Edit', N'EN', N'Expense', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_MM', N'Expenses', N'HU', N'Kiadások', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_MM', N'Expenses', N'EN', N'Expenses', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Enum', N'Travel', N'HU', N'Utazás', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Enum', N'Travel', N'EN', N'Travel', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Enum', N'Supplies', N'HU', N'Irodaszer', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Enum', N'Supplies', N'EN', N'Office supplies', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Enum', N'Other', N'HU', N'Egyéb', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Enum', N'Other', N'EN', N'Other', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Enum', N'Vat0', N'HU', N'0%', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Enum', N'Vat0', N'EN', N'0%', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Enum', N'Vat27', N'HU', N'27%', 0, NULL, 0, 0),
    (N'OEXP_ExpenseNote_Enum', N'Vat27', N'EN', N'27%', 0, NULL, 0, 0)

DELETE label
FROM [dbo].[FSYS_LabelLookup] AS label
INNER JOIN @LabelLookups AS owned
    ON owned.[TableName] = label.[TableName]
    AND owned.[FieldName] = label.[FieldName]
    AND owned.[Lang] = label.[Lang]

INSERT INTO [dbo].[FSYS_LabelLookup]
    ([TableName], [FieldName], [Lang], [Label], [LookupID], [LookupQuery], [Department], [Deleted])
SELECT owned.[TableName], owned.[FieldName], owned.[Lang], owned.[Label],
    owned.[LookupID], owned.[LookupQuery], owned.[Department], owned.[Deleted]
FROM @LabelLookups AS owned
GO