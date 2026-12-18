DECLARE @LabelLookups TABLE
(
    [TableName] NVARCHAR(100), [FieldName] NVARCHAR(100), [Lang] NVARCHAR(5),
    [Label] NVARCHAR(MAX), [LookupID] INT, [LookupQuery] NVARCHAR(MAX),
    [Department] INT, [Deleted] TINYINT
)
INSERT INTO @LabelLookups
    ([TableName], [FieldName], [Lang], [Label], [LookupID], [LookupQuery], [Department], [Deleted])
VALUES
    (N'OEXP_BoardShelf_UI', N'Game', N'HU', N'Társasjáték', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'Game', N'EN', N'Board game', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidGame', N'HU', N'A játék adatai érvénytelenek.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidGame', N'EN', N'Board game values are invalid.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'Games', N'HU', N'Társasjátékok', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'Games', N'EN', N'Board games', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'Name', N'HU', N'Játék neve', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'Name', N'EN', N'Game name', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'Category', N'HU', N'Kategória', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'Category', N'EN', N'Category', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'Owned', N'HU', N'Megvan', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'Owned', N'EN', N'Owned', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'Notes', N'HU', N'Megjegyzés', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'Notes', N'EN', N'Notes', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'RequiredName', N'HU', N'A játék neve kötelező (legfeljebb 200 karakter).', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'RequiredName', N'EN', N'Game name is required (at most 200 characters).', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidCategory', N'HU', N'Válasszon érvényes kategóriát.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidCategory', N'EN', N'Select a valid category.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidPlayerRange', N'HU', N'A minimum játékosszám nem lehet nagyobb a maximumnál.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidPlayerRange', N'EN', N'Minimum players must not exceed maximum players.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidOwned', N'HU', N'A Megvan értéke igen vagy nem lehet.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidOwned', N'EN', N'Owned must be true or false.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'MinPlayers', N'HU', N'Minimum játékos', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'MinPlayers', N'EN', N'Minimum players', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidMinPlayers', N'HU', N'A minimum játékosszám kötelező egész szám 1–20 között.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidMinPlayers', N'EN', N'Minimum players is required and must be an integer from 1 to 20.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'MaxPlayers', N'HU', N'Maximum játékos', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'MaxPlayers', N'EN', N'Maximum players', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidMaxPlayers', N'HU', N'A maximum játékosszám kötelező egész szám 1–20 között.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidMaxPlayers', N'EN', N'Maximum players is required and must be an integer from 1 to 20.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'DurationMinutes', N'HU', N'Játékidő (perc)', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Field', N'DurationMinutes', N'EN', N'Playing time (minutes)', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidDurationMinutes', N'HU', N'A játékidő kötelező egész szám 1–600 perc között.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Validation', N'InvalidDurationMinutes', N'EN', N'Playing time is required and must be an integer from 1 to 600 minutes.', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'Save', N'HU', N'Mentés', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'Save', N'EN', N'Save', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'Cancel', N'HU', N'Mégse', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'Cancel', N'EN', N'Cancel', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Enum', N'Family', N'HU', N'Családi', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Enum', N'Family', N'EN', N'Family', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Enum', N'Strategy', N'HU', N'Stratégiai', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Enum', N'Strategy', N'EN', N'Strategy', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Enum', N'Party', N'HU', N'Parti', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_Enum', N'Party', N'EN', N'Party', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'OwnedOnly', N'HU', N'Csak a meglévők', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'OwnedOnly', N'EN', N'Owned only', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'NewGame', N'HU', N'Új játék', 0, NULL, 0, 0),
    (N'OEXP_BoardShelf_UI', N'NewGame', N'EN', N'New game', 0, NULL, 0, 0)

UPDATE label
SET [Label] = owned.[Label], [LookupID] = owned.[LookupID],
    [LookupQuery] = owned.[LookupQuery], [Department] = owned.[Department], [Deleted] = 0
FROM [dbo].[FSYS_LabelLookup] AS label
INNER JOIN @LabelLookups AS owned
    ON owned.[TableName] = label.[TableName]
    AND owned.[FieldName] = label.[FieldName]
    AND owned.[Lang] = label.[Lang]
WHERE label.[TableName] LIKE N'OEXP[_]BoardShelf[_]%'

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
