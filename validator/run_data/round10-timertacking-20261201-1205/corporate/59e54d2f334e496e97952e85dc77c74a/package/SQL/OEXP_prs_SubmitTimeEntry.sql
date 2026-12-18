CREATE OR ALTER PROCEDURE [dbo].[OEXP_prs_SubmitTimeEntry]
    @PrsID INT
AS
BEGIN
    SET NOCOUNT ON
    EXECUTE [dbo].[OEXP_prs_TimeEntryAction] @PrsID = @PrsID, @Action = N'Submit'
END
GO