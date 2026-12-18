SET XACT_ABORT ON
BEGIN TRY
    BEGIN TRANSACTION
    DECLARE @LabelLookups TABLE
    (
        [TableName] NVARCHAR(100),
        [FieldName] NVARCHAR(100),
        [Lang] NCHAR(2),
        [Label] NVARCHAR(MAX),
        [LookupID] INT,
        [Department] INT,
        [Deleted] TINYINT,
        PRIMARY KEY ([TableName], [FieldName], [Lang])
    )
    INSERT INTO @LabelLookups
        ([TableName], [FieldName], [Lang], [Label], [LookupID], [Department], [Deleted])
    VALUES
    (N'OEXP_RoomPlanner_BusinessObject', N'Room', N'HU', N'Terem', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'Room', N'EN', N'Room', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'Room_Invalid', N'HU', N'A terem adatai érvénytelenek.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'Room_Invalid', N'EN', N'The room data is invalid.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'RequiredRoomName', N'HU', N'A terem nevének megadása kötelező, és nem lehet csak szóköz.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'RequiredRoomName', N'EN', N'Enter the room name; it cannot be blank or only spaces.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'InvalidFloor', N'HU', N'Az emelet −2 és 30 közötti egész szám legyen.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'InvalidFloor', N'EN', N'Floor must be an integer from -2 to 30.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'InvalidCapacity', N'HU', N'A férőhely 1 és 500 közötti egész szám legyen.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'InvalidCapacity', N'EN', N'Capacity must be an integer from 1 to 500.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'InvalidEquipment', N'HU', N'Válasszon érvényes felszereltséget.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'InvalidEquipment', N'EN', N'Select a valid equipment option.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'InvalidIsAccessible', N'HU', N'Az akadálymentes jelölő értéke érvénytelen.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'InvalidIsAccessible', N'EN', N'The accessible flag value is invalid.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'InvalidStatus', N'HU', N'Válasszon érvényes állapotot.', 0, 0, 0),
    (N'OEXP_RoomPlanner_BusinessObject', N'InvalidStatus', N'EN', N'Select a valid status.', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'None', N'HU', N'Nincs', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'None', N'EN', N'None', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'Projector', N'HU', N'Projektor', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'Projector', N'EN', N'Projector', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'VideoConference', N'HU', N'Videokonferencia', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'VideoConference', N'EN', N'Video conference', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'Both', N'HU', N'Mindkettő', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'Both', N'EN', N'Both', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'Free', N'HU', N'Szabad', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'Free', N'EN', N'Free', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'Occupied', N'HU', N'Foglalt', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'Occupied', N'EN', N'Occupied', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'Maintenance', N'HU', N'Karbantartás', 0, 0, 0),
    (N'OEXP_RoomPlanner_Enum', N'Maintenance', N'EN', N'Maintenance', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Caption', N'HU', N'Terem', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Caption', N'EN', N'Room', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_RoomName', N'HU', N'Név', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_RoomName', N'EN', N'Name', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Floor', N'HU', N'Emelet', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Floor', N'EN', N'Floor', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Capacity', N'HU', N'Férőhely', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Capacity', N'EN', N'Capacity', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Equipment', N'HU', N'Felszereltség', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Equipment', N'EN', N'Equipment', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_IsAccessible', N'HU', N'Akadálymentes', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_IsAccessible', N'EN', N'Accessible', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Status', N'HU', N'Állapot', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Status', N'EN', N'Status', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Save', N'HU', N'Mentés', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Save', N'EN', N'Save', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Cancel', N'HU', N'Mégse', 0, 0, 0),
    (N'OEXP_RoomPlanner_EditForm', N'Room_Cancel', N'EN', N'Cancel', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_Caption', N'HU', N'Termek', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_Caption', N'EN', N'Rooms', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_RoomName', N'HU', N'Név', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_RoomName', N'EN', N'Name', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_Floor', N'HU', N'Emelet', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_Floor', N'EN', N'Floor', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_Capacity', N'HU', N'Férőhely', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_Capacity', N'EN', N'Capacity', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_CapacityMin', N'HU', N'Férőhely min.', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_CapacityMin', N'EN', N'Min. capacity', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_Equipment', N'HU', N'Felszereltség', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_Equipment', N'EN', N'Equipment', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_IsAccessible', N'HU', N'Akadálymentes', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_IsAccessible', N'EN', N'Accessible', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_Status', N'HU', N'Állapot', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_Status', N'EN', N'Status', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_New', N'HU', N'Új terem', 0, 0, 0),
    (N'OEXP_RoomPlanner_DisplayDefinition', N'RoomList_New', N'EN', N'New room', 0, 0, 0),
    (N'OEXP_RoomPlanner_Component', N'RoomList_Tab', N'HU', N'Termek', 0, 0, 0),
    (N'OEXP_RoomPlanner_Component', N'RoomList_Tab', N'EN', N'Rooms', 0, 0, 0),
    (N'OEXP_RoomPlanner_Component', N'RoomEdit_Tab', N'HU', N'Terem', 0, 0, 0),
    (N'OEXP_RoomPlanner_Component', N'RoomEdit_Tab', N'EN', N'Room', 0, 0, 0),
    (N'OEXP_RoomPlanner_Screen', N'RoomList', N'HU', N'Termek', 0, 0, 0),
    (N'OEXP_RoomPlanner_Screen', N'RoomList', N'EN', N'Rooms', 0, 0, 0),
    (N'OEXP_RoomPlanner_Screen', N'RoomEdit', N'HU', N'Terem', 0, 0, 0),
    (N'OEXP_RoomPlanner_Screen', N'RoomEdit', N'EN', N'Room', 0, 0, 0),
    (N'OEXP_RoomPlanner_MM', N'RoomList', N'HU', N'Termek', 0, 0, 0),
    (N'OEXP_RoomPlanner_MM', N'RoomList', N'EN', N'Rooms', 0, 0, 0),
    (N'OEXP_RoomPlanner_MM', N'Application', N'HU', N'TeremTerv', 0, 0, 0),
    (N'OEXP_RoomPlanner_MM', N'Application', N'EN', N'RoomPlanner', 0, 0, 0)

    DELETE target
    FROM [dbo].[FSYS_LabelLookup] AS target
    INNER JOIN @LabelLookups AS source
        ON source.[TableName] = target.[TableName]
        AND source.[FieldName] = target.[FieldName]
        AND source.[Lang] = target.[Lang]

    INSERT INTO [dbo].[FSYS_LabelLookup]
        ([TableName], [FieldName], [Lang], [Label], [LookupID], [Department], [Deleted])
    SELECT source.[TableName], source.[FieldName], source.[Lang], source.[Label],
        source.[LookupID], source.[Department], source.[Deleted]
    FROM @LabelLookups AS source
    COMMIT TRANSACTION
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;
    THROW;
END CATCH
GO
