CREATE TABLE [dbo].[OEXP_LeaveFlowRequest_ManagerApproval]
(
	[ManagerApprovalID]	INT IDENTITY(1,1)	NOT NULL,
	[HeadID]		INT			NULL,
	[ManagerNote]		NVARCHAR(300)		NULL,
	[Done]			BIT			NOT NULL CONSTRAINT [DF_OEXP_LeaveFlowRequest_ManagerApproval_Done] DEFAULT (0),
	CONSTRAINT [PK_OEXP_LeaveFlowRequest_ManagerApproval] PRIMARY KEY CLUSTERED ([ManagerApprovalID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_LeaveFlowRequest_ManagerApproval] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_LeaveFlowRequest_ManagerApproval_HeadID_OEXP_LeaveFlowRequest_Head_HeadID]
    FOREIGN KEY ([HeadID]) REFERENCES [dbo].[OEXP_LeaveFlowRequest_Head] ([HeadID])
GO
ALTER TABLE [dbo].[OEXP_LeaveFlowRequest_ManagerApproval]
    NOCHECK CONSTRAINT [FK_OEXP_LeaveFlowRequest_ManagerApproval_HeadID_OEXP_LeaveFlowRequest_Head_HeadID]
GO
