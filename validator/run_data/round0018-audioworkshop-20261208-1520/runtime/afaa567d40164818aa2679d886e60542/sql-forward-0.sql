CREATE TABLE [dbo].[OEXP_AudioWorkshopEpisode]
(
	[EpisodeID]		INT IDENTITY(1,1)	NOT NULL,
	[Title]			NVARCHAR(200)		NULL,
	[RecordingDate]		DATE			NULL,
	[TargetSeconds]		INT			NULL,
	[TargetSecondsInput]	NVARCHAR(64)		NULL,
	[Created]		DATETIME		NULL,
	[CreatedByID]		INT			NULL,
	[LastModified]		DATETIME		NULL,
	[LastModifiedByID]	INT			NULL,
	[Deleted]		TINYINT			NOT NULL CONSTRAINT [DF_OEXP_AudioWorkshopEpisode_Deleted] DEFAULT (0),
	CONSTRAINT [PK_OEXP_AudioWorkshopEpisode] PRIMARY KEY CLUSTERED ([EpisodeID] ASC)
)
GO

ALTER TABLE [dbo].[OEXP_AudioWorkshopEpisode] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_AudioWorkshopEpisode_CreatedByID_FSYS_User_ID]
    FOREIGN KEY ([CreatedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_AudioWorkshopEpisode] NOCHECK CONSTRAINT [FK_OEXP_AudioWorkshopEpisode_CreatedByID_FSYS_User_ID]
GO
ALTER TABLE [dbo].[OEXP_AudioWorkshopEpisode] WITH NOCHECK
    ADD CONSTRAINT [FK_OEXP_AudioWorkshopEpisode_LastModifiedByID_FSYS_User_ID]
    FOREIGN KEY ([LastModifiedByID]) REFERENCES [dbo].[FSYS_User] ([ID])
GO
ALTER TABLE [dbo].[OEXP_AudioWorkshopEpisode] NOCHECK CONSTRAINT [FK_OEXP_AudioWorkshopEpisode_LastModifiedByID_FSYS_User_ID]
GO
