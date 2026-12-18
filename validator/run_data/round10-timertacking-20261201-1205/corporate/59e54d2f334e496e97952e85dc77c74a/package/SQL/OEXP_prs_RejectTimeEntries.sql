CREATE OR ALTER PROCEDURE [dbo].[OEXP_prs_RejectTimeEntries]
    @PrsID INT
AS
BEGIN
    SET NOCOUNT ON
    EXECUTE [dbo].[OEXP_prs_TimeEntryAction] @PrsID = @PrsID, @Action = N'Reject'
END
GO