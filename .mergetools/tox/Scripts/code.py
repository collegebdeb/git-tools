import os
import stat
import shutil

DEBUG = False

def onStart() :
    initializeScene()

    for index in range(0, 2) :
        parent_path = str(op("paths")[index, 0])
        tox_path = op('files')[index, 0]
        if tox_path != "" :
            op(parent_path).loadTox(tox_path)
            setView(index)

    changeRoot()
    op("choose_folder/window1").par.winopen.pulse()

    return

def onExit() :
    # Clear all file paths
    for index in range(0, op("files").numRows) :
        op("files")[index, 0] = ""

    # Remove the backup folder
    backup_folder = f"{project.folder}/Backup"
    if os.path.exists(backup_folder) :
        try :
            shutil.rmtree(backup_folder, onerror=removeReadOnly)
        except Exception as e :
            print(f"Error removing backup folder: {e}")

    # Remove the increment file
    increment_file = f"{project.folder}/{project.name}"
    if os.path.exists(increment_file) :
        os.remove(increment_file)
        
    return

def closePalette() :
    ui.showPaletteBrowser = False
    return

def splitScreen(panes) :
    if len(panes) < 2 :
        panes[0].splitRight()
    
    
    if DEBUG :
        if len(panes) < 3 :
            panes[1].splitRight()

        panes[2].tearAway()

    if not DEBUG and len(panes) > 2 :
        for index in range(2, len(panes)) :
            panes[index].close()

    # Make panes equal
    panes[0].ratio = 0.5

    return

def initializeScene() :
    panes = ui.panes

    # Close the palette
    closePalette()
    
    # Split panes into 2
    splitScreen(panes)

    # Set pane type to Network editor
    panes[0].changeType(PaneType.NETWORKEDITOR)
    panes[1].changeType(PaneType.NETWORKEDITOR)

    # Reset external tox paths for the containers
    for index in range(0, op("paths").numRows) :
        path = op("paths")[index, 0]
        op(path).par.externaltox = "git-diff-container.tox"
        op(path).par.enableexternaltoxpulse.pulse()

def setView(index) :
    target_paths = op("paths")
    panes = ui.panes

    pane = panes[index]
    path = str(target_paths[index, 0])

    if pane.owner is not None :
        if not pane.owner.path.startswith(path):
            pane.owner = op(path)

    # Focus on operator
    pane.home()

    return

def onCheckTableChange(dat):
    global DEBUG
    
    if DEBUG :
        return

    # First two rows (check paths)
    for index in range(0, 2) :
        if dat[index, 0] == False :
            setView(index)

    # Close the palette
    if dat[3, 0] == True :
        closePalette()

    # Splits the screen 50 / 50
    if dat[4, 0] == False :
        splitScreen(ui.panes)

    # Prevents the user from adding more operators to the scene
    for index in range(0, op("paths").numRows) :
        if dat[index + 5, 0] == True :
            path = op("paths")[index, 0]
            op(path).children[1].destroy()
    return

def selectOperatorToSave(index) :
    parent = op("paths")[index, 0]
    op(parent).children[0].save(op("files")[2, 0])
    return

def removeReadOnly(func, path, _) :
    os.chmod(path, stat.S_IWRITE)
    func(path)
    return

def changeRoot() :
    for index in range(0, op("paths").numRows) :
        path = op("paths")[index, 0]
        op(path).par.externaltox = op("choose_folder/field_path")[0, 0] + "/git-diff-container.tox"
        