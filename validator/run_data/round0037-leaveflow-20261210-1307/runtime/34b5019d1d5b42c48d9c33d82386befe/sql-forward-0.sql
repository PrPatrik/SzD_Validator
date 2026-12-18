CREATE TABLE [dbo].[OEXP_LeaveFlowRequest_Head]
(
	[HeadID]	INT IDENTITY(1,1)	NOT NULL,
	[EmployeeName]	NVARCHAR(100)		NULL,
	[FromDate]	DATE			NULL,
	[ToDate]	DATE			NULL,
	[Reason]	NVARCHAR(300)		NULL,
	[Done]		BIT			NOT NULL CONSTRAINT [DF_OEXP_LeaveFlowRequest_Head_Done] DEFAULT (0),
	CONSTRAINT [PK_OEXP_LeaveFlowRequest_Head] PRIMARY KEY CLUSTERED ([HeadID] ASC)
)
GO
