CREATE TABLE [dbo].[OEXP_LeaveFlowRequest_HRFinalization]
(
	[HRFinalizationID]	INT IDENTITY(1,1)	NOT NULL,
	[HeadID]		INT			NULL,
	[HRDecision]		NVARCHAR(20)		NULL,
	[HRComment]		NVARCHAR(300)		NULL,
	[Done]			BIT			NOT NULL CONSTRAINT [DF_OEXP_LeaveFlowRequest_HRFinalization_Done] DEFAULT (0),
	CONSTRAINT [PK_OEXP_LeaveFlowRequest_HRFinalization] PRIMARY KEY CLUSTERED ([HRFinalizationID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_LeaveFlowRequest_HRFinalization] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_LeaveFlowRequest_HRFinalization_HeadID_OEXP_LeaveFlowRequest_Head_HeadID]
    FOREIGN KEY ([HeadID]) REFERENCES [dbo].[OEXP_LeaveFlowRequest_Head] ([HeadID])
GO
ALTER TABLE [dbo].[OEXP_LeaveFlowRequest_HRFinalization]
    NOCHECK CONSTRAINT [FK_OEXP_LeaveFlowRequest_HRFinalization_HeadID_OEXP_LeaveFlowRequest_Head_HeadID]
GO
