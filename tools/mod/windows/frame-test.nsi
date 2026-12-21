; Private side-by-side test. Keep normal installations and firewall rules intact.
Unicode True
!include "x64.nsh"
!ifndef REV
  !error "Pass a short source revision in REV"
!endif
Name "40-K(art) frame test ${REV}"
OutFile "${OUTPUT}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\40Kart-FrameTest-${REV}"
SetCompressor zlib
Icon "40kart.ico"
Page instfiles
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK "This test requires 64-bit Windows."
    Abort
  ${EndIf}
FunctionEnd
Section
  SetShellVarContext current
  ; Never overwrite a pre-existing installation or an unrelated directory.
  IfFileExists "$INSTDIR\*.*" 0 fresh
    MessageBox MB_OK "The test directory already exists. Move it before installing again." /SD IDOK
    Abort
  fresh:
  SetOutPath "$INSTDIR"
  File /r "${STAGE}/*"
  CreateShortcut "$SMPROGRAMS\40-Kart Frame Test ${REV}.lnk" "$INSTDIR\FrameTest.cmd" "" "$INSTDIR\40kart.ico"
SectionEnd
