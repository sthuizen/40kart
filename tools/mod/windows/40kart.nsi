Unicode True
!include "MUI2.nsh"
!include "x64.nsh"
!ifndef STAGE
  !error "Pass /DSTAGE with the complete game directory"
!endif
!ifndef OUTPUT
  !define OUTPUT "40Kart-network-test-windows-x64.exe"
!endif
Name "40-K(art) - Network Test"
OutFile "${OUTPUT}"
InstallDir "$PROGRAMFILES64\40Kart"
InstallDirRegKey HKLM "Software\40Kart" "InstallDir"
RequestExecutionLevel admin
SetCompressor /SOLID lzma
!define MUI_ICON "40kart.ico"
!define MUI_UNICON "40kart.ico"
!define MUI_ABORTWARNING
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "${STAGE}/COPYING"
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK "40-K(art) requires 64-bit Windows."
    Abort
  ${EndIf}
  SetRegView 64
FunctionEnd
Section "40-K(art)" Game
  SectionIn RO
  SetShellVarContext all
  SetOutPath "$INSTDIR"
  File /r "${STAGE}/*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\40-K(art)"
  CreateShortcut "$SMPROGRAMS\40-K(art)\40-K(art).lnk" "$INSTDIR\supertuxkart.exe" "" "$INSTDIR\40kart.ico"
  CreateShortcut "$DESKTOP\40-K(art).lnk" "$INSTDIR\supertuxkart.exe" "" "$INSTDIR\40kart.ico"
  WriteRegStr HKLM "Software\40Kart" "InstallDir" "$INSTDIR"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\40Kart" "DisplayName" "40-K(art) Network Test"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\40Kart" "UninstallString" '$\"$INSTDIR\Uninstall.exe$\"'
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\40Kart" "DisplayIcon" "$INSTDIR\40kart.ico"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\40Kart" "URLInfoAbout" "https://github.com/sthuizen/stk-code"
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\40Kart" "NoModify" 1
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\40Kart" "NoRepair" 1
SectionEnd
Section "Allow LAN hosting on private networks" LAN
  nsExec::ExecToLog 'netsh advfirewall firewall delete rule name="40Kart LAN"'
  Pop $0
  nsExec::ExecToLog 'netsh advfirewall firewall add rule name="40Kart LAN" dir=in action=allow program="$INSTDIR\supertuxkart.exe" enable=yes profile=private protocol=UDP'
  Pop $0
SectionEnd
Section "Uninstall"
  SetRegView 64
  SetShellVarContext all
  nsExec::ExecToLog 'netsh advfirewall firewall delete rule name="40Kart LAN"'
  Pop $0
  Delete "$SMPROGRAMS\40-K(art)\40-K(art).lnk"
  RMDir "$SMPROGRAMS\40-K(art)"
  Delete "$DESKTOP\40-K(art).lnk"
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\40Kart"
  DeleteRegKey HKLM "Software\40Kart"
  RMDir /r "$INSTDIR"
SectionEnd
