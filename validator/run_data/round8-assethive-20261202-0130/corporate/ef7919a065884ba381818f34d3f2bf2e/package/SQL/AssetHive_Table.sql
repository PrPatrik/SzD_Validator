CREATE TABLE OEXP_AssetCategory (Id uniqueidentifier NOT NULL PRIMARY KEY DEFAULT NEWID(), Name nvarchar(200) NOT NULL UNIQUE, ColorCode nvarchar(20) NOT NULL UNIQUE, CreatedAt datetime2 NOT NULL DEFAULT GETUTCDATE(), UpdatedAt datetime2 NOT NULL DEFAULT GETUTCDATE(), Deleted tinyint NOT NULL DEFAULT 0);

INSERT INTO OEXP_AssetCategory (Id, Name, ColorCode)
VALUES
	(NEWID(), N'Notebook', N'#3B82F6'),
	(NEWID(), N'Monitor', N'#10B981'),
	(NEWID(), N'Printer', N'#F59E0B'),
	(NEWID(), N'Projector', N'#EF4444'),
	(NEWID(), N'Dock', N'#8B5CF6'),
	(NEWID(), N'License', N'#06B6D4');