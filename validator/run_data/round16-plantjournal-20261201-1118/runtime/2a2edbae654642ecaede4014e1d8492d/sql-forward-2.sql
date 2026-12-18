DECLARE @LabelLookups TABLE
(
    [TableName] NVARCHAR(100), [FieldName] NVARCHAR(100), [Lang] NVARCHAR(5),
    [Label] NVARCHAR(MAX), [LookupID] INT, [LookupQuery] NVARCHAR(MAX),
    [Department] INT, [Deleted] TINYINT
)
INSERT INTO @LabelLookups
    ([TableName], [FieldName], [Lang], [Label], [LookupID], [LookupQuery], [Department], [Deleted])
VALUES
    (N'OEXP_PlantJournal_UI', N'Plant', N'HU', N'Növény', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Plant', N'EN', N'Plant', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'RequiredName', N'HU', N'A növény neve kötelező (legfeljebb 200 karakter).', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'RequiredName', N'EN', N'Plant name is required (at most 200 characters).', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Care', N'HU', N'Gondozás', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Care', N'EN', N'Care entry', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'InvalidCare', N'HU', N'A gondozás adatai érvénytelenek.', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'InvalidCare', N'EN', N'Care entry values are invalid.', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Plants', N'HU', N'Növények', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Plants', N'EN', N'Plants', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Cares', N'HU', N'Gondozások', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Cares', N'EN', N'Care entries', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Overview', N'HU', N'Gondozási áttekintő', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Overview', N'EN', N'Care overview', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'Name', N'HU', N'Növény neve', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'Name', N'EN', N'Plant name', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'Variety', N'HU', N'Fajta', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'Variety', N'EN', N'Variety', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'Location', N'HU', N'Hely', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'Location', N'EN', N'Location', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'CareDate', N'HU', N'Gondozás napja', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'CareDate', N'EN', N'Care date', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'Activity', N'HU', N'Tevékenység', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'Activity', N'EN', N'Activity', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'WaterMl', N'HU', N'Vízmennyiség (ml)', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'WaterMl', N'EN', N'Water amount (ml)', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'Notes', N'HU', N'Megjegyzés', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Field', N'Notes', N'EN', N'Notes', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'RequiredPlant', N'HU', N'Válasszon létező növényt.', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'RequiredPlant', N'EN', N'Select an existing plant.', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'RequiredDate', N'HU', N'Adjon meg érvényes gondozási napot.', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'RequiredDate', N'EN', N'Enter a valid care date.', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'InvalidActivity', N'HU', N'Válasszon érvényes tevékenységet.', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'InvalidActivity', N'EN', N'Select a valid activity.', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'InvalidWater', N'HU', N'A vízmennyiség 0,01–10000,00 ml lehet, legfeljebb két tizedesjeggyel, vagy üres.', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Validation', N'InvalidWater', N'EN', N'Water amount must be 0.01–10000.00 ml with at most two decimal places, or empty.', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Save', N'HU', N'Mentés', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Save', N'EN', N'Save', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Cancel', N'HU', N'Mégse', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'Cancel', N'EN', N'Cancel', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Enum', N'Watering', N'HU', N'Locsolás', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Enum', N'Watering', N'EN', N'Watering', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Enum', N'Feeding', N'HU', N'Tápoldatozás', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Enum', N'Feeding', N'EN', N'Feeding', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Enum', N'Repotting', N'HU', N'Átültetés', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_Enum', N'Repotting', N'EN', N'Repotting', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'NewPlant', N'HU', N'Új növény', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'NewPlant', N'EN', N'New plant', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'NewCare', N'HU', N'Új esemény', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'NewCare', N'EN', N'New care entry', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'PlantContext', N'HU', N'Kijelölt növény', 0, NULL, 0, 0),
    (N'OEXP_PlantJournal_UI', N'PlantContext', N'EN', N'Selected plant', 0, NULL, 0, 0)

UPDATE label
SET [Label] = owned.[Label], [LookupID] = owned.[LookupID],
    [LookupQuery] = owned.[LookupQuery], [Department] = owned.[Department], [Deleted] = 0
FROM [dbo].[FSYS_LabelLookup] AS label
INNER JOIN @LabelLookups AS owned
    ON owned.[TableName] = label.[TableName]
    AND owned.[FieldName] = label.[FieldName]
    AND owned.[Lang] = label.[Lang]
WHERE label.[TableName] LIKE N'OEXP[_]PlantJournal[_]%'

INSERT INTO [dbo].[FSYS_LabelLookup]
    ([TableName], [FieldName], [Lang], [Label], [LookupID], [LookupQuery], [Department], [Deleted])
SELECT owned.[TableName], owned.[FieldName], owned.[Lang], owned.[Label],
    owned.[LookupID], owned.[LookupQuery], owned.[Department], owned.[Deleted]
FROM @LabelLookups AS owned
WHERE NOT EXISTS
(
    SELECT 1 FROM [dbo].[FSYS_LabelLookup] AS label
    WHERE label.[TableName] = owned.[TableName]
        AND label.[FieldName] = owned.[FieldName]
        AND label.[Lang] = owned.[Lang]
)
GO
