CREATE TABLE [dbo].[OEXP_WarrantyClaimClaim]
(
	[ClaimID]		INT IDENTITY(1,1)	NOT NULL,
	[ProductName]		NVARCHAR(120)		NULL,
	[PurchasedOn]		DATE			NULL,
	[ReportedOn]		DATE			NULL,
	[Description]		NVARCHAR(500)		NULL,
	[Status]		NVARCHAR(20)		NULL,
	[EstimatedCost]		DECIMAL(9,2)		NULL,
	[EstimatedCostInput]	NVARCHAR(64)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_WarrantyClaimClaim_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_WarrantyClaimClaim] PRIMARY KEY CLUSTERED ([ClaimID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_WarrantyClaimClaim] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_WarrantyClaimClaim_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_WarrantyClaimClaim] NOCHECK CONSTRAINT [FK_OEXP_WarrantyClaimClaim_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_WarrantyClaimClaim] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_WarrantyClaimClaim_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_WarrantyClaimClaim] NOCHECK CONSTRAINT [FK_OEXP_WarrantyClaimClaim_LastModifiedByID_FSYS_User_ID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_WarrantyClaimClaim_Status_ReportedOn]
    ON [dbo].[OEXP_WarrantyClaimClaim] ([Status], [ReportedOn])
    WHERE [Deleted] = 0
GO
