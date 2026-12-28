WfW 3.1 Standard Mode - node R7@ME@ / peer R7@PEER@ - 80286
Non-bootable add-on. Use separate disposable copies of your licensed software.
No operating system, redirector, server, network driver or account included.
Do NOT connect either guest to a real network. No bridge, NAT or uplink.
Only C:\LAB (test files) and the emulated LPT1 should be shared.

1. Start with clean English MS-DOS 6.22, WfW 3.1 (C:\WINDOWS) and a
   compatible DOS full redirector and file/print server (C:\NET).
   Configure R7@ME@ in WORKGROUP with NetBEUI, full redirector, sharing,
   a fresh local test account and the installation's own WFWSYS.CFG.
   Use a NE2000 at 300h IRQ 3. Assign distinct MAC addresses.
   See the source kit's components.json and docs before starting.
2. Use a clean profile only. Save a copy of the whole disk first.
   With this floppy in drive A: type A:\INSTALL.BAT. It only adds files.
   CONFIG.TXT shows the CONFIG.SYS settings. PROTOCOL.INI is the reference
   C:\NET\PROTOCOL.INI. WINBOOT.INI shows C:\WINDOWS\SYSTEM.INI.
   Compare WIN.INI and PROGMAN.INI to the Windows files of the same name.
   Never replace your normal desktop. Start with an empty Groups section,
   no previous run entries, and run=WGSTART.EXE on first start only.
   Use MSNET.DRV, PROGMAN.EXE, TTY.DRV and LPT2: as in the examples.
3. Start both nodes from fresh boots, with no NET, SHARE or WIN autostart.
   Remove the floppy. Type C:\GO286.BAT on each. Log on interactively.
   Wait for both LAB and PRN286 listings on both guests before proceeding.
   This starts WIN /S. H: now points to \\R7@PEER@\LAB. Remote Letter
   opens H:\LETTER.TXT. Save As H:\FROM@ME@.TXT and print to LPT2:.
   Verify C:\LAB\FROM@ME@.TXT and the LPT1 output on the other guest.
4. Let printing finish. Close documents, then exit Windows on both guests.
   Check NET USE. The server stays up until stopped. Only after both
   clients disconnect, run NET STOP SERVER and NET STOP from C:\NET.
   If busy, wait. Do not force disconnection. Restore clean copies on error.
Reference test used two isolated emulated 286s. Distribution changes
(interactive login, manual startup and shorter WIN.INI) are offline-tested.
