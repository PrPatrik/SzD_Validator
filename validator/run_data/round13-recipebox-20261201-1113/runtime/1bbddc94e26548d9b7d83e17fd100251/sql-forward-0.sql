CREATE TABLE [dbo].[OEXP_RecipeBoxRecipe]
(
	[RecipeID]				INT IDENTITY(1,1)	NOT NULL,
	[Title]					NVARCHAR(200)		NULL,
	[Category]				NVARCHAR(20)		NULL,
	[PrepMinutes]			INT					NULL,
	[CookMinutes]			INT					NULL,
	[TotalMinutes]			INT					NULL,
	[Servings]				INT					NULL CONSTRAINT [DF_OEXP_RecipeBoxRecipe_Servings] DEFAULT (2),
	[Instructions]			NVARCHAR(2000)		NULL,
	[Notes]					NVARCHAR(500)		NULL,
	[Created]				DATETIME			NULL,
	[CreatedByID]			INT					NULL,
	[LastModified]			DATETIME			NULL,
	[LastModifiedByID]		INT					NULL,
	[Deleted]				TINYINT				NOT NULL CONSTRAINT [DF_OEXP_RecipeBoxRecipe_Deleted] DEFAULT (0),
	CONSTRAINT [CK_OEXP_RecipeBoxRecipe_Category] CHECK ([Category] IN (N'Soup', N'MainCourse', N'Dessert')),
	CONSTRAINT [CK_OEXP_RecipeBoxRecipe_PrepMinutes] CHECK ([PrepMinutes] BETWEEN 0 AND 1440),
	CONSTRAINT [CK_OEXP_RecipeBoxRecipe_CookMinutes] CHECK ([CookMinutes] BETWEEN 0 AND 1440),
	CONSTRAINT [CK_OEXP_RecipeBoxRecipe_Servings] CHECK ([Servings] BETWEEN 1 AND 100),
	CONSTRAINT [CK_OEXP_RecipeBoxRecipe_TotalMinutes] CHECK ([TotalMinutes] BETWEEN 0 AND 2880 AND [TotalMinutes] = [PrepMinutes] + [CookMinutes]),
	CONSTRAINT [PK_OEXP_RecipeBoxRecipe] PRIMARY KEY CLUSTERED ([RecipeID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_RecipeBoxRecipe] WITH NOCHECK
	ADD CONSTRAINT [FK_OEXP_RecipeBoxRecipe_CreatedByID_FSYS_User_ID]
	FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO

ALTER TABLE [dbo].[OEXP_RecipeBoxRecipe]
	NOCHECK CONSTRAINT [FK_OEXP_RecipeBoxRecipe_CreatedByID_FSYS_User_ID]
GO

ALTER TABLE [dbo].[OEXP_RecipeBoxRecipe] WITH NOCHECK
	ADD CONSTRAINT [FK_OEXP_RecipeBoxRecipe_LastModifiedByID_FSYS_User_ID]
	FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO

ALTER TABLE [dbo].[OEXP_RecipeBoxRecipe]
	NOCHECK CONSTRAINT [FK_OEXP_RecipeBoxRecipe_LastModifiedByID_FSYS_User_ID]
GO
