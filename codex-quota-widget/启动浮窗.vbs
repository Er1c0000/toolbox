Set shell = CreateObject("WScript.Shell")
Set fs = CreateObject("Scripting.FileSystemObject")
folder = fs.GetParentFolderName(WScript.ScriptFullName)
computer = UCase(shell.ExpandEnvironmentStrings("%COMPUTERNAME%"))
If computer = "ER1CHONOR" Then
    ' EricHonor
    python = "D:\code\env\Miniconda\pythonw.exe"
Else
    ' EricHome
    python = shell.ExpandEnvironmentStrings("%LOCALAPPDATA%") & "\Programs\Python\Python312\pythonw.exe"
End If
If Not fs.FileExists(python) Then
    MsgBox "Python not found: " & python, vbExclamation, "Quota widget"
    WScript.Quit 1
End If
shell.Run Chr(34) & python & Chr(34) & " " & Chr(34) & folder & "\widget.py" & Chr(34), 0, False
