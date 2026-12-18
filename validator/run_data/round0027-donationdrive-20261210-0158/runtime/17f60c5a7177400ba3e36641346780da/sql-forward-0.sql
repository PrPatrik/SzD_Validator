CREATE TABLE [dbo].[OEXP_DonationDriveDonation]
(
	[DonationID]		INT IDENTITY(1,1)	NOT NULL,
	[DonorName]		NVARCHAR(100)		NULL,
	[Amount]		DECIMAL(9,2)		NULL,
	[AmountInput]		NVARCHAR(64)		NULL,
	[Currency]		NVARCHAR(3)		NULL,
	[Purpose]		NVARCHAR(20)		NULL,
	[DonatedOn]		DATE			NULL,
	[IsAnonymous]		BIT			NOT NULL CONSTRAINT [DF_OEXP_DonationDriveDonation_IsAnonymous] DEFAULT (0),
	[AmountHuf]		DECIMAL(18,2)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_DonationDriveDonation_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_DonationDriveDonation] PRIMARY KEY CLUSTERED ([DonationID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_DonationDriveDonation] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_DonationDriveDonation_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_DonationDriveDonation] NOCHECK CONSTRAINT [FK_OEXP_DonationDriveDonation_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_DonationDriveDonation] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_DonationDriveDonation_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_DonationDriveDonation] NOCHECK CONSTRAINT [FK_OEXP_DonationDriveDonation_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_DonationDriveDonation_Currency_Purpose]
    ON [dbo].[OEXP_DonationDriveDonation] ([Currency], [Purpose])
    WHERE [Deleted] = 0
GO
