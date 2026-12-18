CREATE TABLE [dbo].[OEXP_AudioWorkshopSegment]
(
	[SegmentID]		INT IDENTITY(1,1)	NOT NULL,
	[EpisodeID]		INT			NULL,
	[Title]			NVARCHAR(200)		NULL,
	[Position]		INT			NULL,
	[PositionInput]		NVARCHAR(64)		NULL,
	[SegmentType]		NVARCHAR(20)		NULL,
	[DurationSeconds]	INT			NULL,
	[DurationSecondsInput]	NVARCHAR(64)		NULL,
	[Notes]			NVARCHAR(1000)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_AudioWorkshopSegment_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_AudioWorkshopSegment] PRIMARY KEY CLUSTERED ([SegmentID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_AudioWorkshopSegment] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_AudioWorkshopSegment_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_AudioWorkshopSegment] NOCHECK CONSTRAINT [FK_OEXP_AudioWorkshopSegment_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_AudioWorkshopSegment] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_AudioWorkshopSegment_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_AudioWorkshopSegment] NOCHECK CONSTRAINT [FK_OEXP_AudioWorkshopSegment_LastModifiedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_AudioWorkshopSegment] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_AudioWorkshopSegment_EpisodeID_OEXP_AudioWorkshopEpisode_EpisodeID]
    FOREIGN KEY ([EpisodeID]) REFERENCES [dbo].[OEXP_AudioWorkshopEpisode] ([EpisodeID])
GO
ALTER TABLE [dbo].[OEXP_AudioWorkshopSegment]
    NOCHECK CONSTRAINT [FK_OEXP_AudioWorkshopSegment_EpisodeID_OEXP_AudioWorkshopEpisode_EpisodeID]
GO
CREATE NONCLUSTERED INDEX [IX_OEXP_AudioWorkshopSegment_EpisodeID_Position_SegmentID]
    ON [dbo].[OEXP_AudioWorkshopSegment] ([EpisodeID], [Position], [SegmentID])
    INCLUDE ([DurationSeconds])
    WHERE [Deleted] = 0
GO
