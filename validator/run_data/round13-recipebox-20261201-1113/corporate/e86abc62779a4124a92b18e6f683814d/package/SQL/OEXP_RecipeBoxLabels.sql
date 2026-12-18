SET XACT_ABORT ON

DECLARE @LabelLookups TABLE
(
	[TableName]		NVARCHAR(100),
	[FieldName]		NVARCHAR(100),
	[Lang]			NCHAR(2),
	[Label]			NVARCHAR(MAX),
	[LookupID]		INT,
	[LookupQuery]	NVARCHAR(MAX),
	[Department]	INT,
	[Deleted]		TINYINT
)

INSERT INTO @LabelLookups
	([TableName], [FieldName], [Lang], [Label], [LookupID], [LookupQuery], [Department], [Deleted])
VALUES
	(N'OEXP_RecipeBox_MM', N'Application', N'HU', N'Receptfüzet', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_MM', N'Application', N'EN', N'RecipeBox', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_MM', N'Recipes', N'HU', N'Receptek', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_MM', N'Recipes', N'EN', N'Recipes', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Screen', N'Recipes', N'HU', N'Receptek', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Screen', N'Recipes', N'EN', N'Recipes', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Screen', N'RecipeEdit', N'HU', N'Recept', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Screen', N'RecipeEdit', N'EN', N'Recipe', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Component', N'Recipes', N'HU', N'Receptek', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Component', N'Recipes', N'EN', N'Recipes', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Component', N'RecipeEdit', N'HU', N'Recept', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Component', N'RecipeEdit', N'EN', N'Recipe', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'Recipe', N'HU', N'Recept', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'Recipe', N'EN', N'Recipe', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'ValidationFailed', N'HU', N'A recept ellenőrzése nem sikerült.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'ValidationFailed', N'EN', N'Recipe validation failed.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'TitleRequired', N'HU', N'A recept neve kötelező.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'TitleRequired', N'EN', N'Recipe name is required.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'TitleTooLong', N'HU', N'A recept neve legfeljebb 200 karakter lehet.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'TitleTooLong', N'EN', N'Recipe name must not exceed 200 characters.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'CategoryRequired', N'HU', N'Válasszon kategóriát: Leves, Főétel vagy Desszert.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'CategoryRequired', N'EN', N'Select a category: Soup, Main course or Dessert.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'PrepMinutesRange', N'HU', N'Az előkészítési idő 0 és 1440 közötti egész perc legyen.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'PrepMinutesRange', N'EN', N'Preparation time must be a whole number of minutes from 0 to 1440.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'CookMinutesRange', N'HU', N'A főzési idő 0 és 1440 közötti egész perc legyen.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'CookMinutesRange', N'EN', N'Cooking time must be a whole number of minutes from 0 to 1440.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'ServingsRange', N'HU', N'Az adagszám 1 és 100 közötti egész szám legyen.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'ServingsRange', N'EN', N'Servings must be a whole number from 1 to 100.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'InstructionsRequired', N'HU', N'Az elkészítési leírás kötelező.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'InstructionsRequired', N'EN', N'Instructions are required.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'InstructionsTooLong', N'HU', N'Az elkészítési leírás legfeljebb 2000 karakter lehet.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'InstructionsTooLong', N'EN', N'Instructions must not exceed 2000 characters.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'NotesTooLong', N'HU', N'A megjegyzés legfeljebb 500 karakter lehet.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'NotesTooLong', N'EN', N'Notes must not exceed 500 characters.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'TotalMinutesMismatch', N'HU', N'Az összes időnek az előkészítés és főzés összegével kell egyeznie.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_BusinessObject', N'TotalMinutesMismatch', N'EN', N'Total time must equal preparation time plus cooking time.', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Category', N'Soup', N'HU', N'Leves', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Category', N'Soup', N'EN', N'Soup', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Category', N'MainCourse', N'HU', N'Főétel', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Category', N'MainCourse', N'EN', N'Main course', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Category', N'Dessert', N'HU', N'Desszert', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_Category', N'Dessert', N'EN', N'Dessert', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes', N'HU', N'Receptek', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes', N'EN', N'Recipes', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_RecipeID', N'HU', N'Azonosító', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_RecipeID', N'EN', N'ID', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_Title', N'HU', N'Recept neve', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_Title', N'EN', N'Recipe name', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_Category', N'HU', N'Kategória', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_Category', N'EN', N'Category', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_PrepMinutes', N'HU', N'Előkészítés (perc)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_PrepMinutes', N'EN', N'Preparation (minutes)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_CookMinutes', N'HU', N'Főzés (perc)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_CookMinutes', N'EN', N'Cooking (minutes)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_TotalMinutes', N'HU', N'Összes idő (perc)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_TotalMinutes', N'EN', N'Total time (minutes)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_Servings', N'HU', N'Adagszám', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_Servings', N'EN', N'Servings', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_CategoryFilter', N'HU', N'Kategória', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_CategoryFilter', N'EN', N'Category', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_New', N'HU', N'Új recept', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_DisplayDefinition', N'Recipes_New', N'EN', N'New recipe', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe', N'HU', N'Recept', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe', N'EN', N'Recipe', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Title', N'HU', N'Recept neve', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Title', N'EN', N'Recipe name', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Category', N'HU', N'Kategória', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Category', N'EN', N'Category', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_PrepMinutes', N'HU', N'Előkészítés (perc)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_PrepMinutes', N'EN', N'Preparation (minutes)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_CookMinutes', N'HU', N'Főzés (perc)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_CookMinutes', N'EN', N'Cooking (minutes)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_TotalMinutes', N'HU', N'Összes idő (perc)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_TotalMinutes', N'EN', N'Total time (minutes)', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Servings', N'HU', N'Adagszám', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Servings', N'EN', N'Servings', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Instructions', N'HU', N'Elkészítés', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Instructions', N'EN', N'Instructions', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Notes', N'HU', N'Megjegyzés', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Notes', N'EN', N'Notes', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Save', N'HU', N'Mentés', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Save', N'EN', N'Save', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Cancel', N'HU', N'Mégse', 0, NULL, 0, 0),
	(N'OEXP_RecipeBox_EditForm', N'Recipe_Cancel', N'EN', N'Cancel', 0, NULL, 0, 0)

BEGIN TRANSACTION

DELETE [existing]
FROM [dbo].[FSYS_LabelLookup] AS [existing]
INNER JOIN @LabelLookups AS [source]
	ON [source].[TableName] = [existing].[TableName]
	AND [source].[FieldName] = [existing].[FieldName]
	AND [source].[Lang] = [existing].[Lang]

INSERT INTO [dbo].[FSYS_LabelLookup]
	([TableName], [FieldName], [Lang], [Label], [LookupID], [LookupQuery], [Department], [Deleted])
SELECT
	[source].[TableName],
	[source].[FieldName],
	[source].[Lang],
	[source].[Label],
	[source].[LookupID],
	[source].[LookupQuery],
	[source].[Department],
	[source].[Deleted]
FROM @LabelLookups AS [source]

COMMIT TRANSACTION
GO
